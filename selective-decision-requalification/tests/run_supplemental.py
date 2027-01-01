#!/usr/bin/env python3
"""Additive CLI and boundary checks; not original frozen rack."""
import argparse, copy, hashlib, json, platform, subprocess, sys, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',required=True,type=Path)
    args=p.parse_args()
    if args.output.exists():p.error('choose a new report path')
    base={r['case_id']:r['input'] for r in load(ROOT/'fixtures/cases.json')}
    rows=[]
    with tempfile.TemporaryDirectory(prefix='grb-sdr-supp-') as tmp:
        for i in range(1,13):
            here=Path(tmp)/str(i);here.mkdir()
            inp=here/'input.json';out=here/'receipt.json'
            x=copy.deepcopy(base['SDR08' if i==1 else 'SDR04'])
            if i==1:x['decisions'][0]['dependency_records'].reverse()
            if i==2:x['occurrences'].reverse()
            if i==3:x['occurrences'][1]['content_sha256']='not-a-fingerprint'
            if i==4:x['decisions'].append(copy.deepcopy(x['decisions'][0]))
            if i==9:del x['decisions']
            if i==10:x['decisions'][0]['dependency_records'].append({'record_id':'DP2','decision_id':'D1'})
            if i==11:x['correction']['scope']['coverage']='incomplete_as_declared'
            if i==12:
                other=copy.deepcopy(x['decisions'][0]['dependency_records'][0]);other['standing']='non_use'
                x['decisions'][0]['dependency_records'].append(other)
            inp.write_bytes(b'{"schema_version":"0.1","schema_version":"0.1"}' if i==7 else (json.dumps(x,indent=2)+'\n').encode('utf-8'))
            original=sha(inp)
            if i==6:out.write_bytes(b'original receipt sentinel')
            cmd=[sys.executable,str(ROOT/'selective_decision_requalification.py')]
            if i!=8:
                cmd+=['review','--input',str(inp)]
                if i!=5:cmd+=['--output',str(out)]
            proc=subprocess.run(cmd,cwd=here,capture_output=True,timeout=15)
            result=None;ok=sha(inp)==original
            expected_files={'input.json'}
            if proc.returncode==0:
                result=json.loads(proc.stdout) if i==5 else load(out)
                ok &= result['input_as_supplied']==x and result['limits']['authority_granted'] is False and result['limits']['actuation']=='none'
            if i in (1,2,3,10,11,12):
                expected_files.add('receipt.json');ok &= proc.returncode==0 and result is not None
            if i==1:ok &= result is not None and result['decisions'][0]['dependency']=='conflict_as_supplied' and result['decisions'][0]['matched_dependency_ids']==['DP1','DP2']
            if i in (2,3):ok &= result is not None and result['identity']=='unresolved' and result['unresolved_decisions']==['D1']
            if i==5:ok &= proc.returncode==0 and result is not None and result['affected_decisions']==['D1']
            if i==6:
                expected_files.add('receipt.json');ok &= proc.returncode==2 and out.read_bytes()==b'original receipt sentinel'
            if i in (4,7,8,9):ok &= proc.returncode==2 and not out.exists()
            if i==10:ok &= result is not None and result['decisions'][0]['dependency']=='unresolved' and result['decisions'][0]['matched_dependency_ids']==['DP1'] and result['unresolved_decisions']==['D1']
            if i==11:ok &= result is not None and result['decisions'][0]['scope']=='in_scope_as_supplied' and result['affected_decisions']==['D1']
            if i==12:ok &= result is not None and result['decisions'][0]['dependency']=='unresolved' and result['unresolved_decisions']==['D1']
            ok &= {f.relative_to(here).as_posix() for f in here.rglob('*') if f.is_file()}==expected_files
            rows.append({'case_id':f'S{i:02}','passed':bool(ok),'returncode':proc.returncode,'receipt':result,'stderr':proc.stderr.decode('utf-8',errors='replace')})
    counts={'passed':sum(r['passed'] for r in rows),'failed':sum(not r['passed'] for r in rows)}
    with args.output.open('x',encoding='utf-8',newline='\n') as f:
        json.dump({'standing':'supplemental synthetic checks only','platform':platform.platform(),'python':sys.version,'executable_sha256':sha(ROOT/'selective_decision_requalification.py'),'counts':counts,'results':rows},f,indent=2);f.write('\n')
    print(counts)
    for r in rows:
        if not r['passed']:print(r['case_id'])
    return 1 if counts['failed'] else 0
if __name__=='__main__':raise SystemExit(main())
