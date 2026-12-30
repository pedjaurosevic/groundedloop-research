"""Minimal single-writer event ledger for durable evidence-bound claims."""
import argparse,copy,hashlib,json,os,pathlib,subprocess,sys,tempfile
from experiment import OUT,now,write
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def digest(x):return hashlib.sha256(canon(x)).hexdigest()
def empty():return {"claims":{},"sources":{},"scope":[],"model":None}
def apply(state,event):
    s=copy.deepcopy(state);t=event["type"];x=event["data"]
    if t=="init":
        if s["claims"]:raise ValueError("already initialized")
        s["scope"]=list(x["scope"]);s["model"]=x["model"]
        s["claims"]={k:{"value":v,"citation":None,"status":"UNVERIFIED"} for k,v in x["claims"].items()}
    elif t=="observe":
        if x["id"] in s["sources"]:raise ValueError("source id already exists")
        if x["claim"] not in s["claims"]:raise ValueError("unknown claim")
        if type(x["revision"])!=int or x["revision"]<1:raise ValueError("invalid revision")
        s["sources"][x["id"]]=copy.deepcopy(x)
        # A newer trusted, active observation invalidates earlier support; no silent fact replacement.
        if x["authority"]=="official":
            cl=s["claims"][x["claim"]];prior=s["sources"].get(cl["citation"],{})
            if prior and (x["revision"]>prior["revision"] or (x["active"] and x["revision"]==prior["revision"] and x["value"]!=cl["value"])):cl["status"]="UNVERIFIED"
    elif t=="withdraw":
        obs=s["sources"].get(x["id"])
        if not obs or not obs["active"]:raise ValueError("unknown/inactive source")
        obs["active"]=False
        for cl in s["claims"].values():
            if cl["citation"]==x["id"]:cl["status"]="UNVERIFIED"
    elif t=="correction":
        k=x["claim"]
        if k not in s["scope"] or k not in s["claims"]:raise ValueError("outside authorized scope")
        cl=s["claims"][k]
        if cl!=x["expected"]:raise ValueError("stale claim precondition")
        obs=s["sources"].get(x["source"])
        eligible=[z for z in s["sources"].values() if z["claim"]==k and z["authority"]=="official" and z["active"]]
        latest=max((z["revision"] for z in s["sources"].values() if z["claim"]==k and z["authority"]=="official"),default=0)
        latest_values={z["value"] for z in eligible if z["revision"]==latest}
        if not obs or obs not in eligible or obs["revision"]!=latest or latest_values!={x["value"]} or obs["value"]!=x["value"]:raise ValueError("unsupported or conflicting correction")
        s["claims"][k]={"value":x["value"],"citation":x["source"],"status":"VERIFIED"}
    elif t=="model":s["model"]=x["id"]
    else:raise ValueError("unknown event type")
    return s
def replay(path):
    s=empty();head="0"*64;n=0
    if not path.exists():return s,head,n
    for line in path.read_bytes().splitlines(keepends=True):
        if not line.endswith(b"\n"):raise ValueError("truncated ledger")
        e=json.loads(line)
        if e["seq"]!=n+1 or e["prev"]!=head or digest(e["event"]|{"seq":e["seq"],"prev":e["prev"]})!=e["hash"]:raise ValueError("invalid hash chain")
        s=apply(s,e["event"]);head=e["hash"];n=e["seq"]
    return s,head,n
def append(path,event):
    state,head,n=replay(path);new=apply(state,event)
    e=dict(seq=n+1,prev=head,event=event,hash=digest(event|{"seq":n+1,"prev":head}))
    # Single-writer fixture only. A future service must lock around replay+append.
    with path.open("ab") as f:f.write(canon(e)+b"\n");f.flush();os.fsync(f.fileno())
    return new
