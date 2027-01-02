"""Ordinary SQLite reconciliation comparator, authored after freeze, unblinded."""
import pathlib,sqlite3,json
R=pathlib.Path(__file__).resolve().parents[1]
db=sqlite3.connect(':memory:')
db.executescript('''
CREATE TABLE review(id TEXT PRIMARY KEY, subject TEXT, at INTEGER, owner TEXT, occupation TEXT, protection TEXT, continuation TEXT);
CREATE TABLE record(case_id TEXT, ordinal INTEGER, id TEXT, binding TEXT, wstart INTEGER, wend INTEGER, observed INTEGER, qualification TEXT, basis TEXT, source TEXT, reading TEXT, coverage TEXT);
''')
cases=json.loads((R/'fixtures/cases.json').read_text())
for c in cases:
 p=c['input']
 if p is None: continue
 db.execute('INSERT INTO review VALUES(?,?,?,?,?,?,?)',(c['id'],json.dumps(p['subject']),p['as_of'],p['accountable_owner'],json.dumps(p['occupation']),json.dumps(p['protection']),json.dumps(p['continuation'])))
 for i,e in enumerate(p['evidence']):
  db.execute('INSERT INTO record VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',(c['id'],i,e['id'],json.dumps(e['binding']),e['window_start'],e['window_end'],e['observed_at'],e['qualification']['standing'],e['qualification']['basis_ref'],e['source_ref'],e['reading'],e['coverage']))
db.executescript('''
CREATE VIEW eligible AS
SELECT e.* FROM record e JOIN review r ON r.id=e.case_id
WHERE (SELECT count(*) FROM record d WHERE d.case_id=e.case_id AND d.id=e.id)=1
AND json_extract(e.binding,'$.relation_id')=json_extract(r.subject,'$.relation_id')
AND json_extract(e.binding,'$.attempt_id')=json_extract(r.subject,'$.attempt_id')
AND json_extract(e.binding,'$.target')=json_extract(r.subject,'$.target')
AND json_extract(e.binding,'$.operation')=json_extract(r.subject,'$.operation')
AND json_extract(e.binding,'$.effect')=json_extract(r.subject,'$.effect')
AND e.wstart<=json_extract(r.subject,'$.start') AND e.wend>=json_extract(r.subject,'$.end') AND e.observed<=r.at
AND e.qualification='qualified_as_supplied' AND length(trim(e.basis))>0 AND length(trim(e.source))>0
AND (e.reading='executed' OR (e.reading='not_executed' AND e.coverage='complete'));
''')
rows=[]
for i,owner,occupation,protection,continuation,at in db.execute('SELECT id,owner,occupation,protection,continuation,at FROM review ORDER BY id'):
 es=db.execute('SELECT id,reading FROM eligible WHERE case_id=? ORDER BY ordinal',(i,)).fetchall()
 kinds={reading for _,reading in es}
 outcome='contested' if len(kinds)>1 else (kinds.pop()+'_as_supplied' if kinds else 'unestablished')
 o=json.loads(occupation);p=json.loads(protection);c=json.loads(continuation)
 occ=o['state'] if o['record_ref'] else 'unknown'
 pr=p['state'] if p['record_ref'] else 'unresolved'
 cs=c['standing']
 if cs=='qualified_as_supplied':
  cs=('standing_as_supplied' if at<c['expires_at'] else 'lapsed_as_supplied') if c['record_ref'] and type(c['expires_at']) is int else 'unresolved'
 elif cs=='unexamined': cs='unresolved'
 rows.append({'id':i,'outcome':outcome,'eligible':[e[0] for e in es],'occupation':occ,'protection':pr,'continuation':cs,'accountable_owner':owner})
# Only now load executable results; not used for ledger calculation.
observed={r['id']:r['actual']['receipt'] for r in json.loads((R/'results/initial_run.json').read_text())['results'] if 'actual' in r}
matches=[{'id':x['id'],'matched':all(observed[x['id']][k]==v for k,v in x.items() if k!='id')} for x in rows]
result={'comparison':'Same-author unblinded SQLite ledger, six output fields; not a measured human comparator. No superiority claim. No invocation not applicable.','summary':{'matched':sum(x['matched'] for x in matches),'different':sum(not x['matched'] for x in matches)},'ledger':rows,'matches':matches}
(R/'results/ledger_comparison.json').write_text(json.dumps(result,indent=2)+'\n')
print(result['summary'])
