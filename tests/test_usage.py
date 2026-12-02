import importlib.util, pathlib, unittest
spec=importlib.util.spec_from_file_location("usage",pathlib.Path(__file__).parents[1]/"scripts/usage-monitor.py")
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
class Tests(unittest.TestCase):
 def test_pools(self):
  pools=m.parse_agy("Gemini Models\tFive Hour Limit Remaining\t15%\t2026-12-02T20:12:21Z\nClaude and GPT models\tWeekly Limit Remaining\t96%\t2026-12-08T07:17:11Z")
  self.assertEqual(pools[0]["remaining"],15)
  self.assertEqual(pools[1]["minutes"],10080)
  self.assertEqual(m.model_pool("gemini-4-neon-high",pools),"Gemini Models")
  self.assertIsNone(m.model_pool("gemini-pro-orchestrator",pools))
  self.assertEqual(m.model_pool("claude-opus-5-5-high",pools),"Claude and GPT models")
 def test_invalid(self):
  self.assertEqual(m.parse_agy("bad\tWeekly Limit Remaining\t101%\t"),[])
  self.assertIsNone(m.reset_iso("1970-01-01T00:00:00Z"))
 def test_dedupe(self):
  a={"id":"one","provider":"codex","home":"/tmp/account"}
  b={**a,"id":"two"}
  self.assertEqual(len(m.group_accounts([a,b])),1)
if __name__=="__main__": unittest.main()
