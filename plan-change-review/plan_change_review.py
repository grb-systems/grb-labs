"""GRB Labs Plan Change Review: bounded, read-only review of supplied snapshots."""
import argparse
import json
import sys
from collections import defaultdict, Counter
from pathlib import Path

LIMIT=2*1024*1024
MAX_ROWS=1000
SUPPORTED='supported_as_supplied'
CONTRADICTED='contradicted_as_supplied'
UNRESOLVED='unresolved'
LIMITS=dict(whole_plan_certified=False,inventory_completeness_verified=False,
            resource_availability_verified=False,source_authenticity_verified=False,
            semantic_fidelity_established=False,operational_authority='none_from_review',
            recommendation='none',monitoring=False,correction=False,automatic_continuation=False)

def require(condition, label):
    if not condition:
        raise ValueError(label)

def text(value):
    return isinstance(value,str) and bool(value.strip())

def fields(row,names,label,optional=()):
    require(isinstance(row,dict),label+' must be object')
    names=set(names); optional=set(optional)
    require(names<=row.keys() and row.keys()<=names|optional,label+' has missing or unexpected fields')

def strings(row,names,label):
    require(all(text(row[k]) for k in names), label+' requires nonempty strings')

def rows(value,label):
    require(isinstance(value,list) and len(value)<=MAX_ROWS,label+' must be bounded list')

def validate_snapshot(s,label):
    fields(s,['plan_id','occurrence','predecessor','coverage','coverage_ref','annotation','resources','assignments'],label)
    strings(s,['plan_id','occurrence','coverage_ref'],label)
    require(s['predecessor'] is None or text(s['predecessor']),label+' predecessor invalid')
    require(s['coverage'] in ('complete_as_declared','incomplete'),label+' coverage invalid')
    require(isinstance(s['annotation'],str),label+' annotation invalid')
    rows(s['resources'],label+' resources'); rows(s['assignments'],label+' assignments')
    for r in s['resources']:
        fields(r,['id','occurrence','capacity','features','source_ref'],'resource')
        strings(r,['id','occurrence','source_ref'],'resource')
        require(type(r['capacity']) is int and r['capacity']>=0,'invalid resource capacity')
        require(isinstance(r['features'],dict) and len(r['features'])<=MAX_ROWS and
                all(text(k) and (v is None or type(v) is bool) for k,v in r['features'].items()),'invalid features')
    for a in s['assignments']:
        fields(a,['person','resource_id','resource_occurrence','source_ref'],'assignment')
        strings(a,['person','resource_id','resource_occurrence','source_ref'],'assignment')

def validate(packet):
    fields(packet,['schema_version','baseline','candidate','requirements','change_records','approvals','objections'],'packet')
    require(packet['schema_version']=='1.0','unsupported schema')
    validate_snapshot(packet['baseline'],'baseline')
    validate_snapshot(packet['candidate'],'candidate')
    rows(packet['requirements'],'requirements')
    ids=[]
    for q in packet['requirements']:
        require(isinstance(q,dict),'requirement must be object')
        kind=q.get('kind')
        base=['id','source_ref','kind']
        if kind=='capacity':
            more=['resource_id','baseline_resource_occurrence','candidate_resource_occurrence']
        elif kind=='together':
            more=['people']
        elif kind=='feature':
            more=['person','feature_key']
        else:
            raise ValueError('unsupported requirement')
        fields(q,base+more,'requirement')
        strings(q,base+[k for k in more if k!='people'],'requirement')
        ids.append(q['id'])
        if kind=='together':
            rows(q['people'],'people')
            require(q['people'] and all(text(v) for v in q['people']) and len(q['people'])==len(set(q['people'])),'invalid people list')
    require(len(ids)==len(set(ids)),'duplicate requirement identity')
    common=['id','subject','baseline_occurrence','candidate_occurrence','source_ref']
    for k,extra in [('change_records',['reason','qualification','declarant']),
                    ('approvals',['decision']),('objections',['statement','disposition'])]:
        rows(packet[k],k)
        for r in packet[k]:
            fields(r,common+extra,k,optional=['resolution_ref'] if k=='objections' else [])
            strings(r,common+[x for x in extra if x!='qualification'],k)
            require(any(r['subject'].startswith(pre) and text(r['subject'][len(pre):]) for pre in ('assignment:','resource:')), 'invalid record subject')
            if k=='change_records':
                if r['qualification'] is not None:
                    fields(r['qualification'],['reviewer','basis_ref','record_ref'],'qualification')
                    strings(r['qualification'],['reviewer','basis_ref','record_ref'],'qualification')
            elif k=='approvals':
                require(r['decision'] in ('approved','denied'),'invalid approval decision')
            else:
                require(r['disposition'] in ('unresolved','resolved_as_supplied'),'invalid objection disposition')
                require(r.get('resolution_ref') is None or text(r['resolution_ref']),'invalid resolution reference')

