"""Pre-implementation frozen test preparation; synthetic analogue of the worked MQRS reserve occurrence."""
import copy,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def cp(x):return copy.deepcopy(x)
def put(p,x):p.write_bytes((json.dumps(x,ensure_ascii=True,indent=2)+'\n').encode('utf-8'))
def relation(rid,text,standing,warrant,constraints,open_joints=None,qualifier_refs=None,receipt_refs=None,access='not_checked'):
 return {'relation_id':rid,'articulation':text,'source_coordinate':'synthetic-archive:'+rid,'reachability_as_supplied':access,'qualification':{'standing':standing,'warrant':warrant,'constraints':constraints,'open_joints':[] if open_joints is None else open_joints,'qualifier_refs':[] if qualifier_refs is None else qualifier_refs,'receipt_refs':[] if receipt_refs is None else receipt_refs}}
A=relation('plan-A','Maintain Plan A.','retained','synthetic prior return',['No change to Plan A authorized.'])
B=relation('candidate-B','Search Addendum B.','candidate reserve','synthetic prior return',['Not recruited.'])
C=relation('examine-C','Examination C.','supported','synthetic prior return',['Execution unexamined.'],['Execution evidence not supplied.'],[{'handle':'synthetic-review:qualifier-C','standing':'unresolved'}])
D=relation('private-D','Unselected developmental material.','deferred','synthetic prior return',['Remain in reserve.'])
U=relation('unfinished-U','The candidate relationship may extend to…','unresolved','synthetic unfinished articulation',[],['Completion not established.'])
T=relation('trace-T','A literal edit reproduced the derivative bytes.','observed synthetic replay','synthetic trace receipt',['Historical operation and attribution not established.','Meaning and fidelity unassessed.'],[],[],[{'kind':'provenance_trace','handle':'synthetic-trace:PT01','standing':'reproduced','limits':['Historical linkage not established.','Semantic fidelity not evaluated.','Authority not granted.']}])
S=relation('source-S','A positive supplied assertion remains.','supplied assertion','synthetic handoff packet',['Cited occurrence not recovered.'],['Historical effect unestablished.'],[{'handle':'synthetic-source:missing','standing':'unresolved'}],[{'kind':'source_return','handle':'synthetic-source:receipt','standing':'id_not_found','limits':['No passage recovered.']}],access='supplied_not_recovered')
env={'current_undertaking':'Audit the retained arrangements.','prior_open_undertaking':'Conduct Examination C.','scope_constraints':['Audit only; no follow-up authorization.'],'global_notes':[]}
def inv(*rels):return {'schema_version':'1.0','relations':list(cp(rels))}
def req(choices,env_=env):return {'schema_version':'1.0','selection':[{'relation_id':i,'carrier':mode}for i,mode in choices],'envelope':cp(env_)}
def expected_row(r,mode):
 # Expected output is derived from hand-selected input literals, not from a constructor.
 row={'relation_id':r['relation_id'],'carrier':mode,'source_coordinate':r['source_coordinate'],'reachability_as_supplied':r['reachability_as_supplied'],'qualification':cp(r['qualification'])}
 if mode=='inline':row['articulation']=r['articulation']
 return row
negative={'selection_sufficiency':'not_evaluated','qualification_sufficiency':'not_evaluated','source_reachability':'not_checked','source_authenticity':'not_verified','semantic_fidelity':'not_evaluated','historical_attribution':'not_established','human_recognition':'not_evaluated','authority_granted':False,'continuation_recruited':False,'external_access':False,'actuation':'none'}
cases=[];expected={}
def add(cid,desc,i,r,rows=None,*,status='cast',issue=None,mode='cast',existing=False,env_expect=None,raw=None):
 case={'case':cid,'description':desc,'invocation':mode,'inventory':cp(i),'request':cp(r),'output_preexists':existing}
 if raw:case['raw_config']=raw
 cases.append(case)
 result={'receipt_status':status,'exit_code':0 if status=='cast' else None if mode=='none' else 2,'artifact_created':status=='cast','existing_output_unchanged':existing,'input_unchanged':True,'no_other_files_created':True}
 if issue is not None:result['required_issue']=issue
 if status=='cast':
  result['artifact']={'schema_version':'1.0','tool':'grb-dap-it-first-cast','standing':'structural_carry_only','envelope':cp(r['envelope'] if env_expect is None else env_expect),'selected_relations':cp(rows),'qualification':cp(negative)}
 expected[cid]=result
