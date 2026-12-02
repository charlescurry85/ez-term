import importlib.util, pathlib, tempfile, unittest, json, uuid
spec=importlib.util.spec_from_file_location("bridge",pathlib.Path(__file__).parents[1]/"scripts/config-mcp.py")
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class Bridge(unittest.TestCase):
 def test_unpaired_rejected(self):
  with tempfile.TemporaryDirectory() as root:
   with self.assertRaises(ValueError):m.stage(pathlib.Path(root),str(uuid.uuid4()),{"preferences":{"fontSize":16}})
 def test_stage_and_receipt(self):
  with tempfile.TemporaryDirectory() as root:
   root=pathlib.Path(root);device=str(uuid.uuid4());d=root/device;d.mkdir();(d/"paired").write_text("1")
   result=m.stage(root,device,{"preferences":{"fontSize":16},"profiles":[{"id":"work","name":"Work","kind":"codex","command":"codex-work"}]})
   x=json.loads((d/"proposal.json").read_text())
   self.assertEqual(x["revision"],result["revision"]);self.assertEqual(x["preferences"]["fontSize"],16)
   self.assertEqual(m.status(root,device)["state"],"awaiting_phone")
   (d/"receipt.json").write_text(json.dumps({"revision":x["revision"],"status":"applied"}))
   self.assertEqual(m.status(root,device)["state"],"applied")
   (d/"receipt.json").write_text(json.dumps({"revision":x["revision"],"status":"rolled_back"}))
   self.assertEqual(m.status(root,device)["state"],"rolled_back")
 def test_rejects_unsafe_fields_and_paths(self):
  for data in [{"preferences":{"lockOnResume":False}},{"profiles":[{"id":"x","name":"Bad","kind":"codex","command":"codex; echo nope"}]},{"hosts":[{"name":"bad","hostname":"x","username":"x","privateKey":"secret"}]}]:
   with self.assertRaises(ValueError):m.validate(data)
  with tempfile.TemporaryDirectory() as root:
   with self.assertRaises(ValueError):m.stage(pathlib.Path(root),"../bad",{})
if __name__=="__main__":unittest.main()
