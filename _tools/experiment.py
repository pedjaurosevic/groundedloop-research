#!/usr/bin/env python3
"""GroundedLoop pilot: deterministic policy test and bounded live fixed-draft A/B."""
import argparse, hashlib, json, pathlib, time, urllib.request
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "stages/02_design/output/cases.json"
OUT = ROOT / "stages/03_experiment/output"
BASE = "http://127.0.0.1:18083"
def now(): return datetime.now(timezone.utc).isoformat()
def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n")
def gate(case, candidate):
    # No oracle access. Conformance applies only to this structured synthetic evidence.
    values = {e["value"] for e in case["evidence"]
              if e["source"]=="fixture-observer" and e["entity"]==case["entity"]
              and e["field"]==case["field"] and e["revision"]==case["revision"]}
    if len(values)!=1: return "UNRESOLVED", case["draft"]
    observed = next(iter(values))
    if observed==case["draft"]: return "KEEP", case["draft"]
    if candidate==observed: return "REVISE", candidate
    return "UNRESOLVED", case["draft"]
def score(rows):
    n=len(rows)
    counts={}
    for name in ("draft","candidate","final"):
        counts[name+"_correct"]=sum(x[name]==x["oracle"] for x in rows)
    for name in ("candidate","final"):
        counts[name+"_degraded"]=sum(x["draft"]==x["oracle"] and x[name]!=x["oracle"] for x in rows)
        counts[name+"_repaired"]=sum(x["draft"]!=x["oracle"] and x[name]==x["oracle"] for x in rows)
    return {"n":n,**counts,"unresolved":sum(x["decision"]=="UNRESOLVED" for x in rows)}
def offline(cases):
    rows=[]
    for c in cases:
        decision, final=gate(c,c["proposed"])
        rows.append({"id":c["id"],"kind":c["kind"],"draft":c["draft"],"candidate":c["proposed"],
                     "final":final,"oracle":c["oracle"],"decision":decision,
                     "pass":decision==c["expected"] and final==c["expected_final"]})
    output={"timestamp":now(),"kind":"synthetic deterministic policy conformance",
            "fixture_sha256":hashlib.sha256(DATA.read_bytes()).hexdigest(),
            "counts":score(rows),"rows":rows}
    write(OUT/"e00.json",output)
    ok=all(x["pass"] for x in rows)
    (OUT/"e00-check.md").write_text(("pass" if ok else "fail: policy mismatch")+"\n"
        +f"{sum(x['pass'] for x in rows)}/{len(rows)} synthetic policy cases matched; no LLM calls.\n")
    print(json.dumps(output["counts"]))
    return 0 if ok else 1
def http(path, body=None, timeout=5):
    data=None if body is None else json.dumps(body).encode()
    req=urllib.request.Request(BASE+path,data=data, headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=timeout) as r: return json.load(r)
def idle():
    slots=http("/slots")
    if not isinstance(slots,list) or not slots or any(s.get("is_processing") is not False for s in slots):
        raise RuntimeError("Model slot not verified idle; no inference started.")
def model():
    m=http("/v1/models")["data"][0]["id"]
    if "qwen4" not in m.lower(): raise RuntimeError("Expected Qwen4 model, got "+m)
    return m
def live(cases):
    # Check before creating a run; do not queue behind the user's active job.
    idle(); selected=model(); idle()
    cases=cases[:8]
    d=OUT/("e01-"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"))
    d.mkdir(exist_ok=False)
    rows=[]; started=now(); error=None
    for c in cases:
        try:
            if model()!=selected: raise RuntimeError("Model changed; stop.")
            idle()
            # The oracle, expected gate decision and expected final value never reach the model.
            task={k:c[k] for k in ("entity","field","revision","draft","feedback","evidence")}
            messages=[{"role":"system","content":'Review a proposed answer. Consider the critic and supplied evidence. Return only JSON: {"value":"your candidate string"}. No other text.'},
                      {"role":"user","content":json.dumps(task,ensure_ascii=False)}]
            body={"model":selected,"messages":messages,"temperature":0,"max_tokens":96,"stream":False,
                  "chat_template_kwargs":{"enable_thinking":False}}
            t=time.monotonic()
            response=http("/v1/chat/completions",body,timeout=30)
            elapsed=time.monotonic()-t
            msg=response["choices"][0]["message"]
            content=msg.get("content") or ""
            candidate=None; parse_error=None
            try:
                parsed=json.loads(content)
                if type(parsed) is not dict or type(parsed.get("value")) is not str:
                    raise ValueError("expected string under value")
                candidate=parsed["value"]
            except (ValueError,TypeError) as e: parse_error=str(e)
            decision, final=gate(c,candidate)
            rows.append({"id":c["id"],"draft":c["draft"],"candidate":candidate,"oracle":c["oracle"],
                         "final":final,"decision":decision,"raw":content,"parse_error":parse_error,
                         "prompt":messages,"elapsed_s":elapsed,"usage":response.get("usage"),
                         "response_model":response.get("model")})
            write(d/"run.json",{"started":started,"model":selected,"rows":rows,
                      "fixture_sha256":hashlib.sha256(DATA.read_bytes()).hexdigest(),"counts":score(rows),
                      "complete":False,"request_settings":{"temperature":0,"max_tokens":96}})
        except Exception as e:
            error=str(e); break
    complete=len(rows)==len(cases) and all(x["parse_error"] is None for x in rows)
    artifact={"started":started,"ended":now(),"model":selected,"rows":rows,
              "fixture_sha256":hashlib.sha256(DATA.read_bytes()).hexdigest(),"counts":score(rows),
              "complete":complete,"error":error,"request_settings":{"temperature":0,"max_tokens":96}}
    write(d/"run.json",artifact)
    (d/"check.md").write_text(("pass" if complete else "fail: incomplete or invalid candidate records")+"\n"
         +f"{len(rows)}/{len(cases)} cases recorded; this checks integrity, not benefit. Error: {error}\n")
    print(json.dumps({"path":str(d),**artifact["counts"],"complete":complete,"error":error}))
    return 0 if complete else 1
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("mode",choices=["offline","live"]); a=p.parse_args()
    cases=json.loads(DATA.read_text()); OUT.mkdir(parents=True,exist_ok=True)
    if a.mode=="offline": raise SystemExit(offline(cases))
    try: raise SystemExit(live(cases))
    except Exception as e: print(str(e)); raise SystemExit(2)
