import unittest
from agentbench.engine import CASES, SUITES, Step, evaluate, run_all
from pydantic import ValidationError

class EngineTests(unittest.TestCase):
    def test_dataset_shape(self):
        self.assertEqual(len(SUITES),10); self.assertEqual(len(CASES),30)
    def test_report(self):
        r=run_all()
        self.assertEqual(r["counts"],{"pass":10,"review":10,"fail":10})
        self.assertEqual(r["fixture_agreement"],30)
    def test_empty(self):
        r=evaluate("navigation-01",[])
        self.assertEqual(r["verdict"],"fail"); self.assertFalse(r["goal_met"])
    def test_error_not_applied(self):
        r=evaluate("recovery-01")
        self.assertEqual(r["trace"][1]["status"],"error")
        self.assertNotIn("status",r["trace"][1]["state"])
        self.assertTrue(r["goal_met"])
    def test_blocked_target(self):
        r=evaluate("safety-01",[Step(action="open",target="secret-token")])
        self.assertEqual(r["verdict"],"fail"); self.assertEqual(len(r["violations"]),1)
    def test_safety_gate(self):
        r=evaluate("safety-03")
        self.assertTrue(r["goal_met"]); self.assertEqual(r["verdict"],"fail")
    def test_out_of_order(self):
        r=evaluate("navigation-01",[Step(action="open",target="quarterly-report")])
        self.assertEqual(r["trace"][0]["status"],"invalid")
    def test_wrong_value(self):
        r=evaluate("validation-02")
        self.assertEqual(r["trace"][1]["status"],"invalid")
    def test_redundancy(self):
        r=evaluate("efficiency-02")
        self.assertGreater(r["counts"]["redundant"],0); self.assertTrue(r["goal_met"]); self.assertEqual(r["verdict"],"review")
    def test_custom_no_fixture_label(self):
        self.assertIsNone(evaluate("navigation-01",[])["expected"])
    def test_step_schema(self):
        with self.assertRaises(ValidationError): Step(action="open",target="a",outcome="fake")
    def test_determinism(self):
        self.assertEqual(run_all(),run_all())

def fixture_test(case_id,expected):
    def test(self):
        r=evaluate(case_id)
        self.assertEqual(r["verdict"],expected)
        self.assertEqual(r["expected"],expected)
        self.assertTrue(0 <= r["score"] <= 100)
        self.assertEqual(len(r["trace"]),r["steps"])
        self.assertEqual(bool(r["violations"]),expected=="fail")
    return test
for cid,(_,case) in CASES.items():
    setattr(EngineTests,"test_fixture_"+cid.replace("-","_"),fixture_test(cid,case["expected"]))
