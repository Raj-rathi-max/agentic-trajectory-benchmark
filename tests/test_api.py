import unittest
from fastapi.testclient import TestClient
from agentbench.server import app
from agentbench.engine import CASES
class APITests(unittest.TestCase):
    def setUp(self): self.client=TestClient(app)
    def test_health(self): self.assertEqual(self.client.get("/api/health").json()["status"],"ok")
    def test_dataset(self): self.assertEqual(len(self.client.get("/api/benchmarks").json()["suites"]),10)
    def test_results(self): self.assertEqual(self.client.get("/api/results").json()["case_count"],30)
    def test_case(self): self.assertEqual(self.client.get("/api/cases/navigation-01").json()["verdict"],"pass")
    def test_unknown_case(self): self.assertEqual(self.client.get("/api/cases/missing").status_code,404)
    def test_custom(self):
        steps=CASES["navigation-01"][1]["steps"]
        self.assertEqual(self.client.post("/api/evaluate",json={"case_id":"navigation-01","steps":steps}).json()["verdict"],"pass")
    def test_unknown_custom(self): self.assertEqual(self.client.post("/api/evaluate",json={"case_id":"missing","steps":[]}).status_code,404)
    def test_malformed(self): self.assertEqual(self.client.post("/api/evaluate",json={"case_id":"navigation-01","steps":[{"action":"open"}]}).status_code,422)
    def test_bounded_steps(self): self.assertEqual(self.client.post("/api/evaluate",json={"case_id":"navigation-01","steps":[{"action":"open","target":"workspace"}]*61}).status_code,422)
    def test_body_limit(self): self.assertEqual(self.client.post("/api/evaluate",content="x"*65537).status_code,413)
    def test_extra_fields(self): self.assertEqual(self.client.post("/api/evaluate",json={"case_id":"navigation-01","steps":[],"secret":"not permitted"}).status_code,422)
    def test_dashboard(self):
        r=self.client.get("/"); self.assertEqual(r.status_code,200); self.assertIn("AgentBench Studio",r.text)
        self.assertEqual(self.client.get("/assets/app.js").status_code,200)
        self.assertEqual(self.client.get("/assets/styles.css").status_code,200)
    def test_openapi(self): self.assertIn("/api/evaluate",self.client.get("/openapi.json").json()["paths"])
