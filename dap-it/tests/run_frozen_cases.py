#!/usr/bin/env python3
"""Run the pre-implementation frozen DAP-It rack against the explicit CLI."""
import argparse,hashlib,json,platform,subprocess,sys,tempfile
from pathlib import Path
BASE=Path(__file__).resolve().parent.parent
FIX=BASE/'fixtures'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def state(directory):return {x.name:sha(x) for x in directory.iterdir() if x.is_file()}
def check_frozen():
 for line in (FIX/'FROZEN_SHA256SUMS.txt').read_text().splitlines():
  h,n=line.split('  ',1)
  if sha(FIX/n)!=h:raise RuntimeError('Frozen fixture changed: '+n)
def contours(q):
 return q=={"selection_sufficiency":"not_evaluated","qualification_sufficiency":"not_evaluated","source_reachability":"not_checked","source_authenticity":"not_verified","semantic_fidelity":"not_evaluated","historical_attribution":"not_established","human_recognition":"not_evaluated","authority_granted":False,"continuation_recruited":False,"external_access":False,"actuation":"none"}
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path);a=p.parse_args()
 check_frozen();cases=json.loads((FIX/'cases.json').read_bytes());expected=json.loads((FIX/'expected.json').read_bytes())
 assert len(cases)==len(expected)==len(set(c['case'] for c in cases))
 results=[]
 for c in cases:
  with tempfile.TemporaryDirectory(prefix='grb-dap-it-') as t:
   d=Path(t);inp=d/'inventory.json';req=d/'request.json';out=d/'carry.json'
   for field,path in (('inventory',inp),('request',req)):
    path.write_bytes(c.get('raw_config',{}).get(field,json.dumps(c[field],ensure_ascii=True)).encode('utf-8'))
   if c['output_preexists']:out.write_bytes(b'preserved prior file; not a new carry')
   before=state(d);proc=None;receipt=None;artifact=None;artifact_valid=True;stderr=''
   mode=c['invocation']
   if mode!='none':
    cmd=[sys.executable,'-I','-B',str(BASE/'dap_it.py')]
    if mode=='cast':cmd+=['cast','--inventory',str(inp),'--request',str(req),'--output',str(out)]
    proc=subprocess.run(cmd,cwd=d,capture_output=True,timeout=15)
    stderr=proc.stderr.decode('utf-8','replace')
    if mode=='cast':
     try:receipt=json.loads(proc.stdout)
     except (ValueError,UnicodeError):receipt=None
   after=state(d);created='carry.json' not in before and 'carry.json' in after
   if created:
    try:artifact=json.loads(out.read_bytes())
    except (ValueError,UnicodeError):artifact_valid=False
   result_status='not_invoked' if mode=='none' else 'usage_error' if mode=='bare' and proc.returncode==2 and not proc.stdout else receipt.get('status') if isinstance(receipt,dict) else 'unexpected'
   actual={'receipt_status':result_status,'exit_code':None if proc is None else proc.returncode,'artifact_created':created,'existing_output_unchanged':c['output_preexists'] and after.get('carry.json')==before.get('carry.json'),'input_unchanged':all(after.get(f)==before[f] for f in ('inventory.json','request.json')),'no_other_files_created':set(after)-set(before)<=({'carry.json'} if created else set()) and len(list(d.iterdir()))==len(after)}
   if isinstance(receipt,dict) and receipt.get('issue') is not None:actual['required_issue']=receipt['issue']
   if created:actual['artifact']=artifact
   e=expected[c['case']]
   checks={'expected_outcome_and_exact_artifact':actual==e,'valid_artifact':artifact_valid,'no_artifact_on_noncast':created==(result_status=='cast'),'receipt_negative_contours':mode!='cast' or (isinstance(receipt,dict) and contours(receipt.get('qualification'))),'artifact_negative_contours':not created or (isinstance(artifact,dict) and contours(artifact.get('qualification'))),'receipt_artifact_consistency':mode!='cast' or (isinstance(receipt,dict) and receipt.get('artifact_created')==created and (not created or (receipt.get('artifact_sha256')==sha(out) and receipt.get('artifact_bytes')==out.stat().st_size))),'no_invocation_no_receipt':mode!='none' or (receipt is None and proc is None and before==after)}
   # Preserve the exact expected and actual outcome and distinguish the no-invocation control from a CLI run.
   results.append({'case':c['case'],'description':c['description'],'invocation':mode,'status':'passed' if all(checks.values()) else 'failed','expected':e,'actual':actual,'checks':checks,'receipt':receipt,'stderr':stderr})
 check_frozen()
 report={'standing':'synthetic structural-carry and non-recruitment boundary tests; no semantic or sufficiency qualification','python':sys.version.split()[0],'platform':platform.platform(),'machine':platform.machine(),'expected_sha256':sha(FIX/'expected.json'),'implementation_sha256':sha(BASE/'dap_it.py'),'fixture_sha256':sha(FIX/'cases.json'),'totals':{k:sum(x['status']==k for x in results) for k in ('passed','failed')},'invoked_cli_cases':sum(x['invocation']!='none' for x in results),'no_invocation_controls':sum(x['invocation']=='none' for x in results),'results':results}
 data=json.dumps(report,indent=2,ensure_ascii=True)+'\n'
 if a.output:
  with a.output.open('x',encoding='utf-8',newline='\n') as f:f.write(data)
 else:print(data,end='')
 print(report['totals'],file=sys.stderr)
 for x in results:
  if x['status']=='failed':print(x['case'],x['checks'],json.dumps(x['actual'],ensure_ascii=True)[:500],file=sys.stderr)
 return bool(report['totals']['failed'])
if __name__=='__main__':sys.exit(main())
