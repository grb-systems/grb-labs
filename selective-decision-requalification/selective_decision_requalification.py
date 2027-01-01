#!/usr/bin/env python3
"""GRB Selective Decision Requalification, bounded supplied-record review."""
import argparse
import json
import re
import sys
from pathlib import Path

LIMITS = {
    'authority_granted': False, 'historical_truth_authenticated': False,
    'dependency_discovered': False, 'materiality_independently_established': False,
    'external_verification_performed': False, 'automatic_reopening_recruited': False,
    'remediation_authorized': False, 'actuation': 'none', 'monitoring_started': False,
}
def nonempty(x):
    return isinstance(x, str) and bool(x.strip())

def safe_dict(x):
    return x if isinstance(x, dict) else {}

def records_ambiguous(records, key):
    seen = {}
    for record in records:
        if not isinstance(record, dict) or not nonempty(record.get(key)):
            continue
        rid = record[key]
        if rid in seen and record != seen[rid]:
            return True
        seen[rid] = record
    return False

def correction_identity(chain, correction, current):
    unresolved = ('unresolved', 'unresolved')
    if not isinstance(chain, list) or len(chain)<2 or not isinstance(correction, dict):
        return unresolved
    required = ('occurrence_id','relation_id','source_coordinate','revision_label','content_sha256')
    seen, seen_coords = set(), set()
    previous = None
    relation = correction.get('relation_id')
    if not nonempty(relation) or not nonempty(correction.get('basis_ref')):
        return unresolved
    for entry in chain:
        if not isinstance(entry, dict) or not all(nonempty(entry.get(k)) for k in required):
            return unresolved
        if (entry['occurrence_id'] in seen or entry['source_coordinate'] in seen_coords
                or entry['relation_id'] != relation or 'supersedes' not in entry
                or entry['supersedes'] != previous
                or re.fullmatch('[0-9a-f]{64}',entry['content_sha256']) is None):
            return unresolved
        seen.add(entry['occurrence_id']); seen_coords.add(entry['source_coordinate'])
        previous = entry['occurrence_id']
    prior, now = chain[-2:]
    if (current != now['occurrence_id'] or correction.get('replacement_occurrence_id')!=current
            or correction.get('prior_occurrence_id')!=prior['occurrence_id']):
        return unresolved
    if now['revision_label']==prior['revision_label']:
        ident='bound_same_revision_supersession'
    else:
        earlier=[r for r in chain[:-2] if r['revision_label']==now['revision_label']]
        if earlier:
            ident=('bound_reused_revision_matching_earlier_fingerprint'
                   if any(x['content_sha256']==now['content_sha256'] for x in earlier)
                   else 'bound_reused_revision_different_fingerprint')
        else:
            ident='bound_distinct_revision'
    compare=('same_as_prior_as_supplied' if now['content_sha256']==prior['content_sha256']
             else 'different_from_prior_as_supplied')
    return ident,compare

def supported(record):
    return (isinstance(record, dict) and record.get('basis_standing')=='supported_as_supplied'
            and nonempty(record.get('basis_ref')))

def materiality_review(correction):
    m=safe_dict(correction.get('materiality_record'))
    keys=('prior_occurrence_id','replacement_occurrence_id','relation_id')
    if not supported(m) or not all(m.get(k)==correction.get(k) for k in keys):
        return 'unresolved'
    if m.get('standing')=='changed': return 'changed_as_supplied'
    if m.get('standing')=='unchanged': return 'unchanged_as_supplied'
    return 'unresolved'

def scope_review(scope, undertaking_id):
    scope=safe_dict(scope)
    ids=scope.get('undertaking_ids')
    coverage=scope.get('coverage')
    if not isinstance(ids,list) or not all(nonempty(i) for i in ids) or coverage not in ('complete_as_declared','incomplete_as_declared'):
        return 'unresolved'
    if undertaking_id in ids: return 'in_scope_as_supplied'
    if coverage=='complete_as_declared': return 'out_of_scope_as_supplied'
    return 'unresolved'

def dependency_review(decision, correction):
    rows=decision.get('dependency_records')
    if not isinstance(rows,list) or records_ambiguous(rows,'record_id'):
        return 'unresolved',[]
    target = {'decision_id':decision['decision_id'], 'undertaking_id':decision['undertaking_id'],
        'relation_id':correction['relation_id'], 'occurrence_id':correction['prior_occurrence_id']}
    states={'used':set(),'non_use':set()}
    unexamined=set()
    unknown_relevant=False
    for r in rows:
        if not isinstance(r,dict):
            unknown_relevant=True
            continue
        # A demonstrably different address is retained but not used for this review.
        if any(k in r and nonempty(r[k]) and r[k]!=v for k,v in target.items()):
            continue
        if not all(r.get(k)==v for k,v in target.items()):
            unknown_relevant=True
            continue
        state=r.get('standing')
        if state not in ('used','non_use'):
            unknown_relevant=True
        elif supported(r) and nonempty(r.get('record_id')):
            states[state].add(r['record_id'])
        else:
            unexamined.add(state)
    ids=sorted(states['used']|states['non_use'])
    if states['used'] and states['non_use']:
        return 'conflict_as_supplied',ids
    if ((states['used'] and 'non_use' in unexamined) or
            (states['non_use'] and 'used' in unexamined)):
        return 'conflict_unexamined',ids
    if unknown_relevant:
        return 'unresolved',ids
    if states['used']: return 'used_as_supplied',ids
    if states['non_use']: return 'non_use_as_supplied',ids
    return 'unresolved',[]

