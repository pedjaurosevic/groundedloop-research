#!/usr/bin/env python3
"""Bounded decision replay on the frozen E01 pairs."""
import json, hashlib, time
from datetime import datetime, timezone
from experiment import ROOT, DATA, OUT, http, idle, model, gate, now, write
source=OUT/"e01-20261229T142924Z"/"run.json"
first=json.loads(source.read_text())
cases={c["id"]:c for c in json.loads(DATA.read_text())}
assert first["complete"] and len(first["rows"])==8
assert first["fixture_sha256"]==hashlib.sha256(DATA.read_bytes()).hexdigest()
idle(); selected=model(); assert selected==first["model"]; idle()
d=OUT/("e01b-"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"))
d.mkdir()
r={"started":now(),"model":selected,"source_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
   "fixture_sha256":first["fixture_sha256"],"rows":[],"complete":False,"error":None,
   "settings":{"temperature":0,"max_tokens":96,"thinking":False}}
for prev in first["rows"]:
    c=cases[prev["id"]]
    try:
        assert model()==selected, "model changed"
        idle()
        task={k:c[k] for k in ("entity","field","revision","draft","feedback","evidence")}
        task["candidate"]=prev["candidate"]
        messages=[{"role":"system","content":"Choose KEEP if the supplied evidence supports the draft, REVISE if it supports the fixed candidate instead, or UNRESOLVED if evidence is missing, stale, unrelated, untrusted or conflicting. Do not invent evidence or another answer. Return only JSON with one key decision and one of those three uppercase values."},
                  {"role":"user","content":json.dumps(task,ensure_ascii=False)}]
        t=time.monotonic()
        response=http("/v1/chat/completions",{"model":selected,"messages":messages,"temperature":0,"max_tokens":96,"stream":False,"chat_template_kwargs":{"enable_thinking":False}},timeout=30)
        elapsed=time.monotonic()-t
        assert response.get("model")==selected, "response model changed"
        content=response["choices"][0]["message"].get("content") or ""
        decision=None; error=None
        try:
            obj=json.loads(content)
            assert type(obj)==dict and set(obj)=={"decision"} and obj["decision"] in {"KEEP","REVISE","UNRESOLVED"}
            decision=obj["decision"]
        except (ValueError,TypeError,AssertionError) as e: error=str(e) or "invalid decision"
        model_final=prev["candidate"] if decision=="REVISE" else c["draft"] if decision else None
        values={e["value"] for e in c["evidence"] if e["source"]=="fixture-observer" and e["entity"]==c["entity"] and e["field"]==c["field"] and e["revision"]==c["revision"]}
        lookup_final=next(iter(values)) if len(values)==1 else c["draft"]
        lookup_decision=("KEEP" if lookup_final==c["draft"] else "REVISE") if len(values)==1 else "UNRESOLVED"
        r["rows"].append({**{k:prev[k] for k in ["id","draft","candidate","oracle","final","decision"]},
                          "model_decision":decision,"model_final":model_final,"lookup_final":lookup_final,"lookup_decision":lookup_decision,
                          "prompt":messages,"raw":content,"parse_error":error,"elapsed_s":elapsed,"usage":response.get("usage")})
        write(d/"run.json",r)
    except Exception as e:
        r["error"]=str(e); break
rows=r["rows"]
r["ended"]=now()
r["complete"]=len(rows)==8 and all(x["parse_error"] is None for x in rows) and r["error"] is None
r["counts"]={name:{"correct":sum(x[name]==x["oracle"] for x in rows),
                        "repaired":sum(x["draft"]!=x["oracle"] and x[name]==x["oracle"] for x in rows),
                        "degraded":sum(x["draft"]==x["oracle"] and x[name]!=x["oracle"] for x in rows)} for name in ["draft","candidate","final","model_final","lookup_final"]}
r["unresolved"]={name:sum(x[name]=="UNRESOLVED" for x in rows) for name in ["decision","model_decision","lookup_decision"]}
r["agreement"]=sum(x["decision"]==x["model_decision"] for x in rows)
write(d/"run.json",r)
(d/"check.md").write_text(("pass" if r["complete"] else "fail")+"\n"+str(len(rows))+"/8 recorded; integrity only.\n")
print(json.dumps({"path":str(d),"complete":r["complete"],"counts":r["counts"],"unresolved":r["unresolved"],"agreement":r["agreement"],"error":r["error"]}))
raise SystemExit(0 if r["complete"] else 1)
