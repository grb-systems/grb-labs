#!/usr/bin/env python3
"""GRB Source Coverage Audit, local supplied-record reconciliation only."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path
import re
import sys

MAX_INPUT_BYTES = 2 * 1024 * 1024
MAX_ITEMS, MAX_RECORDS = 2000, 5000
COORD_KEYS = ('collection','source_id','relative_path','version_label','start_line','end_line')
QUALIFICATION = {
    'source_discovery':'not_performed','source_universe_completeness':'not_established',
    'inventory_independence':'not_authenticated','record_authenticity':'not_authenticated',
    'examination_competence':'not_evaluated','semantic_fidelity_or_truth':'not_evaluated',
    'absence_inferred':False,'automatic_search_or_recruitment':False,
    'authority_granted':False,'actuation':'none'
}
DERIVATION = {'independently_supplied':'independent_as_supplied_not_authenticated',
              'examination_derived':'circular_as_supplied','unspecified':'derivation_unspecified'}
AXES = ('recovery_current_as_recorded','examination_standing','depth','disposition','stratum','temporal_standing')

class InvalidInput(ValueError):
    pass

def require(condition, message):
    if not condition:
        raise InvalidInput(message)

def fields(row, keys, where):
    require(isinstance(row, dict) and set(row) == set(keys), f'{where}: field contract mismatch')

def text(value, where, nullable=False):
    if nullable and value is None:
        return
    require(isinstance(value,str) and 0 < len(value) <= 4096 and bool(value.strip()), f'{where}: expected bounded nonempty text')
    value.encode('utf-8','strict')

def enum(value, choices, where):
    require(isinstance(value,str) and value in choices, f'{where}: unsupported value')

def timestamp(value, where):
    require(isinstance(value,str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?Z',value) is not None,f'{where}: expected UTC timestamp')
    try:
        return datetime.fromisoformat(value[:-1]+'+00:00')
    except ValueError as e:
        raise InvalidInput(f'{where}: invalid UTC timestamp') from e

def coordinate(row, where):
    fields(row, COORD_KEYS, where)
    for k in COORD_KEYS[:4]:
        text(row[k],where+'.'+k)
    require(type(row['start_line']) is int and type(row['end_line']) is int and 1 <= row['start_line'] <= row['end_line'],where+': invalid line range')
    return tuple(row[k] for k in COORD_KEYS)

def validate(obj):
    fields(obj, ('schema_version','audit_id','as_of','inventory','records'), 'input')
    require(obj['schema_version']=='1.0','schema version unsupported')
    text(obj['audit_id'],'audit_id')
    as_of=timestamp(obj['as_of'],'as_of')
    inv=obj['inventory']
    fields(inv, ('inventory_id','unit','scope','derivation_as_supplied','derivation_basis_as_supplied','completeness_as_supplied','items'),'inventory')
    for k in ('inventory_id','scope','completeness_as_supplied'):
        text(inv[k],'inventory.'+k)
    text(inv['derivation_basis_as_supplied'],'inventory.derivation_basis_as_supplied',nullable=True)
    require(inv['unit']=='exact_occurrence','inventory unit unsupported')
    enum(inv['derivation_as_supplied'],DERIVATION,'inventory derivation')
    items,records=inv['items'],obj['records']
    require(isinstance(items,list) and len(items)<=MAX_ITEMS,'inventory item limit or format')
    require(isinstance(records,list) and len(records)<=MAX_RECORDS,'record limit or format')
    for i,item in enumerate(items):
        where=f'item {i}'
        fields(item,('occurrence_id','coordinate','stratum','content_sha256_as_supplied'),where)
        text(item['occurrence_id'],where+'.occurrence_id')
        coordinate(item['coordinate'],where+'.coordinate')
        enum(item['stratum'],('flagged','pass_side','abstained','unspecified'),where+'.stratum')
        h=item['content_sha256_as_supplied']
        require(h is None or isinstance(h,str) and re.fullmatch('[0-9a-f]{64}',h) is not None,where+': invalid supplied fingerprint')
    for i,r in enumerate(records):
        where=f'record {i}'
        require(isinstance(r,dict),where+': object required')
        common=('record_id','occurrence_id','coordinate','observed_at','kind')
        kind=r.get('kind')
        if kind=='recovery':
            fields(r,common+('recovery',),where)
            enum(r['recovery'],('recovered','unavailable','not_attempted','unresolved'),where+'.recovery')
        elif kind=='examination':
            fields(r,common+('event_id','examination','depth','disposition'),where)
            text(r['event_id'],where+'.event_id')
            enum(r['examination'],('recorded','explicitly_skipped'),where+'.examination')
            enum(r['depth'],('full','excerpt','skim','unspecified','not_applicable'),where+'.depth')
            enum(r['disposition'],('agreement','discrepancy','abstained','unspecified','not_applicable'),where+'.disposition')
            require((r['depth']=='not_applicable' and r['disposition']=='not_applicable') if r['examination']=='explicitly_skipped' else (r['depth']!='not_applicable' and r['disposition']!='not_applicable'),where+': incompatible examination fields')
        else:
            raise InvalidInput(where+': unknown record kind')
        text(r['record_id'],where+'.record_id')
        text(r['occurrence_id'],where+'.occurrence_id')
        coordinate(r['coordinate'],where+'.coordinate')
        require(timestamp(r['observed_at'],where+'.observed_at')<=as_of,where+': timestamp beyond cutoff; not in first-cast input scope')

def ckey(row):
    return tuple(row['coordinate'][k] for k in COORD_KEYS)

def canonical(row):
    return json.dumps(row,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)

def review(obj):
    validate(obj)
    inv=obj['inventory']; items=inv['items']; records=obj['records']; issues=[]
    by_id=defaultdict(list); by_coord=defaultdict(list)
    for item in items:
        by_id[item['occurrence_id']].append(item)
        by_coord[ckey(item)].append(item)
    ambiguous=set()
    for ident,group in by_id.items():
        if len(group)>1:
            ambiguous.add(ident); issues.append('duplicate_inventory_id:'+ident)
    for group in by_coord.values():
        if len(group)>1:
            ids=list(dict.fromkeys(it['occurrence_id'] for it in group))
            ambiguous.update(ids); issues.append('duplicate_inventory_coordinate:'+','.join(ids))
    denominator=None if ambiguous else len(items)
    if ambiguous:
        issues.append('denominator_ambiguous')
    deriv=inv['derivation_as_supplied']
    dqual={k:inv[k] for k in ('inventory_id','unit','scope','derivation_as_supplied','derivation_basis_as_supplied','completeness_as_supplied')}
    dqual.update(basis_standing='ambiguous_inventory' if denominator is None else 'empty_inventory' if denominator==0 else DERIVATION[deriv],
                 raw_inventory_rows=len(items),denominator=denominator,inventory_independence_authenticated=False,
                 source_universe_completeness_established=False,
                 ambiguous_occurrence_ids=list(dict.fromkeys(it['occurrence_id'] for it in items if it['occurrence_id'] in ambiguous)))
    by_record_id=defaultdict(set)
    for r in records:
        by_record_id[r['record_id']].add(canonical(r))
    inconsistent={rid for rid,variants in by_record_id.items() if len(variants)>1}
    seen=set(); bindings=[]; matches=defaultdict(list)
    for pos,r in enumerate(records):
        rid=r['record_id']; ident=r['occurrence_id']; ck=ckey(r); sig=canonical(r)
        if rid in inconsistent:
            standing='conflicting_record_id'
        elif sig in seen:
            standing='duplicate_exact'
        elif ident in ambiguous or any(it['occurrence_id'] in ambiguous for it in by_coord.get(ck,[])):
            standing='ambiguous_inventory_binding'
        elif ident in by_id and ckey(by_id[ident][0])==ck:
            standing='matched'; matches[ident].append((pos,r))
        elif ident in by_id or ck in by_coord:
            standing='coordinate_mismatch'
        else:
            standing='outside_inventory'
        seen.add(sig)
        bindings.append({'position':pos,'record_id':rid,'standing':standing})
        if standing not in ('matched','ambiguous_inventory_binding'):
            issues.append(f'{"duplicate_exact_record" if standing=="duplicate_exact" else standing}:{pos}')
    rows=[]
    if denominator is not None:
        for it in items:
            ident=it['occurrence_id']; matched=matches[ident]
            reclam=[r for _,r in matched if r['kind']=='recovery']
            exams=defaultdict(list)
            for _,r in matched:
                if r['kind']=='examination': exams[r['event_id']].append(r)
            recovery='unresolved'; recovery_time=None; recovery_conflict=False
            if reclam:
                recovery_time=max(timestamp(r['observed_at'],'recovery') for r in reclam)
                outcomes={r['recovery'] for r in reclam if timestamp(r['observed_at'],'recovery')==recovery_time}
                if len(outcomes)==1: recovery=next(iter(outcomes))
                else:
                    recovery_conflict=True; issues.append('conflicting_recovery_time:'+ident)
            event_conflict=False; undisputed=[]; skips=[]
            for event_id,group in exams.items():
                # Separate observations of a single event must agree on immutable supplied event standing.
                readings={(r['observed_at'],r['examination'],r['depth'],r['disposition']) for r in group}
                if len(readings)>1:
                    event_conflict=True; issues.append('conflicting_examination_event:'+ident+'/'+event_id)
                    continue
                r=group[0]
                if r['examination']=='recorded': undisputed.append(r)
                else: skips.append(r)
            depth=disposition='not_applicable'; exam_standing='no_record'
            latest=None
            if undisputed:
                latest=max(timestamp(r['observed_at'],'examination') for r in undisputed)
                selected={(r['depth'],r['disposition']) for r in undisputed if timestamp(r['observed_at'],'examination')==latest}
                if len(selected)==1: depth,disposition=next(iter(selected))
                else:
                    event_conflict=True; issues.append('conflicting_latest_examination_summary:'+ident)
            if event_conflict:
                exam_standing='contested'; depth=disposition='contested'
            elif undisputed: exam_standing='recorded'
            elif skips: exam_standing='explicitly_skipped'
            temporal='unresolved' if not matched else 'as_of_recorded'
            if event_conflict or recovery_conflict: temporal='contested_as_recorded'
            elif exam_standing=='recorded' and recovery=='unavailable' and recovery_time is not None and latest is not None and latest<recovery_time:
                temporal='historical_examination_with_current_non_recovery_as_recorded'
            rows.append({'occurrence_id':ident,'recovery_current_as_recorded':recovery,'examination_standing':exam_standing,
                         'depth':depth,'disposition':disposition,'stratum':it['stratum'],'distinct_recorded_examination_events':len(undisputed),
                         'matched_record_positions':[pos for pos,_ in matched],'temporal_standing':temporal})
    if denominator is None:
        axis_counts=strata=recorded=events=fraction=percent=None
        percent_standing='undefined_ambiguous_inventory'
    else:
        axis_counts={axis:dict(sorted(Counter(row[axis] for row in rows).items())) for axis in AXES}
        strata={}
        for row in rows:
            s=strata.setdefault(row['stratum'],{'declared':0,'recorded':0,'contested':0})
            s['declared']+=1; s['recorded']+=int(row['examination_standing']=='recorded'); s['contested']+=int(row['examination_standing']=='contested')
        recorded=sum(r['examination_standing']=='recorded' for r in rows)
        events=sum(r['distinct_recorded_examination_events'] for r in rows)
        fraction={'numerator':recorded,'denominator':denominator} if denominator else None
        percent=None
        if denominator==0:
            percent_standing='undefined_empty_inventory'; issues.append('empty_inventory')
        elif deriv=='examination_derived':
            percent_standing='withheld_circular_denominator'; issues.append('circular_denominator_as_supplied')
        elif deriv=='unspecified':
            percent_standing='withheld_unspecified_derivation'; issues.append('inventory_derivation_unspecified')
        else:
            percent_standing='declared_inventory_only'
            percent=str((Decimal(recorded)*100/denominator).quantize(Decimal('.01'),rounding=ROUND_HALF_UP))
    return {'schema_version':'1.0','tool':'grb-source-coverage-audit-first-cast','audit_id':obj['audit_id'],'as_of':obj['as_of'],
            'input_as_supplied':obj,'denominator_qualification':dqual,'record_bindings':bindings,'occurrence_findings':rows,
            'summary':{'axis_counts':axis_counts,'by_stratum':strata,'recorded_distinct_occurrences':recorded,'recorded_distinct_examination_events':events,
                       'recorded_fraction':fraction,'bounded_coverage_percent':percent,'percent_standing':percent_standing},
            'issues':issues,'qualification':dict(QUALIFICATION)}

def reject_pairs(pairs):
    out={}
    for k,v in pairs:
        require(k not in out,'duplicate JSON key: '+k)
        out[k]=v
    return out

def reject_constant(s):
    raise InvalidInput('nonfinite JSON constant: '+s)

def load(path):
    with path.open('rb') as f:
        data=f.read(MAX_INPUT_BYTES+1)
    require(len(data)<=MAX_INPUT_BYTES,'input byte limit exceeded')
    return json.loads(data.decode('utf-8','strict'),object_pairs_hook=reject_pairs,parse_constant=reject_constant)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='command',required=True)
    command=sub.add_parser('review',help='review one explicitly supplied local JSON inventory')
    command.add_argument('--input',required=True,type=Path)
    command.add_argument('--output',type=Path,help='optional new receipt file; existing files refused')
    args=p.parse_args()
    try:
        result=review(load(args.input))
        data=(json.dumps(result,ensure_ascii=True,indent=2,allow_nan=False)+'\n').encode('utf-8')
        if args.output:
            with args.output.open('xb') as f: f.write(data)
        else:
            sys.stdout.buffer.write(data)
        return 0
    except (InvalidInput,ValueError,UnicodeError,OSError,RecursionError) as e:
        print('Source Coverage Audit: '+str(e),file=sys.stderr)
        return 2
if __name__=='__main__':
    sys.exit(main())