def index(rows,key):
    out=defaultdict(list)
    for row in rows: out[row[key]].append(row)
    return out

class Snapshot:
    def __init__(self,s):
        self.data=s
        self.complete=s['coverage']=='complete_as_declared'
        self.resources=index(s['resources'],'id')
        self.assignments=index(s['assignments'],'person')
        self.occurrences=index(s['resources'],'occurrence')
        self.bound={}
        for person,aa in self.assignments.items():
            if len(aa)==1:
                a=aa[0]; rr=self.resources.get(a['resource_id'],[])
                if len(rr)==1 and rr[0]['occurrence']==a['resource_occurrence'] and len(self.occurrences[rr[0]['occurrence']])==1:
                    self.bound[person]=rr[0]
        self.all_assignments_bound=len(self.bound)==len(self.assignments)

    def reading(self,q,side):
        kind=q['kind']
        if kind=='capacity':
            rr=self.resources.get(q['resource_id'],[])
            pin=q[side+'_resource_occurrence']
            if len(rr)!=1 or rr[0]['occurrence']!=pin or len(self.occurrences[pin])!=1:
                return UNRESOLVED
            known=sum(r['id']==q['resource_id'] and r['occurrence']==pin for r in self.bound.values())
            if known>rr[0]['capacity']:
                return CONTRADICTED
            return SUPPORTED if self.complete and self.all_assignments_bound else UNRESOLVED
        if kind=='together':
            known=[self.bound[p] for p in q['people'] if p in self.bound]
            if len({(r['id'],r['occurrence']) for r in known})>1:
                return CONTRADICTED
            return SUPPORTED if self.complete and len(known)==len(q['people']) else UNRESOLVED
        r=self.bound.get(q['person'])
        if r is None: return UNRESOLVED
        v=r['features'].get(q['feature_key'])
        if v is False: return CONTRADICTED
        return SUPPORTED if v is True and self.complete else UNRESOLVED

def material(row,kind):
    if kind=='resource':
        return row['occurrence'],row['capacity'],row['features']
    return row['resource_id'],row['resource_occurrence']

def changes(b,c):
    out=[]
    for kind,one,two in [('resource',b.resources,c.resources),('assignment',b.assignments,c.assignments)]:
        for k in sorted(one.keys()|two.keys()):
            aa=one.get(k,[]); zz=two.get(k,[])
            if len(aa)>1 or len(zz)>1:
                change='unresolved_identity'
            elif kind=='resource' and any(len(s.occurrences[r['occurrence']])!=1 for s,rows_ in ((b,aa),(c,zz)) for r in rows_):
                change='unresolved_identity'
            elif not aa:
                change='added'
            elif not zz:
                change='absent_from_candidate'
            elif material(aa[0],kind)!=material(zz[0],kind):
                change='altered'
            else:
                continue
            out.append((kind+':'+k,change))
    return sorted(out)

TRANSITIONS={(SUPPORTED,SUPPORTED):'preserved',(SUPPORTED,CONTRADICTED):'regression',
             (SUPPORTED,UNRESOLVED):'support_lost_unresolved',(CONTRADICTED,SUPPORTED):'corrected',
             (CONTRADICTED,CONTRADICTED):'persistent_contradiction'}

