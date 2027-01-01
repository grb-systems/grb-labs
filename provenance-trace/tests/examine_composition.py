#!/usr/bin/env python3
"""Run unchanged published Source Return and Preservation Check, plus the separate proposed cast."""
import argparse,copy,hashlib,json,subprocess,sys,tempfile
from pathlib import Path
BASE=Path(__file__).resolve().parent.parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,x):p.write_bytes((json.dumps(x,ensure_ascii=True,indent=2)+'\n').encode())
def run(script,args,cwd):
 p=subprocess.run([sys.executable,'-I','-B',str(script),*map(str,args)],cwd=cwd,capture_output=True,timeout=20)
 return {'exit_code':p.returncode,'receipt':json.loads(p.stdout),'stderr':p.stderr.decode('utf-8','replace')}
def main():
 p=argparse.ArgumentParser();p.add_argument('--source-return',type=Path,required=True);p.add_argument('--handoff-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 sr=a.source_return.resolve();hd=a.handoff_root.resolve();pc=hd/'first_cast/preservation_check.py'
 assert sha(sr)=='447b9acc51df9d583d259facdbfa782410200023a262ea49c8dc0cae40296031'
 assert hashlib.sha1(b'blob '+str(pc.stat().st_size).encode()+b'\0'+pc.read_bytes()).hexdigest()=='bcdb7ba05ee9aacb2cbaa7b0b9170011a24c282e'
 f=json.loads((BASE/'fixtures/cases.json').read_bytes());cases={c['id']:c for c in f}
 with tempfile.TemporaryDirectory() as td:
  d=Path(td);root=d/'collection';root.mkdir();source=cases['PT01']['packet']['source_receipt']['span']['text'];derivative=cases['PT01']['packet']['derivative']['text']
  body=source.encode();(root/'original.txt').write_bytes(body);(root/'other.txt').write_bytes(body)
  source_id='source-C';other_id='source-B';h=hashlib.sha256(body).hexdigest()
  manifest={'schema_version':'1.0','sources':[{'source_id':sid,'relative_path':path,'version':'v1','representation':'utf8-text','expected_sha256':h} for sid,path in [(source_id,'original.txt'),(other_id,'other.txt')]]}
  put(d/'manifest.json',manifest)
  sr_returns={}
  for sid in (source_id,other_id):
   put(d/'request.json',{'schema_version':'1.0','source_id':sid,'start_line':1,'end_line':1,'expected_span_sha256':h,'expected_version':'v1'})
   sr_returns[sid]=run(sr,['--root',root,'--manifest',d/'manifest.json','--request',d/'request.json'],d)
   assert sr_returns[sid]['exit_code']==0
  assert sr_returns[source_id]['receipt']['span']['observed_sha256']==sr_returns[other_id]['receipt']['span']['observed_sha256']
  # Same old/new stable-ID specimen against original Preservation Check.
  put(d/'before.json',[{'id':'m','body':source}]);put(d/'after.json',[{'id':'m','body':derivative}])
  changed=run(pc,[d/'before.json',d/'after.json','--neighborhood','0'],d)
  assert changed['receipt']['delta']['body_changed']==['m']
  put(d/'after.json',[{'id':'m','body':source}])
  same=run(pc,[d/'before.json',d/'after.json','--neighborhood','0'],d)
  assert same['receipt']['delta']['matching_body_and_metadata']==['m']
  # Direct re-execution of the actual D177 first-cast public specimen.
  original=run(pc,[hd/'first_cast/examples/before.json',hd/'first_cast/examples/after.jsonl','--neighborhood','1'],d)
  assert original['receipt']['delta']['body_changed']==['m2']
  trials=[]
  for cid,sid,expected in [('PT01',source_id,'reproduced'),('PT02',source_id,'unresolved'),('PT03',source_id,'reproduced'),('PT04',other_id,'not_attempted')]:
   c=copy.deepcopy(cases[cid]);c['packet']['source_receipt']=sr_returns[sid]['receipt']
   put(d/'packet.json',c['packet']);put(d/'pins.json',c['pins'])
   tr=run(BASE/'provenance_trace.py',['--packet',d/'packet.json','--pins',d/'pins.json'],d)
   assert tr['receipt']['transformation']['reproduction_status']==expected
   if cid=='PT04':assert tr['receipt']['endpoint_binding']['source']['status']=='coordinate_mismatch'
   trials.append({'specimen':cid,'source_return':sid,'preservation_check_delta':'changed' if cid in ('PT01','PT02') else 'matching','trace':tr})
  # Elide temporary absolute paths while preserving raw other receipt fields.
  for r,names in [(changed,('before.json','after.json')),(same,('before.json','after.json')),(original,('examples/before.json','examples/after.jsonl'))]:
   r['receipt']['before']['file']=names[0];r['receipt']['after']['file']=names[1]
  report={'standing':'separate synthetic composition characterization; no historical or semantic verdict, no automatic integration','published_source_return_sha256':sha(sr),'published_preservation_check_blob_sha1':'bcdb7ba05ee9aacb2cbaa7b0b9170011a24c282e','published_D177_reexecution':original,'same_endpoint_delta':changed,'equal_body_delta':same,'source_return_receipts':sr_returns,'paired_tests':trials,'outcome':'4/4 expected trace outcomes; both published instruments unchanged; no superiority, time, human reserve or real-corpus finding'}
  with a.output.open('x',encoding='utf-8') as out:json.dump(report,out,ensure_ascii=True,indent=2);out.write('\n')
 print('4/4 separate paired outcomes; D177 rerun matched body delta.')
if __name__=='__main__':main()
