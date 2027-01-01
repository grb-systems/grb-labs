"""Run additive synthetic cases through the unmodified first-cast CLI. Human-invoked, offline."""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CLI = HERE.parent / 'first_cast' / 'handoff_check.py'
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='New file only; default stdout.')
    args = parser.parse_args()
    expected_path = HERE / 'expected_structured.json'
    expected = json.loads(expected_path.read_text(encoding='utf-8'))
    results = []
    for name, expectation in expected.items():
        path = HERE / 'fixtures' / (name + '.json')
        run = subprocess.run([sys.executable, '-I', '-B', str(CLI), str(path)],
                             capture_output=True, text=True, encoding='utf-8', timeout=10)
        checks = {}
        if run.returncode == 0:
            try:
                data = json.loads(run.stdout)
                checks = {
                    'disposition': data['disposition'] == expectation['disposition'],
                    'attempt': data['attempt_recorded'] == expectation['attempt_recorded'],
                    'authorization_echo': data['authorization_as_supplied_only'] == expectation['authorization_echo'],
                    'no_actuation_return': data['next_action'].startswith('No action authorized by this checker.'),
                    **{k: len(data[k]) == n for k, n in expectation['lengths'].items()}
                }
            except (ValueError, KeyError, TypeError):
                data = None
        else:
            data = None
        results.append({'fixture': name, 'input_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                        'exit_code': run.returncode, 'passed': bool(checks) and all(checks.values()),
                        'checks': checks, 'observed': data, 'stderr': run.stderr,
                        'interpretation': expectation['interpretation']})
    report = {'standing': 'synthetic structured-assertion characterization only',
              'expected_sha256': hashlib.sha256(expected_path.read_bytes()).hexdigest(),
              'checker_sha256': hashlib.sha256(CLI.read_bytes()).hexdigest(),
              'python': sys.version.split()[0],
              'passed': sum(r['passed'] for r in results), 'total': len(results),
              'results': results,
              'not_tested': ['source resolution or authenticity', 'natural-language semantic equivalence',
                'right-work selection', 'scope preservation by a fresh reviewer', 'human attention or tokens saved',
                'Windows/Tower qualification']}
    out = json.dumps(report, ensure_ascii=False, indent=2) + '\n'
    if args.output:
        with args.output.open('x', encoding='utf-8') as handle:
            handle.write(out)
    else:
        print(out, end='')
    return 0 if report['passed'] == report['total'] else 1

if __name__ == '__main__':
    sys.exit(main())