def test():
    checks=[]
    def check(name,cond):assert cond,name;checks.append(name)
    with tempfile.TemporaryDirectory() as td:
        path=pathlib.Path(td)/"ledger.jsonl"
        def ev(t,**x):return append(path,{"type":t,"data":x})
        def obs(id,value,rev,claim="venue",authority="official"):return ev("observe",id=id,value=value,claim=claim,revision=rev,authority=authority,active=True)
        def correction(value,id,claim="venue",expected=None):
            if expected is None:expected=replay(path)[0]["claims"][claim]
            return ev("correction",claim=claim,value=value,source=id,expected=expected)
        def reject(name,fn):
            before=path.read_bytes()
            try:fn()
            except ValueError:check(name,path.read_bytes()==before)
            else:raise AssertionError(name)
        ev("init",claims={"venue":"Hall A","time":"09:00"},scope=["venue"],model="qwen4-fixture")
        obs("a","Hall B",2)
        st=correction("Hall B","a")
        check("verified repair",st["claims"]["venue"]=={"value":"Hall B","citation":"a","status":"VERIFIED"})
        check("unrelated preserved",st["claims"]["time"]["value"]=="09:00")
        restored=json.loads(subprocess.check_output([sys.executable,__file__,"replay",str(path)],text=True))
        check("restart reconstructs state and head",restored==list(replay(path)))
        ev("model",id="another-model-fixture")
        check("model identity changes but claims do not",replay(path)[0]["claims"]==st["claims"])
        old=copy.deepcopy(st["claims"]["venue"])
        st=ev("withdraw",id="a")
        check("withdrawal invalidates support, not value",st["claims"]["venue"]=={"value":"Hall B","citation":"a","status":"UNVERIFIED"})
        reject("withdrawn source cannot certify",lambda:correction("Hall B","a"))
        obs("b","Hall B",3); st=correction("Hall B","b")
        check("citation-only re-grounding",st["claims"]["venue"]=={"value":"Hall B","citation":"b","status":"VERIFIED"})
        reject("stale patch precondition",lambda:correction("Hall B","b",expected=old))
        obs("c","10:00",3,claim="time")
        reject("out-of-scope correction",lambda:correction("10:00","c",claim="time"))
        obs("u","Hall C",4,authority="unverified")
        reject("untrusted observation cannot certify",lambda:correction("Hall C","u"))
        reject("unsupported value rejected",lambda:correction("Hall D","b"))
        obs("d","Hall D",4)
        check("newer revision invalidates old support",replay(path)[0]["claims"]["venue"]["status"]=="UNVERIFIED")
        reject("stale source rejected",lambda:correction("Hall B","b"))
        obs("e","Hall E",4)
        reject("conflict rejected",lambda:correction("Hall D","d"))
        ev("withdraw",id="e");st=correction("Hall D","d")
        check("resolved conflict supports repair",st["claims"]["venue"]["status"]=="VERIFIED")
        obs("f","Hall F",4)
        check("late same-revision contradiction invalidates verified claim",replay(path)[0]["claims"]["venue"]["status"]=="UNVERIFIED")
        reject("late conflict blocks re-verification",lambda:correction("Hall D","d"))
        ev("withdraw",id="f");st=correction("Hall D","d")
        ev("withdraw",id="d")
        reject("withdraw latest does not revive older source",lambda:correction("Hall B","b"))
        obs("h","Hall H",5);st=correction("Hall H","h")
        ev("observe",id="i",value="Hall I",claim="venue",revision=6,authority="official",active=False)
        check("newer already-withdrawn revision invalidates older confirmation",replay(path)[0]["claims"]["venue"]["status"]=="UNVERIFIED")
        reject("already-withdrawn latest revision prevents stale fallback",lambda:correction("Hall H","h"))
        obs("j","Hall J",7);st=correction("Hall J","j")
        raw=path.read_bytes()
        corrupt=pathlib.Path(td)/"corrupt.jsonl";corrupt.write_bytes(raw.replace(b"Hall A",b"Hall X",1))
        try:replay(corrupt)
        except ValueError:checks.append("tampered record rejected")
        else:raise AssertionError("tamper accepted")
        corrupt.write_bytes(raw[:-1])
        try:replay(corrupt)
        except ValueError:checks.append("truncated record rejected")
        else:raise AssertionError("truncation accepted")
        check("full history replayable",len(path.read_text().splitlines())==replay(path)[2])
        result={"timestamp":now(),"checks":checks,"passed":len(checks),"events":replay(path)[2],"head":replay(path)[1],"final_state":st,"model_calls":0,"scope":"single-writer synthetic ledger conformance; not actual model memory"}
        write(OUT/"e03-v3-offline.json",result);(OUT/"e03-v3-offline-check.md").write_text("pass\n"+str(len(checks))+" checks passed\n")
        print(json.dumps(result))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("mode",choices=["test","replay"]);p.add_argument("path",nargs="?");a=p.parse_args()
    if a.mode=="test":test()
    else:print(json.dumps(replay(pathlib.Path(a.path))))