def reconcile(p):
    validate(p)
    before,after=p['baseline'],p['candidate']
    bound=before['plan_id']==after['plan_id'] and (
        before==after or (before['occurrence']!=after['occurrence'] and after['predecessor']==before['occurrence']))
    b,c=Snapshot(before),Snapshot(after)
    found=[]
    for q in sorted(p['requirements'],key=lambda r:r['id']):
        x,y=b.reading(q,'baseline'),c.reading(q,'candidate')
        found.append(dict(id=q['id'],baseline=x,candidate=y,
                          transition=TRANSITIONS.get((x,y),'unresolved') if bound else 'unresolved'))
    kinds=('change_records','approvals','objections')
    counts={k:Counter(row['id'] for row in p[k]) for k in kinds}
    used={k:set() for k in kinds}
    output=[]
    for subject,kind in changes(b,c) if bound else []:
        matched={}
        for k in kinds:
            matched[k]=sorted([r for r in p[k] if r['subject']==subject and
                r['baseline_occurrence']==before['occurrence'] and r['candidate_occurrence']==after['occurrence'] and
                counts[k][r['id']]==1],key=lambda r:r['id'])
            used[k].update(r['id'] for r in matched[k])
        reasons=matched['change_records']
        if not reasons: reason='none_supplied'
        elif len({r['reason'] for r in reasons})>1: reason='unresolved_conflict'
        elif any(r['qualification'] is not None and r['qualification']['reviewer']!=r['declarant'] for r in reasons):
            reason='separate_qualification_as_supplied'
        else: reason='supplied_unexamined'
        approvals={r['decision'] for r in matched['approvals']}
        ap='not_supplied' if not approvals else 'conflicting' if len(approvals)>1 else next(iter(approvals))+'_as_supplied'
        objections=matched['objections']
        ob='not_supplied' if not objections else ('resolved_as_supplied' if all(r['disposition']=='resolved_as_supplied' and text(r.get('resolution_ref')) for r in objections) else 'unresolved_as_supplied')
        output.append(dict(subject=subject,kind=kind,reason_standing=reason,
                           matched_change_record_ids=[r['id'] for r in reasons],approval_standing=ap,
                           matched_approval_ids=[r['id'] for r in matched['approvals']],objection_standing=ob,
                           matched_objection_ids=[r['id'] for r in objections]))
    receipt=dict(comparison_binding='bound_as_supplied' if bound else 'unresolved',
        annotation_changed=(before['annotation']!=after['annotation']) if bound else None,
        changes=output,requirement_findings=found,
        unmatched_records={k:sorted(set(r['id'] for r in p[k])-used[k]) for k in kinds},
        non_responsibilities=LIMITS.copy())
    return dict(receipt=receipt,supplied_record=p)

def unique_pairs(pairs):
    result={}
    for k,v in pairs:
        require(k not in result,'duplicate JSON key')
        result[k]=v
    return result

def invalid_number(_):
    raise ValueError('nonfinite JSON number')

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    r=sub.add_parser('review')
    r.add_argument('--input',type=Path,required=True)
    r.add_argument('--output',type=Path)
    args=parser.parse_args(argv)
    try:
        with args.input.open('rb') as f:
            raw=f.read(LIMIT+1)
        require(len(raw)<=LIMIT,'input exceeds 2 MiB')
        p=json.loads(raw.decode('utf-8-sig'),object_pairs_hook=unique_pairs,parse_constant=invalid_number)
        result=json.dumps(reconcile(p),indent=2,ensure_ascii=True,allow_nan=False)+'\n'
        if args.output:
            with args.output.open('x',encoding='utf-8',newline='\n') as f: f.write(result)
        else: sys.stdout.write(result)
    except (ValueError,TypeError,KeyError,OSError,RecursionError) as e:
        print('Plan Change Review: '+str(e),file=sys.stderr)
        return 2
    return 0

if __name__=='__main__':
    sys.exit(main())
