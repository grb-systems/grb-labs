"""Ordinary relational ledger comparison. Same author, unblinded, no candidate import."""
import json, sqlite3, sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
S,C,U='supported_as_supplied','contradicted_as_supplied','unresolved'
def ledger(p):
    db=sqlite3.connect(':memory:')
    db.executescript("""
    create table plan(side text, pid text, occ text, prev text, complete int, annotation text);
    create table resource(side text, id text, occ text, cap int, features text);
    create table assignment(side text, person text, rid text, rocc text);
    create table observations(category text,id text,subject text,before_occ text,after_occ text,value text, qualified int, resolved int);
    create view bound as select a.side,a.person,r.id,r.occ,r.features from assignment a join resource r on a.side=r.side and a.rid=r.id and a.rocc=r.occ
      where (select count(*) from assignment aa where aa.side=a.side and aa.person=a.person)=1
        and (select count(*) from resource rr where rr.side=r.side and rr.id=r.id)=1
        and (select count(*) from resource rr where rr.side=r.side and rr.occ=r.occ)=1;
    """)
    for side in ('baseline','candidate'):
        s=p[side]
        db.execute('insert into plan values(?,?,?,?,?,?)',(side,s['plan_id'],s['occurrence'],s['predecessor'],s['coverage']=='complete_as_declared',s['annotation']))
        db.executemany('insert into resource values(?,?,?,?,?)',[(side,r['id'],r['occurrence'],r['capacity'],json.dumps(r['features'],sort_keys=True)) for r in s['resources']])
        db.executemany('insert into assignment values(?,?,?,?)',[(side,a['person'],a['resource_id'],a['resource_occurrence']) for a in s['assignments']])
    for category in ('change_records','approvals','objections'):
        for r in p[category]:
            q=r.get('qualification')
            db.execute('insert into observations values(?,?,?,?,?,?,?,?)',(category,r['id'],r['subject'],r['baseline_occurrence'],r['candidate_occurrence'],r.get('reason',r.get('decision',r.get('statement'))),bool(q and q['reviewer']!=r['declarant']),r.get('disposition')=='resolved_as_supplied' and bool(r.get('resolution_ref'))))
    binding=db.execute("select b.pid=c.pid and b.occ<>c.occ and c.prev=b.occ from plan b,plan c where b.side='baseline' and c.side='candidate'").fetchone()[0]
    binding=bool(binding) or p['baseline']==p['candidate']
    findings=[]
    for req in sorted(p['requirements'],key=lambda r:r['id']):
        readings=[]
        for side in ('baseline','candidate'):
            complete=db.execute('select complete from plan where side=?',(side,)).fetchone()[0]
            if req['kind']=='capacity':
                rr=db.execute('select cap from resource r where side=? and id=? and occ=? and (select count(*) from resource where side=r.side and id=r.id)=1 and (select count(*) from resource where side=r.side and occ=r.occ)=1',(side,req['resource_id'],req[side+'_resource_occurrence'])).fetchall()
                count=db.execute('select count(*) from bound where side=? and id=? and occ=?',(side,req['resource_id'],req[side+'_resource_occurrence'])).fetchone()[0]
                all_bound=db.execute('select (select count(distinct person) from assignment where side=?)=(select count(*) from bound where side=?)',(side,side)).fetchone()[0]
                reading=U if len(rr)!=1 else C if count>rr[0][0] else S if complete and all_bound else U
            elif req['kind']=='together':
                marks=','.join('?' for _ in req['people'])
                rr=db.execute(f'select count(*),count(distinct id||char(0)||occ) from bound where side=? and person in ({marks})',(side,*req['people'])).fetchone()
                reading=C if rr[1]>1 else S if complete and rr[0]==len(req['people']) else U
            else:
                rr=db.execute('select features from bound where side=? and person=?',(side,req['person'])).fetchone()
                flag=json.loads(rr[0]).get(req['feature_key']) if rr else None
                reading=C if flag is False else S if flag is True and complete else U
            readings.append(reading)
        transitions={(S,S):'preserved',(S,C):'regression',(S,U):'support_lost_unresolved',(C,S):'corrected',(C,C):'persistent_contradiction'}
        findings.append(dict(id=req['id'],baseline=readings[0],candidate=readings[1],transition=transitions.get(tuple(readings),'unresolved') if binding else 'unresolved'))
    changes=[]; used={k:set() for k in ('change_records','approvals','objections')}
    if binding:
        for table,key,cols in [('resource','id','occ,cap,features'),('assignment','person','rid,rocc')]:
            for (keyval,) in db.execute(f'select distinct {key} from {table} order by {key}'):
                before=db.execute(f"select {cols} from {table} where side='baseline' and {key}=?",(keyval,)).fetchall()
                after=db.execute(f"select {cols} from {table} where side='candidate' and {key}=?",(keyval,)).fetchall()
                if len(before)>1 or len(after)>1: kind='unresolved_identity'
                elif not before: kind='added'
                elif not after: kind='absent_from_candidate'
                elif before!=after: kind='altered'
                else: continue
                subject=table+':'+keyval
                rr={}
                for k in used:
                    rr[k]=db.execute("""select id,value,qualified,resolved from observations o where category=? and subject=? and before_occ=? and after_occ=? and (select count(*) from observations where category=o.category and id=o.id)=1 order by id""",(k,subject,p['baseline']['occurrence'],p['candidate']['occurrence'])).fetchall()
                    used[k].update(a[0] for a in rr[k])
                r,a,o=rr['change_records'],rr['approvals'],rr['objections']
                reasons=set(x[1] for x in r)
                approvals=set(x[1] for x in a)
                changes.append(dict(subject=subject,kind=kind,reason_standing='none_supplied' if not r else 'unresolved_conflict' if len(reasons)>1 else 'separate_qualification_as_supplied' if any(x[2] for x in r) else 'supplied_unexamined',matched_change_record_ids=[x[0] for x in r],
                           approval_standing='not_supplied' if not a else 'conflicting' if len(approvals)>1 else next(iter(approvals))+'_as_supplied',matched_approval_ids=[x[0] for x in a],
                           objection_standing='not_supplied' if not o else 'resolved_as_supplied' if all(x[3] for x in o) else 'unresolved_as_supplied',matched_objection_ids=[x[0] for x in o]))
    unmatched={k:sorted(set(x[0] for x in db.execute('select id from observations where category=?',(k,)))-v) for k,v in used.items()}
    db.close()
    return dict(comparison_binding='bound_as_supplied' if binding else 'unresolved',annotation_changed=p['baseline']['annotation']!=p['candidate']['annotation'] if binding else None,changes=sorted(changes,key=lambda a:a['subject']),requirement_findings=findings,unmatched_records=unmatched)
cases=json.loads((root/'frozen/cases.json').read_text()); exps=json.loads((root/'frozen/expected_receipts.json').read_text())
results=[]
for case,exp in zip(cases,exps):
    if not case['invoke']: continue
    actual=ledger(case['input'])
    wanted={k:exp['receipt'][k] for k in actual}
    results.append(dict(id=case['id'],matched=actual==wanted,actual=actual,expected=wanted))
summary=dict(matched=sum(x['matched'] for x in results),different=sum(not x['matched'] for x in results))
report=dict(standing='same-author unblinded ordinary relational ledger; no comparative superiority, human-time savings, or independent validation',summary=summary,results=results)
with Path(sys.argv[1]).open('x',encoding='utf-8') as f:json.dump(report,f,indent=2);f.write('\n')
print(summary)
sys.exit(bool(summary['different']))
