#!/usr/bin/env python3
"""Read account limits without sending AI prompts or attaching to work sessions."""
import datetime as dt
import fcntl
import json
import os
import pathlib
import selectors
import shutil
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path.home()/".local/share/ez-term"
CONFIG = pathlib.Path.home()/".config/ez-term/accounts.json"
UTC=dt.timezone.utc
def now(): return dt.datetime.now(UTC).isoformat()
def reset_iso(value):
    try:
        d=dt.datetime.fromtimestamp(value,UTC) if isinstance(value,(int,float)) else dt.datetime.fromisoformat(str(value).replace("Z","+00:00"))
        if d.tzinfo is None or d.year<2000: return None
        return d.astimezone(UTC).isoformat()
    except (ValueError,TypeError,OverflowError,OSError): return None

def group_accounts(accounts):
    groups={}
    for a in accounts:
        provider=a["provider"]
        identity=(provider,str(pathlib.Path(a.get("home",str(pathlib.Path.home()/".codex"))).expanduser().resolve())) if provider=="codex" else (provider,a.get("accountKey",a["id"]))
        groups.setdefault(identity,[]).append(a)
    return list(groups.values())

def parse_agy(text):
    rows=[]
    for line in text.splitlines():
        f=line.split("\t")
        if len(f)!=4: continue
        pool,window,pct,reset=f
        if not pct.endswith("%"): continue
        try: remaining=float(pct[:-1])
        except ValueError: continue
        if not 0<=remaining<=100: continue
        minutes={"Five Hour Limit Remaining":300,"Weekly Limit Remaining":10080}.get(window)
        if minutes and pool and len(pool)<100: rows.append(dict(pool=pool,minutes=minutes,remaining=remaining,resetAt=reset_iso(reset)))
    return rows

def model_pool(model,pools):
    # Model family inference, not an independently metered quota.
    names={r["pool"] for r in pools}
    if "orchestrator" in model.lower(): return None
    if model.startswith("gemini-") and "Gemini Models" in names: return "Gemini Models"
    if model.startswith(("claude-","gpt-")) and "Claude and GPT models" in names: return "Claude and GPT models"
    return None

def codex(a):
    env=os.environ.copy(); env["CODEX_HOME"]=str(pathlib.Path(a["home"]).expanduser())
    exe=shutil.which(a.get("executable","codex"))
    if not exe: raise RuntimeError("CLI unavailable")
    p=subprocess.Popen([exe,"app-server","--listen","stdio://"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env,cwd=ROOT,start_new_session=True)
    sel=selectors.DefaultSelector(); sel.register(p.stdout,selectors.EVENT_READ); buf=b""
    def send(x): p.stdin.write((json.dumps(x)+"\n").encode()); p.stdin.flush()
    def read(i,seconds):
        nonlocal buf
        end=time.monotonic()+seconds
        while time.monotonic()<end:
            while b"\n" in buf:
                line,buf=buf.split(b"\n",1)
                try: x=json.loads(line)
                except ValueError: continue
                if x.get("id")==i:
                    if "result" not in x: raise RuntimeError("Provider read failed")
                    return x["result"]
            if not sel.select(max(0,end-time.monotonic())): break
            chunk=os.read(p.stdout.fileno(),65536)
            if not chunk: break
            buf+=chunk
            if len(buf)>2_000_000: raise RuntimeError("Response too large")
        raise TimeoutError()
    try:
        send(dict(id=1,method="initialize",params={"clientInfo":{"name":"ez-term-usage","version":"1.0"}})); read(1,8)
        send(dict(method="initialized")); send(dict(id=2,method="account/rateLimits/read")); result=read(2,25)
        windows=[]
        buckets=result.get("rateLimitsByLimitId") or {"codex":result.get("rateLimits") or {}}
        for bucket,snapshot in buckets.items():
            for k in ("primary","secondary"):
                v=snapshot.get(k) or {}; used=v.get("usedPercent"); minutes=v.get("windowDurationMins")
                if isinstance(used,(int,float)) and 0<=used<=100 and isinstance(minutes,int) and minutes>0:
                    windows.append(dict(pool=str(bucket),minutes=minutes,remaining=100-used,resetAt=reset_iso(v.get("resetsAt"))))
        if not windows: raise RuntimeError("No rate limits")
        return dict(windows=windows,models=[],allowed=result.get("ordinaryUsageAllowed"))
    finally:
        sel.close(); p.terminate()
        try:p.wait(3)
        except subprocess.TimeoutExpired:p.kill();p.wait()

def agy(a):
    exe=shutil.which(a.get("executable","agy"))
    if not exe: raise RuntimeError("CLI unavailable")
    def run(args):
        return subprocess.run([exe,*args],cwd=ROOT,capture_output=True,text=True,timeout=40,check=True).stdout
    pools=parse_agy(run(["-p","/usage","--output-format","text","--print-timeout","30s"]))
    if not pools: raise RuntimeError("No quota data")
    models=[]
    try:
        for line in run(["models"]).splitlines():
            f=line.split("\t")
            if len(f)==2 and f[0] and len(f[0])<150 and len(f[1])<150:
                models.append(dict(id=f[0],name=f[1],pool=model_pool(f[0],pools)))
    except (OSError,subprocess.SubprocessError): pass
    return dict(windows=pools,models=models,allowed=None)

def collect(group,previous):
    a=group[0]
    base=dict(id=a["id"],label=a["label"],provider=a["provider"],aliases=list(dict.fromkeys(x["label"] for x in group)),checkedAt=now())
    try:
        method={"codex":codex,"antigravity":agy}.get(a["provider"])
        if not method: raise RuntimeError("Unsupported provider")
        result=method(a)
        return dict(**base,**result,observedAt=now(),status="ok")
    except Exception:
        old=previous.get(a["id"],{})
        return dict(**base,windows=old.get("windows",[]),models=old.get("models",[]),allowed=old.get("allowed"),observedAt=old.get("observedAt"),status="unavailable")

def main():
    os.umask(0o077);ROOT.mkdir(parents=True,exist_ok=True)
    with (ROOT/"usage.lock").open("a") as lock:
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:return
        config=json.loads(CONFIG.read_text())
        if not config.get("enabled",True):return
        accounts=config["accounts"]
        if len(accounts)>32:raise ValueError("Too many accounts")
        if len({a["id"] for a in accounts})!=len(accounts):raise ValueError("Duplicate profile IDs")
        cache=ROOT/"usage.json"
        try: previous={a["id"]:a for a in json.loads(cache.read_text())["accounts"]}
        except (OSError,ValueError,KeyError):previous={}
        groups=group_accounts(accounts)
        with ThreadPoolExecutor(max_workers=3) as pool:
            results=list(pool.map(lambda g:collect(g,previous),groups))
        with tempfile.NamedTemporaryFile(mode="w",dir=ROOT,delete=False) as f:
            json.dump(dict(version=1,checkedAt=now(),accounts=results),f); f.flush();os.fsync(f.fileno());name=f.name
        os.replace(name,cache)
if __name__=="__main__":main()
