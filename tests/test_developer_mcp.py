import importlib.util,pathlib,unittest
s=importlib.util.spec_from_file_location("dev",pathlib.Path(__file__).parents[1]/"scripts/developer-mcp.py")
m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
class Dev(unittest.TestCase):
 def test_no_arbitrary_arguments(self):
  for name,args in [("launch",{"bundle":"other"}),("run_ui_tests",{"suite":"; ls"}),("screenshot",{"path":"/etc/passwd"}),("exec",{})]:
   with self.assertRaises(ValueError):m.command(name,args)
 def test_test_scope(self):
  self.assertEqual(m.command("run_ui_tests",{"suite":"tour"}),["run_ui_tests","tour"])
  self.assertEqual(m.command("status",{}),["status"])
if __name__=="__main__":unittest.main()
