"""Comparator: ordinary per-time-cell SQLite ledger, on finite integer fixture intervals.
Same-author, unblinded; not production scheduler, no human or superiority measurement."""
from pathlib import Path
import json,sqlite3
R=Path(__file__).resolve().parents[1]
db=sqlite3.connect(':memory:')
db.executescript('''
CREATE TABLE resource(case_id TEXT PRIMARY KEY,id TEXT,occurrence TEXT,unit TEXT,capacity INTEGER,rstart INTEGER,rend INTEGER,source TEXT,qstart INTEGER,qend INTEGER,qid TEXT,q TEXT,mode TEXT,now INTEGER,features TEXT,required TEXT);
CREATE TABLE claims(case_id TEXT,id TEXT,resource_id TEXT,occurrence TEXT,unit TEXT,qty INTEGER,standing TEXT,start INTEGER,end INTEGER,source TEXT,record TEXT);
CREATE TABLE release_record(case_id TEXT,id TEXT,claim TEXT,at INTEGER,issuer TEXT,reviewer TEXT,standing TEXT,basis TEXT,source TEXT);
''')
canon=lambda x:json.dumps(x,separators=(',',':'),sort_keys=True)
for c in json.loads((R/'fixtures/cases.json').read_text()):
 p=c['input']
 if p is None:continue
 r,q=p['resource'],p['claim']
 db.execute('INSERT INTO resource VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(c['id'],r['id'],r['occurrence'],r['unit'],r['capacity'],r['start'],r['end'],r['source_ref'],q['start'],q['end'],q['id'],canon(q),p['mode'],p['review_at'],canon(r['features']),canon(q['required_features'])))
 for a in p['claims']:
  db.execute('INSERT INTO claims VALUES(?,?,?,?,?,?,?,?,?,?,?)',(c['id'],a['id'],a['resource_id'],a['resource_occurrence'],a['unit'],a['quantity'],a['standing'],a['start'],a['end'],a['source_ref'],canon(a)))
 for x in p['releases']:
  db.execute('INSERT INTO release_record VALUES(?,?,?,?,?,?,?,?,?)',(c['id'],x['id'],canon(x['claim']),x['released_at'],x['issuer'],x['reviewer'],x['standing'],x['basis_ref'],x['source_ref']))
db.executescript('''
CREATE VIEW existing AS SELECT c.* FROM claims c JOIN resource r USING(case_id)
WHERE c.resource_id=r.id AND c.occurrence=r.occurrence AND c.unit=r.unit AND length(trim(c.source))>0
AND (SELECT count(*) FROM claims d WHERE d.case_id=c.case_id AND d.id=c.id)=1
AND (c.id<>r.qid OR (r.mode='review_existing' AND c.record=r.q));
CREATE VIEW inventory AS
SELECT case_id,id,qty,standing,start,end,record,1 AS from_inventory FROM existing
UNION ALL
SELECT r.case_id,r.qid,json_extract(r.q,'$.quantity'),json_extract(r.q,'$.standing'),r.qstart,r.qend,r.q,0
FROM resource r WHERE r.mode='proposed_new' AND length(trim(json_extract(r.q,'$.source_ref')))>0
AND NOT EXISTS(SELECT 1 FROM claims c WHERE c.case_id=r.case_id AND c.id=r.qid);
CREATE VIEW release_times AS
SELECT e.case_id,e.record,CASE WHEN count(DISTINCT l.at)=1 THEN min(l.at) ELSE NULL END AS release_at
FROM existing e JOIN release_record l ON e.case_id=l.case_id AND e.record=l.claim
JOIN resource r ON r.case_id=e.case_id
WHERE (SELECT count(*) FROM release_record d WHERE d.case_id=l.case_id AND d.id=l.id)=1
AND l.standing='qualified_as_supplied' AND l.at<=r.now AND l.issuer<>l.reviewer
AND length(trim(l.issuer))>0 AND length(trim(l.reviewer))>0 AND length(trim(l.basis))>0 AND length(trim(l.source))>0
GROUP BY e.case_id,e.record;
CREATE VIEW active AS SELECT i.*,t.release_at FROM inventory i LEFT JOIN release_times t ON i.case_id=t.case_id AND i.record=t.record AND i.from_inventory=1;
''')
results=[]
for i,capacity,s,e,rs,re,source,resid,occur,unit,qtext,features,requirements in db.execute('SELECT case_id,capacity,qstart,qend,rstart,rend,source,id,occurrence,unit,q,features,required FROM resource ORDER BY case_id'):
 q=json.loads(qtext);f=json.loads(features);req=json.loads(requirements)
 missing=[k for k in req if f.get(k) is None];mismatch=[k for k in req if f.get(k) is False]
 feature='none_requested' if not req else 'conflict_and_unresolved' if mismatch and missing else 'mismatch_as_supplied' if mismatch else 'unestablished' if missing else 'matched_as_supplied'
 valid=(source and rs<=s<e<=re and q['resource_id']==resid and q['resource_occurrence']==occur and q['unit']==unit)
 totals=[]
 if valid:
  for t in range(s,e):
   row=db.execute("""SELECT coalesce(sum(qty),0),coalesce(sum(CASE WHEN standing='occupied' THEN qty ELSE 0 END),0),
          coalesce(sum(CASE WHEN standing IN ('reserved','developmental_reserve','frozen') THEN qty ELSE 0 END),0)
          FROM active WHERE case_id=? AND start<=? AND ?<end AND (release_at IS NULL OR ?<release_at)""",(i,t,t,t)).fetchone()
   totals.append(row)
 peaks=[max(r[j] for r in totals) for j in range(3)] if totals else [None,None,None]
 results.append({'id':i,'peak_known_committed':peaks[0],'peak_known_occupied':peaks[1],'peak_known_protected':peaks[2],
                 'known_conflict':any(x[0]>capacity for x in totals),'feature_standing':feature})
actual={x['id']:x['actual']['receipt'] for x in json.loads((R/'results/initial_run.json').read_text())['results'] if 'actual' in x}
matched=[]
for x in results:
 i=x['id'];r=actual[i]
 ok=all((bool(r['conflict_segments']) if k=='known_conflict' else r[k])==v for k,v in x.items() if k!='id')
 matched.append({'id':i,'matched':ok})
report={'comparison':'Same-author unblinded ordinary SQLite discrete-time ledger; five fields on finite synthetic integer intervals. No time or superiority claim; a competent ledger may suffice.','summary':{'matched':sum(x['matched'] for x in matched),'different':sum(not x['matched'] for x in matched)},'ledger':results,'matches':matched}
(R/'results/ledger_comparison.json').write_text(json.dumps(report,indent=2)+'\n');print(report['summary']);print([x for x in matched if not x['matched']])
