"""Run frozen fixtures via actual CLI; preserve fixture hashes and complete observed receipts."""
import argparse, hashlib, json, pathlib, platform, subprocess, sys, tempfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=pathlib.Path,required=True)
    a=p.parse_args()
    f=ROOT/'fixtures'
    names=['cases.json','expected_receipts.json','SHA256SUMS.txt']
    before={n:sha(f/n) for n in names}
    for row in (f/'SHA256SUMS.txt').read_text().splitlines():
        h,n=row.split()
        if before[n]!=h: raise SystemExit("Frozen fixture digest mismatch")
    cases=json.loads((f/'cases.json').read_text())
    exp={r['id']:r['receipt'] for r in json.loads((f/'expected_receipts.json').read_text())}
    results=[]
    with tempfile.TemporaryDirectory() as t:
        t=pathlib.Path(t)
        for case in cases:
            i=case['id']
            ip=t/(i+'.json');op=t/(i+'.receipt.json')
            if case['input'] is None:
                ok=not op.exists()
                results.append({'id':i,'passed':ok,'observation':'no invocation; no artifact','expected':exp[i]})
                continue
            ip.write_text(json.dumps(case['input'],indent=2)+'\n',encoding='utf-8',newline='\n')
            h=sha(ip)
            r=subprocess.run([sys.executable,str(ROOT/'qualified_re_attempt_review.py'),'review','--input',str(ip),'--output',str(op)],capture_output=True,text=True,timeout=10)
            try: got=json.loads(op.read_text(encoding='utf8'))
            except (OSError,ValueError): got=None
            ok=(r.returncode==0 and got is not None and got['receipt']==exp[i] and got['supplied_record']==case['input'] and got['input_sha256']==h and sha(ip)==h)
            results.append({'id':i,'passed':ok,'expected':exp[i],'actual':got,'exit':r.returncode,'stderr':r.stderr,'input_unchanged':sha(ip)==h})
    after={n:sha(f/n) for n in names}
    if before!=after: raise SystemExit('Frozen rack modified')
    summary={'passed':sum(x['passed'] for x in results),'failed':sum(not x['passed'] for x in results)}
    report={'summary':summary,'platform':platform.platform(),'python':platform.python_version(),'fingerprints':{**before,'qualified_re_attempt_review.py':sha(ROOT/'qualified_re_attempt_review.py'),'run_frozen_cases.py':sha(pathlib.Path(__file__)),'FROZEN_CONTRACT.md':sha(ROOT/'FROZEN_CONTRACT.md')},'results':results}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('x',encoding='utf8',newline='\n') as file: json.dump(report,file,indent=2);file.write('\n')
    print(summary);return 0 if not summary['failed'] else 1
if __name__=='__main__':sys.exit(main())
