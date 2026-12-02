#!/usr/bin/env python3
"""Local stdio MCP for staging reviewed, non-secret EZ Term configuration."""
import datetime, json, os, pathlib, re, sys, tempfile, uuid
ROOT=pathlib.Path.home()/".local/share/ez-term/config-bridge"
KINDS={"linux","codex","antigravity","claude","gemini","hub","other"}
BOOLS={"cursorBlinks","keepScreenOn","showUsage","reopenLastTerminal","replayTutorials"}
PREFS=BOOLS|{"fontSize","scrollbackLines","theme"}
def require(ok):
    if not ok: raise ValueError("Invalid or unsupported configuration")
def keys(obj, allowed):
    require(type(obj) is dict and set(obj)<=allowed)
def string(s, size=128):
    return isinstance(s,str) and 0<len(s)<=size and all(ord(c)>=32 and ord(c)!=127 for c in s)
def validate(config):
    keys(config,{"preferences","profiles","hosts"})
    require(bool(config))
    prefs=config.get("preferences",{});keys(prefs,PREFS)
    for k,v in prefs.items():
        if k in BOOLS:require(type(v) is bool)
        elif k=="fontSize":require(type(v) in (int,float) and 10<=v<=28)
        elif k=="scrollbackLines":require(type(v) is int and 1000<=v<=100000)
        elif k=="theme":require(v in ("midnight","graphite","solarizedDark","light"))
    profiles=config.get("profiles",[]);require(type(profiles) is list and len(profiles)<=32)
    seen=set()
    for p in profiles:
        keys(p,{"id","name","kind","command","directory","monitorAccountID"})
        require(string(p.get("id")) and re.fullmatch(r"[A-Za-z0-9_-]+",p["id"]) and p["id"] not in seen);seen.add(p["id"])
        require(string(p.get("name"),64) and re.fullmatch(r"[A-Za-z0-9 _-]+",p["name"]))
        require(p.get("kind") in KINDS)
        # A single executable and simple flags only; no shell operators, redirects, expansions or credentials.
        require(isinstance(p.get("command"),str) and len(p["command"])<=256 and (p["kind"]=="linux" or bool(p["command"])) and re.fullmatch(r"[A-Za-z0-9_./ -]*",p["command"]))
        directory=p.get("directory","");require(directory=="" or (string(directory,512) and directory.startswith("/")))
        require(p.get("monitorAccountID") is None or (string(p["monitorAccountID"]) and re.fullmatch(r"[A-Za-z0-9_-]+",p["monitorAccountID"])))
    hosts=config.get("hosts",[]);require(type(hosts) is list and len(hosts)<=16)
    for h in hosts:
        keys(h,{"name","hostname","username","port","transport"})
        require(string(h.get("name"),80) and string(h.get("hostname"),253) and re.fullmatch(r"[A-Za-z0-9.:-]+",h["hostname"]))
        require(string(h.get("username"),64) and re.fullmatch(r"[A-Za-z0-9_.-]+",h["username"]))
        require(type(h.get("port",22)) is int and 1<=h.get("port",22)<=65535)
        require(h.get("transport","ssh") in ("ssh","auto","mosh","et"))
    require(len(json.dumps(config))<=40000)
    return config
def paired(root,device):
    require(isinstance(device,str) and str(uuid.UUID(device))==device)
    d=root/device
    require(not d.is_symlink() and (d/"paired").is_file() and not (d/"paired").is_symlink())
    return d
def read(path):
    if not path.exists():return None
    require(not path.is_symlink() and path.stat().st_size<=65536)
    return json.loads(path.read_text())
def write(path,data):
    with tempfile.NamedTemporaryFile(mode="w",dir=path.parent,delete=False) as f:
        name=f.name;json.dump(data,f);f.flush();os.fsync(f.fileno())
    os.replace(name,path)
def stage(root,device,configuration):
    d=paired(root,device);validate(configuration)
    proposal=dict(version=1,revision=str(uuid.uuid4()),createdAt=datetime.datetime.now(datetime.timezone.utc).isoformat(),**configuration)
    write(d/"proposal.json",proposal)
    return {"revision":proposal["revision"],"state":"awaiting_phone","note":"Not applied until the owner reviews and accepts in EZ Term."}
def status(root,device):
    d=paired(root,device);p=read(d/"proposal.json");r=read(d/"receipt.json")
    if not p:return {"state":"paired"}
    return {"revision":p["revision"],"state":r.get("status","unknown") if r and r.get("revision")==p["revision"] else "awaiting_phone","receipt":r if r and r.get("revision")==p["revision"] else None}
def devices(root):
    return sorted(d.name for d in root.iterdir() if d.is_dir() and not d.is_symlink() and (d/"paired").is_file()) if root.is_dir() else []
def tool(name,desc,props,required):
    return {"name":name,"description":desc,"inputSchema":{"type":"object","properties":props,"required":required,"additionalProperties":False}}
TOOLS=[tool("list_devices","List phones opted in via authenticated SSH.",{},[]),
       tool("stage_configuration","Stage a non-secret configuration proposal. Does not apply or execute anything on the phone.",{"device":{"type":"string"},"configuration":{"type":"object"}},["device","configuration"]),
       tool("configuration_status","Check the phone receipt for the latest proposed revision.",{"device":{"type":"string"}},["device"])]
def call(name,args,root=ROOT):
    if name=="list_devices":keys(args,set());return {"devices":devices(root)}
    if name=="stage_configuration":keys(args,{"device","configuration"});return stage(root,args["device"],args["configuration"])
    if name=="configuration_status":keys(args,{"device"});return status(root,args["device"])
    raise ValueError("Unknown tool")
def serve():
    for line in sys.stdin:
        try:
            q=json.loads(line)
            if "id" not in q:continue
            mid=q["id"];method=q.get("method");params=q.get("params",{})
            if method=="initialize":
                result={"protocolVersion":"2025-06-18","capabilities":{"tools":{}},"serverInfo":{"name":"ez-term-config","version":"1.0.0"}}
            elif method=="ping":result={}
            elif method=="tools/list":result={"tools":TOOLS}
            elif method=="tools/call":
                try:result={"content":[{"type":"text","text":json.dumps(call(params["name"],params.get("arguments",{})))}]}
                except (ValueError,KeyError,OSError,TypeError):result={"isError":True,"content":[{"type":"text","text":"Invalid configuration or device not paired."}]}
            else:
                print(json.dumps({"jsonrpc":"2.0","id":mid,"error":{"code":-32601,"message":"Method not found"}}),flush=True);continue
            print(json.dumps({"jsonrpc":"2.0","id":mid,"result":result}),flush=True)
        except (ValueError,TypeError,KeyError):continue
if __name__=="__main__":
    os.umask(0o077)
    if len(sys.argv)==1:serve()
    elif sys.argv[1]=="list":print(json.dumps({"devices":devices(ROOT)}))
    elif sys.argv[1]=="stage" and len(sys.argv)==3:print(json.dumps(stage(ROOT,sys.argv[2],json.load(sys.stdin))))
    elif sys.argv[1]=="status" and len(sys.argv)==3:print(json.dumps(status(ROOT,sys.argv[2])))
    else:sys.exit("Usage: config-mcp.py [list|stage DEVICE|status DEVICE]; no args = MCP stdio")
