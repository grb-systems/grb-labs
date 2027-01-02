"""Additional Linux CLI checks; not frozen qualification cases."""
import json, subprocess, sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
example=json.loads((root/'frozen/cases.json').read_text())[0]['input']
cmd=[sys.executable,str(root/'plan_change_review.py')]
results=[]
with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'input.json'; out=Path(d)/'out.json'
    def test(name,raw,extra=(),expect=2):
        p.write_bytes(raw)
        proc=subprocess.run(cmd+['review','--input',str(p),*extra],capture_output=True,text=True)
        results.append(dict(id=name,passed=proc.returncode==expect,exit_code=proc.returncode))
    raw=json.dumps(example).encode()
    test('valid_stdout',raw,expect=0)
    test('duplicate_key',b'{"schema_version":"1.0","schema_version":"1.0"}')
    test('oversize',b' '* (2*1024*1024+1))
    test('nonfinite',b'{"value":NaN}')
    out.write_bytes(b'keep existing')
    test('refuse_overwrite',raw,['--output',str(out)])
    results[-1]['passed'] &= out.read_bytes()==b'keep existing'
    proc=subprocess.run(cmd,capture_output=True,text=True)
    results.append(dict(id='bare_cli',passed=proc.returncode==2,exit_code=proc.returncode))
    example['baseline']['resources'][0]['capacity']=-1
    test('negative_capacity',json.dumps(example).encode())
report=dict(summary=dict(passed=sum(x['passed'] for x in results),failed=sum(not x['passed'] for x in results)),results=results)
with Path(sys.argv[1]).open('x',encoding='utf-8') as f:json.dump(report,f,indent=2);f.write('\n')
print(report['summary'])
sys.exit(bool(report['summary']['failed']))
