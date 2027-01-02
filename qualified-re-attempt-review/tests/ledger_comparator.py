"""Same-author, unblinded ordinary ledger comparator. No candidate loading during reconciliation."""
import json,sqlite3,pathlib
R=pathlib.Path(__file__).resolve().parents[1]
db=sqlite3.connect(':memory:')
db.executescript('''
CREATE TABLE undertaking(id TEXT PRIMARY KEY, old TEXT, proposed TEXT, at INTEGER, prior TEXT, prior_ref TEXT, historical TEXT, related TEXT);
CREATE TABLE condition(case_id TEXT, ordinal INTEGER, record TEXT, rid TEXT, kind TEXT, old TEXT, proposed TEXT, issuer TEXT, basis TEXT, start INTEGER, end INTEGER, sref TEXT);
CREATE TABLE qualification(case_id TEXT, qid TEXT, examined TEXT, reviewer TEXT, basis TEXT, disposition TEXT);
''')
canon=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'))
for c in json.loads((R/'fixtures/cases.json').read_text()):
 p=c['input']
 if p is None:continue
 a,b,h=p['previous'],p['proposed'],p['prior_settlement'];now=p['review_at']
 # Independently compute identity, history and temporal applicability in ledger fields.
 related='different_address' if [a[k] for k in ['relation_id','target','operation','effect']] != [b[k] for k in ['relation_id','target','operation','effect']] else ('same_attempt_id' if a['attempt_id']==b['attempt_id'] else 'same_address_new_attempt')
 historical='unestablished'
 if h and h['subject']==a and h['record_ref'] and a['end']<=h['as_of']<=now:historical=h['outcome']
 db.execute('INSERT INTO undertaking VALUES(?,?,?,?,?,?,?,?)',(c['id'],canon(a),canon(b),now,canon(h),h and h['record_ref'],historical,related))
 for i,e in enumerate(p['condition_records']):
  db.execute('INSERT INTO condition VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',(c['id'],i,canon(e),e['record_id'],e['kind'],canon(e['previous']),canon(e['proposed']),e['issuer'],e['basis_ref'],e['valid_from'],e['valid_until'],e.get('settlement_ref')))
 for q in p['qualification_records']:
  db.execute('INSERT INTO qualification VALUES(?,?,?,?,?,?)',(c['id'],q['qualification_id'],canon(q['examined_record']),q['reviewer'],q['basis_ref'],q['disposition']))
db.executescript('''
CREATE VIEW inspection AS
 SELECT c.*,u.related,u.historical,u.prior_ref,
 (SELECT count(*) FROM condition d WHERE d.case_id=c.case_id AND d.rid=c.rid) AS same_id,
 (c.old=u.old AND c.proposed=u.proposed AND c.start<=u.at AND u.at<c.end) AS applicable,
 EXISTS(SELECT 1 FROM qualification q WHERE q.case_id=c.case_id AND q.examined=c.record AND
 (SELECT count(*) FROM qualification d WHERE d.case_id=q.case_id AND d.qid=q.qid)>1) AS ambiguous_qual,
 EXISTS(SELECT 1 FROM qualification q WHERE q.case_id=c.case_id AND q.examined=c.record AND q.disposition='qualified_as_supplied' AND q.reviewer<>c.issuer AND length(trim(q.reviewer))>0 AND length(trim(q.basis))>0) AS qualified
 FROM condition c JOIN undertaking u ON u.id=c.case_id;
CREATE VIEW eligible AS SELECT * FROM inspection WHERE related='same_address_new_attempt' AND same_id=1 AND applicable AND NOT ambiguous_qual AND qualified
 AND length(trim(basis))>0 AND length(trim(issuer))>0
 AND (kind<>'prior_noncompletion_finality' OR (historical='not_executed_as_supplied' AND sref=prior_ref));
''')
ledger=[]
for i,hist,bind in db.execute('SELECT id,historical,related FROM undertaking ORDER BY id'):
 eligible=db.execute('SELECT rid,kind FROM eligible WHERE case_id=? ORDER BY ordinal',(i,)).fetchall()
 kinds={e[1] for e in eligible}
 ambiguity=db.execute('SELECT count(*) FROM inspection WHERE case_id=? AND (same_id>1 OR (applicable AND ambiguous_qual))',(i,)).fetchone()[0]
 unqualified_risk=db.execute("SELECT count(*) FROM inspection i WHERE case_id=? AND applicable AND kind='duplicate_risk' AND NOT EXISTS(SELECT 1 FROM eligible e WHERE e.case_id=i.case_id AND e.ordinal=i.ordinal)",(i,)).fetchone()[0]
 protective=bool(kinds&{'prior_noncompletion_finality','duplicate_effect_protection'})
 if bind!='same_address_new_attempt':status='outside_same_address_review'
 elif 'duplicate_risk' in kinds:status='contested' if protective else 'duplicate_risk_as_supplied'
 elif ambiguity:status='unresolved_ambiguous_records'
 elif protective and unqualified_risk:status='unresolved_counterclaim'
 elif len(kinds)==2:status='both_protective_bases_as_supplied'
 elif kinds=={'prior_noncompletion_finality'}:status='final_noncompletion_supported_as_supplied'
 elif kinds=={'duplicate_effect_protection'}:status='duplicate_protection_supported_as_supplied'
 else:status='unestablished'
 ledger.append({'id':i,'subject_relation':bind,'prior_outcome':hist,'repeat_condition':status,'qualified_records':[{'id':a,'kind':b} for a,b in eligible]})
# Only compare after all rows calculated.
actual={r['id']:r['actual']['receipt'] for r in json.loads((R/'results/initial_run.json').read_text())['results'] if 'actual' in r}
matches=[{'id':r['id'],'matched':all(actual[r['id']][k]==v for k,v in r.items() if k!='id')} for r in ledger]
report={'comparison':'Same-author unblinded SQLite review of four material fields, not independent human study. Ordinary ledger may suffice; no superiority claim.','summary':{'matched':sum(m['matched'] for m in matches),'different':sum(not m['matched'] for m in matches)},'ledger':ledger,'matches':matches}
(R/'results/ledger_comparison.json').write_text(json.dumps(report,indent=2)+'\n')
print(report['summary'])
