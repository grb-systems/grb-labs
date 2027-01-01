#!/usr/bin/env python3
"""Run all 31 arrangements inside the 18 immutable SCA fixtures through the CLI."""
import argparse, hashlib, json, platform, subprocess, sys, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
FROZEN=ROOT/'frozen'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_text(encoding='utf-8'))
def manifest():
    for line in (FROZEN/'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines():
        h,name=line.split('  ',1)
        # Private source-coordinate notes are retained outside this release.
        # Its original digest remains in the frozen manifest; all public frozen files must match.
        if name == 'BOUNDARY_WALK.md' and not (FROZEN/name).exists():
            continue
        if sha(FROZEN/name)!=h: raise SystemExit('Frozen material mismatch: '+name)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',required=True,type=Path)
    args=p.parse_args()
    if args.output.exists(): p.error('Output already exists; select a new name.')
    manifest()
    c=read(FROZEN/'cases.json')['cases']; e=read(FROZEN/'expected_receipts.json')['cases']
    assert len(c)==len(e)==18 and [x['case_id'] for x in c]==[x['case_id'] for x in e]
    results=[]; fingerprints={k:sha(v) for k,v in {'executable_sha256':ROOT/'source_coverage_audit.py','cases_sha256':FROZEN/'cases.json','expected_sha256':FROZEN/'expected_receipts.json','frozen_manifest_sha256':FROZEN/'SHA256SUMS.txt'}.items()}
    with tempfile.TemporaryDirectory(prefix='grb-sca-') as t:
        for case,wanted in zip(c,e):
            assert len(case['arrangements'])==len(wanted['arrangements'])
            for x,y in zip(case['arrangements'],wanted['arrangements']):
                folder=Path(t)/x['audit_id']; folder.mkdir(parents=True)
                inp,out=folder/'input.json',folder/'receipt.json'
                inp.write_bytes((json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
                h=sha(inp)
                proc=subprocess.run([sys.executable,str(ROOT/'source_coverage_audit.py'),'review','--input',str(inp),'--output',str(out)],cwd=folder,capture_output=True,timeout=20)
                diff=[]; receipt=None
                if proc.returncode!=0 or not out.is_file(): diff.append('CLI returned no successful receipt')
                else:
                    try: receipt=read(out)
                    except (ValueError,OSError): diff.append('Unreadable JSON receipt')
                if receipt!=y:
                    if isinstance(receipt,dict):
                        diff += ['receipt field differs: '+k for k in sorted(set(receipt)|set(y)) if receipt.get(k)!=y.get(k) or (k in receipt)!=(k in y)]
                    else: diff.append('Full receipt mismatch')
                if sha(inp)!=h: diff.append('Input changed')
                if sorted(p.name for p in folder.iterdir())!=['input.json','receipt.json']: diff.append('Unexpected output effects')
                results.append({'case_id':case['case_id'],'audit_id':x['audit_id'],'input_sha256':h,'input_preserved':sha(inp)==h,'exit_code':proc.returncode,
                                'passed':not diff,'differences':diff,'receipt':receipt,'stderr':proc.stderr.decode('utf-8',errors='replace')})
    manifest()
    assert len(results)==31
    passed=sum(r['passed'] for r in results)
    summary={'passed':passed,'failed':len(results)-passed,'named_cases':18,'arrangements':31}
    report={'tool':'grb-source-coverage-audit-first-cast','host':{'system':platform.system(),'version':platform.version(),'machine':platform.machine(),'python':platform.python_version()},'fingerprints':fingerprints,'summary':summary,'results':results}
    with args.output.open('xb') as f: f.write((json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
    print(summary)
    return 0 if passed==len(results) else 1
if __name__=='__main__': sys.exit(main())