def consequence_review(d):
    r=safe_dict(d.get('consequence_record'))
    if not supported(r) or any(r.get(k)!=d[k] for k in ('decision_id','undertaking_id')):
        return 'unresolved'
    standing=r.get('standing')
    if standing=='not_performed': return 'not_performed_as_supplied'
    if standing in ('attempt_recorded_effect_unverified','effect_established_as_supplied'):
        return standing
    return 'unresolved'

def impact_review(identity, scope, dep, materiality):
    if identity=='unresolved':return 'unresolved','correction_identity_unresolved'
    if scope=='out_of_scope_as_supplied':return 'unaffected','scope_excluded_as_supplied'
    if dep=='conflict_as_supplied':return 'unresolved','dependency_conflict'
    if dep=='conflict_unexamined':return 'unresolved','dependency_counterclaim_unexamined'
    if dep=='unresolved':return 'unresolved','dependency_unresolved'
    if dep=='non_use_as_supplied':return 'unaffected','supported_non_use'
    if scope=='unresolved':return 'unresolved','scope_unresolved'
    if materiality=='unresolved':return 'unresolved','materiality_unresolved'
    if materiality=='unchanged_as_supplied':return 'unaffected','supported_unchanged_relation'
    return 'affected','material_reliance'

def consequence_examination(impact, standing):
    if impact in ('affected','unresolved') and standing=='unresolved':
        return 'consequence_standing_unresolved'
    if standing in ('attempt_recorded_effect_unverified','effect_established_as_supplied'):
        if impact=='affected':return 'consequential_history_requires_examination'
        if impact=='unresolved':return 'consequential_link_unresolved'
    return 'not_indicated_by_this_review'

def review(packet):
    if not isinstance(packet,dict) or packet.get('schema_version')!='0.1':
        raise ValueError('Expected review packet schema_version 0.1')
    decisions=packet.get('decisions')
    if not isinstance(decisions,list) or not all(isinstance(d,dict) and nonempty(d.get('decision_id')) and nonempty(d.get('undertaking_id')) for d in decisions):
        raise ValueError('An explicit decision inventory is required')
    if len({d['decision_id'] for d in decisions}) != len(decisions):
        raise ValueError('Decision inventory has duplicate IDs')
    correction=safe_dict(packet.get('correction'))
    current=packet.get('current_occurrence_id')
    identity,content=correction_identity(packet.get('occurrences'),correction,current)
    materiality=materiality_review(correction) if identity!='unresolved' else 'unresolved'
    rows=[]
    for d in decisions:
        if identity=='unresolved':
            scope=dep='unresolved';ids=[]
        else:
            scope=scope_review(correction.get('scope'),d['undertaking_id'])
            dep,ids=dependency_review(d,correction)
        impact,reason=impact_review(identity,scope,dep,materiality)
        con=consequence_review(d)
        rows.append({'decision_id':d['decision_id'],'scope':scope,'dependency':dep,
            'impact':impact,'reason':reason,'consequence_standing':con,
            'consequence_examination':consequence_examination(impact,con),
            'matched_dependency_ids':ids})
    return {'schema_version':'0.1','tool':'grb-selective-decision-requalification-first-cast',
        'identity':identity,'historical_prior_status':'unresolved' if identity=='unresolved' else 'superseded_as_supplied',
        'prior_occurrence_id_as_supplied':correction.get('prior_occurrence_id'),
        'current_occurrence_id_as_supplied':current,'content_comparison':content,
        'materiality':materiality,'decisions':rows,
        **{state+'_decisions':sorted(r['decision_id'] for r in rows if r['impact']==state)
           for state in ('affected','unaffected','unresolved')},
        'limits':dict(LIMITS), 'input_as_supplied':packet,
        'standing':'Structural supplied-record review only. No authenticity, actual reliance, semantic materiality, external effect, permission or enforcement established. Groups are limited to the supplied correction and inventory.'}

def unique_object(items):
    d={}
    for k,v in items:
        if k in d:raise ValueError('duplicate JSON key: '+k)
        d[k]=v
    return d

def no_constant(value):
    raise ValueError('nonstandard JSON constant: '+value)

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='command',required=True)
    r=sub.add_parser('review',help='review explicitly supplied JSON only')
    r.add_argument('--input',required=True,type=Path)
    r.add_argument('--output',type=Path,help='new receipt path; stdout by default')
    args=p.parse_args(argv)
    try:
        packet=json.loads(args.input.read_text(encoding='utf-8'),object_pairs_hook=unique_object,parse_constant=no_constant)
        data=(json.dumps(review(packet),indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode('utf-8')
        if args.output:
            with args.output.open('xb') as f:f.write(data)
        else:sys.stdout.buffer.write(data)
        return 0
    except (ValueError,TypeError,OSError,UnicodeError,RecursionError) as exc:
        print('Review not returned: '+str(exc),file=sys.stderr)
        return 2
if __name__=='__main__':raise SystemExit(main())
