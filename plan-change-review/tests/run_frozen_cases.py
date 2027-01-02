"""Run exact frozen expectations through public CLI. Standard library only."""
import argparse, hashlib, json, platform, subprocess, sys, tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    names=['plan_change_review.py','frozen/CONTRACT.md','frozen/cases.json','frozen/expected_receipts.json','frozen/FROZEN_SHA256SUMS.txt','tests/run_frozen_cases.py']
    fingerprints={n:sha(ROOT/n) for n in names}
    for line in (ROOT/'frozen/FROZEN_SHA256SUMS.txt').read_text().splitlines():
        hexdigest,name=line.split(None,1)
        assert sha(ROOT/'frozen'/name.strip())==hexdigest,'frozen fingerprint mismatch'
    cases=json.loads((ROOT/'frozen/cases.json').read_bytes())
    expected=json.loads((ROOT/'frozen/expected_receipts.json').read_bytes())
    assert [x['id'] for x in cases]==[x['id'] for x in expected]
    results=[]
    with tempfile.TemporaryDirectory() as d:
        for case,exp in zip(cases,expected):
            inputs=Path(d)/'input.json'
            outputs=Path(d)/'output.json'
            inputs.write_text(json.dumps(case['input'],ensure_ascii=True),encoding='utf-8')
            if not case['invoke']:
                actual=dict(id=case['id'],invoke=False,receipt=None,artifact_created=outputs.exists())
                status=actual==exp
            else:
                p=subprocess.run([sys.executable,str(ROOT/'plan_change_review.py'),'review','--input',str(inputs),'--output',str(outputs)],capture_output=True,text=True,timeout=15)
                result=json.loads(outputs.read_bytes()) if outputs.exists() else {}
                actual=dict(id=case['id'],invoke=True,exit_code=p.returncode,receipt=result.get('receipt'),supplied_record_preserved=result.get('supplied_record')==case['input'])
                status=actual==exp and result.get('supplied_record')==case['input'] and not p.stdout and not p.stderr
                if outputs.exists(): outputs.unlink()
            results.append(dict(id=case['id'],passed=status,expected=exp,actual=actual))
    totals=dict(passed=sum(x['passed'] for x in results),failed=sum(not x['passed'] for x in results))
    report=dict(platform=platform.platform(),python=platform.python_version(),fingerprints=fingerprints,summary=totals,results=results)
    if args.output:
        with args.output.open('x',encoding='utf-8',newline='\n') as f: json.dump(report,f,indent=2);f.write('\n')
    print(totals)
    if totals['failed']:
        print('Failed:',[x['id'] for x in results if not x['passed']])
    return int(bool(totals['failed']))
if __name__=='__main__': sys.exit(main())
