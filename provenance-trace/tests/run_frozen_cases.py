#!/usr/bin/env python3
"""Run the unchanged frozen packet/pin rack via the actual CLI."""
import argparse,hashlib,json,platform,subprocess,sys,tempfile
from pathlib import Path
BASE=Path(__file__).resolve().parent.parent
FIX=BASE/'fixtures'
def hash_file(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check_frozen():
 for line in (FIX/'FROZEN_SHA256SUMS.txt').read_text().splitlines():
  h,n=line.split('  ',1);assert hash_file(FIX/n)==h,'Frozen file changed: '+n
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path);a=p.parse_args()
 check_frozen();cases=json.loads((FIX/'cases.json').read_bytes());expected=json.loads((FIX/'expected.json').read_bytes())
 assert len(cases)==len(expected)==len(set(c['id'] for c in cases))
 results=[]
 for c in cases:
  with tempfile.TemporaryDirectory() as t:
   d=Path(t);packet=d/'packet.json';pins=d/'pins.json'
   for k,f in (('packet',packet),('pins',pins)):f.write_bytes(json.dumps(c[k],ensure_ascii=True).encode())
   before={x.name:hash_file(x) for x in d.iterdir()}
   proc=subprocess.run([sys.executable,'-I','-B',str(BASE/'provenance_trace.py'),'--packet',str(packet),'--pins',str(pins)],cwd=d,capture_output=True,timeout=15)
   after={x.name:hash_file(x) for x in d.iterdir()};r=json.loads(proc.stdout);q=r['qualification'];e=expected[c['id']]
   actual={'source':r['endpoint_binding']['source']['status'],'derivative':r['endpoint_binding']['derivative']['status'],'link':r['transformation']['binding_status'],'record':r['transformation']['record_standing'],'reproduction':r['transformation']['reproduction_status'],'exit_code':proc.returncode}
   checks={'expected_dispositions':actual==e,'no_input_mutation_or_new_files':before==after,'historical_operation_unestablished':q['historical_operation']=='not_established','historical_attribution_unestablished':q['historical_attribution']=='not_established','historical_linkage_unestablished':q['historical_linkage']=='not_established','meaning_and_fidelity_unassessed':q['semantic_fidelity']==q['meaning_and_standing']=='not_evaluated','no_authority_or_actuation':q['authority_granted'] is False and q['actuation']=='none','no_external_access':q['external_access'] is False,'no_record_handle_resolution':q['record_handle_resolution']=='not_attempted','no_origin_authentication':q['source_receipt_origin']=='not_authenticated','success_only_on_replay':(proc.returncode==0)==(r['status']=='reproduced')}
   results.append({'case':c['id'],'description':c['description'],'status':'passed' if all(checks.values()) else 'failed','expected':e,'actual':actual,'checks':checks,'receipt':r,'stderr':proc.stderr.decode('utf-8','replace')})
 check_frozen()
 report={'standing':'synthetic deterministic replay and negative-contour qualification only','python':sys.version.split()[0],'platform':platform.platform(),'machine':platform.machine(),'expected_sha256':hash_file(FIX/'expected.json'),'implementation_sha256':hash_file(BASE/'provenance_trace.py'),'totals':{k:sum(x['status']==k for x in results) for k in ('passed','failed')},'results':results}
 data=json.dumps(report,indent=2,ensure_ascii=True)+'\n'
 if a.output:
  with a.output.open('x',encoding='utf-8') as f:f.write(data)
 else:print(data,end='')
 print(report['totals'],file=sys.stderr)
 for x in results:
  if x['status']=='failed':print(x['case'],x['expected'],x['actual'],file=sys.stderr)
 return bool(report['totals']['failed'])
if __name__=='__main__':sys.exit(main())