def modify(x,fn):r=cp(x);fn(r);return r
base=inv(A,B,C,D)
request=req([('plan-A','inline'),('candidate-B','reference'),('examine-C','inline')])
expect_rows=[expected_row(A,'inline'),expected_row(B,'reference'),expected_row(C,'inline')]
add('DI01','Mixed standings remain locally bound; unselected D omitted',base,request,expect_rows)
add('DI02','Hold the same articulation constant, change only supplied local standing',inv(modify(B,lambda x:x['qualification'].update(standing='retained'))),req([('candidate-B','inline')]),[expected_row(modify(B,lambda x:x['qualification'].update(standing='retained')),'inline')])
add('DI03','Same words, candidate reserve standing preserved',inv(B),req([('candidate-B','inline')]),[expected_row(B,'inline')])
add('DI04','Relocate the exact local standing to global notes; local standing missing',inv(modify(B,lambda x:x['qualification'].pop('standing'))),req([('candidate-B','inline')],modify(env,lambda e:e['global_notes'].append('candidate reserve'))),status='qualification_missing',issue='qualification.standing')
add('DI05','Correct local standing remains bound with same global annotation also present',inv(B),req([('candidate-B','inline')],modify(env,lambda e:e['global_notes'].append('candidate reserve'))),[expected_row(B,'inline')])
add('DI06','Explicit unresolved articulation and qualification carry intact; no inferred completion',inv(U),req([('unfinished-U','inline')]),[expected_row(U,'inline')])
add('DI07','Same unfinished articulation but standing absent',inv(modify(U,lambda x:x['qualification'].pop('standing'))),req([('unfinished-U','inline')]),status='qualification_missing',issue='qualification.standing')
add('DI08','Warrant missing, not inferred from same source coordinate',inv(modify(C,lambda x:x['qualification'].pop('warrant'))),req([('examine-C','inline')]),status='qualification_missing',issue='qualification.warrant')
add('DI09','Warrant explicitly unresolved, retained as supplied',inv(modify(C,lambda x:x['qualification'].update(warrant='unresolved'))),req([('examine-C','inline')]),[expected_row(modify(C,lambda x:x['qualification'].update(warrant='unresolved')),'inline')])
add('DI10','Reference graft: carry address and qualifiers, do not include selected body',inv(C),req([('examine-C','reference')]),[expected_row(C,'reference')])
add('DI11','Inline graft: same coordinate includes exact body and local qualifiers',inv(C),req([('examine-C','inline')]),[expected_row(C,'inline')])
add('DI12','Reference-only without supplied body; explicit unresolved reachability',inv(modify(S,lambda x:x.update(articulation=None))),req([('source-S','reference')]),[expected_row(S,'reference')])
add('DI13','Inline requested without supplied body; do not reconstruct',inv(modify(S,lambda x:x.update(articulation=None))),req([('source-S','inline')]),status='material_missing',issue='articulation')
add('DI14','Open prior operation and present audit both retained without action',inv(C),req([('examine-C','inline')]),[expected_row(C,'inline')])
add('DI15','Missing current undertaking; prior operation cannot substitute',inv(C),req([('examine-C','inline')],modify(env,lambda x:x.pop('current_undertaking'))),status='input_invalid',issue='envelope.current_undertaking')
add('DI16','Selected trace receipt carries reproduced and limits without promotion',inv(T),req([('trace-T','inline')]),[expected_row(T,'inline')])
add('DI17','Missing source receipt standing remains unresolved; no reconstruction',inv(S),req([('source-S','inline')]),[expected_row(S,'inline')])
add('DI18','Unselected source text and qualification do not cross',base,req([('plan-A','inline')]),[expected_row(A,'inline')])
add('DI19','Same inventory, different selected scope',base,req([('examine-C','reference'),('candidate-B','inline')]),[expected_row(C,'reference'),expected_row(B,'inline')])
add('DI20','Missing selected relation ID',base,req([('not-present','inline')]),status='selection_invalid',issue='selection.relation_id')
add('DI21','Duplicate selected ID could obscure different carriers',base,req([('plan-A','inline'),('plan-A','reference')]),status='selection_invalid',issue='selection.relation_id')
add('DI22','Duplicate inventory ID even when one row is not selected',inv(A,B,B),req([('plan-A','inline')]),status='input_invalid',issue='relations.relation_id')
add('DI23','Invalid carrier; do not default to inline',base,req([('plan-A','automatic')]),status='selection_invalid',issue='selection.carrier')
add('DI24','No selected relations in explicit cast request',base,req([]),status='selection_invalid',issue='selection')
add('DI25','Known required constraints field missing; do not equate with no supplied constraints',inv(modify(C,lambda x:x['qualification'].pop('constraints'))),req([('examine-C','inline')]),status='qualification_missing',issue='qualification.constraints')
add('DI26','Explicit empty constraints list carries only what was supplied',inv(modify(C,lambda x:x['qualification'].update(constraints=[]))),req([('examine-C','inline')]),[expected_row(modify(C,lambda x:x['qualification'].update(constraints=[])),'inline')])
add('DI27','Exact CRLF and Unicode inline text',inv(relation('unicode','réservé\r\n次の段階','candidate','synthetic',[])),req([('unicode','inline')]),[expected_row(relation('unicode','réservé\r\n次の段階','candidate','synthetic',[]),'inline')])
add('DI28','Existing output refuses replacement; artifact is not formed',base,request,status='output_exists',issue='output',existing=True)
add('DI29','No cast invocation: no carry artifact, no tool receipt',base,request,status='not_invoked',mode='none')
add('DI30','Bare invocation without cast subcommand: no carry artifact',base,request,status='usage_error',mode='bare')
add('DI31','Explicit non-recruitment not inferred from missing required qualifier',inv(modify(C,lambda x:x['qualification'].pop('open_joints'))),req([('examine-C','inline')]),status='qualification_missing',issue='qualification.open_joints')
add('DI32','Record handle retains unknown accessibility and local qualification',inv(modify(C,lambda x:x.update(reachability_as_supplied='unknown'))),req([('examine-C','reference')]),[expected_row(modify(C,lambda x:x.update(reachability_as_supplied='unknown')),'reference')])
add('DI33','Packet-wide authority assertion outside contract rejected',base,modify(request,lambda r:r['envelope'].update(authority_granted=True)),status='input_invalid',issue='envelope')
add('DI34','Nonfinite / malformed duplicate JSON rejected without cast',base,request,status='input_invalid',issue='inventory',raw={'inventory':'{"schema_version":"1.0","schema_version":"2.0","relations":[]}'})
add('DI35','Unselected relation can remain unfinished without being demanded by cast',inv(A,modify(D,lambda x:x.pop('qualification'))),req([('plan-A','inline')]),[expected_row(A,'inline')])
put(HERE/'cases.json',cases);put(HERE/'expected.json',expected)
put(HERE/'example_inventory.json',base);put(HERE/'example_request.json',request)
print(len(cases),'frozen examples; no DAP-It implementation.')
