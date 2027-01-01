import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from preservation_check import compare
from handoff_check import assess
ROOT=Path(__file__).parent

class FirstCastTests(unittest.TestCase):
    def run_cli(self,script,*args):
        return subprocess.run([sys.executable,str(ROOT/script),*map(str,args)],capture_output=True,text=True,cwd=ROOT)
    def test_invoice(self):
        r=self.run_cli("handoff_check.py","examples/invoice.json")
        self.assertEqual(r.returncode,0,r.stderr)
        d=json.loads(r.stdout)
        self.assertTrue(d["attempt_recorded"])
        self.assertEqual(d["disposition"],"requested_effect_unverified")
        self.assertEqual(d["authorization_as_supplied_only"]["resend"],"not_authorized")
    def test_wrong_record(self):
        d=json.loads(self.run_cli("handoff_check.py","examples/wrong_record.json").stdout)
        self.assertEqual(d["disposition"],"requested_effect_not_observed_in_supplied_evidence")
        self.assertEqual(d["different_target_effects"][0]["target"],"record B")
    def test_conflict(self):
        case=json.loads((ROOT/"examples/wrong_record.json").read_text())
        case["evidence"].append({"operation_id":"review-01","kind":"effect_confirmed","target":"record A","source_handle":"audit:3","authoritative":True,"effect":"mark reviewed"})
        self.assertEqual(assess(case)["disposition"],"conflicting_evidence")
    def test_delta(self):
        d=json.loads(self.run_cli("preservation_check.py","examples/before.json","examples/after.jsonl","--neighborhood","0").stdout)
        for k,v in {"newly_captured":["m5"],"not_captured_in_after":["m3"],"body_changed":["m2"],"metadata_only_changed":["m4"],"matching_body_and_metadata":["m1"]}.items():
            self.assertEqual(d["delta"][k],v)
        self.assertFalse(d["qualification"]["absence_is_deletion"])
        self.assertEqual([e["record"]["id"] for e in d["context_package"]["before"]["records"]],["m2","m3","m4"])
    def test_invalid_and_duplicate(self):
        with tempfile.TemporaryDirectory() as t:
            b=Path(t)/"b.json";a=Path(t)/"a.json"
            b.write_text('[{"id":"x","body":"a"},{"id":"y","body":"q"}]')
            a.write_text('[{"id":"x","body":"a"},{"id":"x","body":"b"},{"id":"y"},{"body":"no id"}]')
            d=compare(b,a)
            self.assertEqual(d["delta"]["indeterminate_ids"],["x","y"])
            self.assertEqual(d["delta"]["not_captured_in_after"],[])
            self.assertEqual(len(d["after"]["problems"]),4)
    def test_existing_output_not_overwritten(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"report.json"; p.write_text("untouched")
            r=self.run_cli("preservation_check.py","examples/before.json","examples/after.jsonl","--output",p)
            self.assertNotEqual(r.returncode,0);self.assertEqual(p.read_text(),"untouched")
            r=self.run_cli("handoff_check.py","examples/invoice.json","--output",p)
            self.assertNotEqual(r.returncode,0);self.assertEqual(p.read_text(),"untouched")
if __name__=="__main__": unittest.main()
