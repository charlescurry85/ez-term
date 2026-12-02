#!/usr/bin/env python3
"""Local stdio MCP frontend for a fixed, separately configured Mac QA runner."""
import base64,json,os,pathlib,re,subprocess,sys
CONFIG=pathlib.Path.home()/".config/ez-term/developer.json"
NAMES={"status":"Read dedicated simulator and physical-device availability.","launch":"Install and launch the app's existing simulator build on its dedicated QA simulator.","screenshot":"Capture the dedicated simulator screen.","run_ui_tests":"Run the app-specific UI test suite on its dedicated simulator."}
def command(name,args):
    if name not in NAMES or type(args) is not dict:raise ValueError("Unknown tool")
    if name=="run_ui_tests":
        if set(args)!={"suite"} or args["suite"] not in ("tour","bridge"):raise ValueError("Invalid suite")
        return [name,args["suite"]]
    if args:raise ValueError("Unexpected arguments")
    return [name]
def execute(name,args):
    cmd=command(name,args)
    cfg=json.loads(CONFIG.read_text());host=cfg["sshHost"]
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}",host):raise ValueError("Invalid SSH alias")
    p=subprocess.run(["ssh","-o","BatchMode=yes","-o","StrictHostKeyChecking=yes","-o","ConnectTimeout=8",host,"$HOME/.local/bin/ez-term-qa-runner",*cmd],capture_output=True,timeout=240)
    if p.returncode:return {"isError":True,"content":[{"type":"text","text":p.stderr.decode(errors="replace")[-2000:] or "QA runner failed"}]}
    if name=="screenshot":
        if not p.stdout.startswith(bytes.fromhex("ffd8")) or not p.stdout.endswith(bytes.fromhex("ffd9")):
            return {"isError":True,"content":[{"type":"text","text":"QA runner did not return a valid JPEG."}]}
        return {"content":[{"type":"image","data":base64.b64encode(p.stdout).decode(),"mimeType":"image/jpeg"}]}
    return {"content":[{"type":"text","text":p.stdout.decode(errors="replace")[-12000:]}]}
def serve():
    for line in sys.stdin:
        try:
            q=json.loads(line)
            if "id" not in q:continue
            method=q.get("method");p=q.get("params",{})
            if method=="initialize":r={"protocolVersion":p.get("protocolVersion","2025-06-18"),"capabilities":{"tools":{}},"serverInfo":{"name":"ez-term-developer","version":"1.0.0"}}
            elif method=="ping":r={}
            elif method=="tools/list":r={"tools":[{"name":n,"description":d,"inputSchema":{"type":"object","properties":({"suite":{"type":"string","enum":["tour","bridge"]}} if n=="run_ui_tests" else {}),"required":(["suite"] if n=="run_ui_tests" else []),"additionalProperties":False}} for n,d in NAMES.items()]}
            elif method=="tools/call":
                try:r=execute(p["name"],p.get("arguments",{}))
                except (ValueError,KeyError,OSError,subprocess.SubprocessError):r={"isError":True,"content":[{"type":"text","text":"Developer operation failed or QA configuration unavailable."}]}
            else:
                print(json.dumps({"jsonrpc":"2.0","id":q["id"],"error":{"code":-32601,"message":"Method not found"}}),flush=True);continue
            print(json.dumps({"jsonrpc":"2.0","id":q["id"],"result":r}),flush=True)
        except (ValueError,KeyError,TypeError):continue
if __name__=="__main__":serve()
