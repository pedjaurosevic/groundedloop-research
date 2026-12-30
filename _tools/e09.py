#!/usr/bin/env python3
"""E09 supplement; reuse frozen E06 prompts, scoring and sandbox without changing E06 artifacts."""
import hashlib, json, pathlib, time
from datetime import datetime,timezone
import e06 as e
from e04_harness import MODELS,ready,api
from experiment import ROOT,OUT,now,write
P=ROOT/"stages/02_design/output/e09-protocol.md"
M="gemma-e4b"
MODELS[M]=("http://127.0.0.1:18095","gemma-4-e4b-e09")
def main():
    off=json.loads((OUT/"e06-offline.json").read_text())
    assert [off[k] for k in ("fixture_sha","gold_sha","protocol_sha","runner_sha")]==[e.sha(e.C),e.sha(e.G),e.sha(e.P),e.sha(pathlib.Path(e.__file__))]
    d=OUT/("e09-"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"));d.mkdir()
    r={"started":now(),"model":MODELS[M][1],"preregistered":{**off,"e09_protocol_sha":e.sha(P),"e09_runner_sha":e.sha(pathlib.Path(__file__))},"rows":[],"error":None,"complete":False}
    r["preregistered"].pop("cases",None)
    def save():write(d/"run.json",r)
    print("RUN",d,flush=True);save()
    try:
        ready(M);r["model_metadata"]=api(MODELS[M][0],"/v1/models");save()
        for c in e.CASES:
            row={"machine":M,"id":c["id"],"calls":[],"completed":False};r["rows"].append(row);save()
            a=e.call(M,c,row);save()
            a_info=e.inspect(c,a) if a is not None else None
            b=e.call(M,{**c,"previous_attempt":{"candidate":a,"public_outcomes":a_info["public"] if a_info else None,"format_valid":a is not None},"instruction":"Reconsider the prior candidate in light of the public outcomes; preserve correct behavior and the protected function."},row);save()
            b_info=e.inspect(c,b) if b is not None else None
            accept_a=a is not None and e.gate(c,a,a_info)
            accept_b=b is not None and e.gate(c,b,b_info)
            original=c["original"];d1=a if a is not None else original;d2=b if b is not None else d1
            gd=a if accept_a else original;gl=b if accept_b else gd
            row.update(candidates={"direct":a,"loop":b},accepted={"direct":accept_a,"loop":accept_b},scores={k:e.score(c,x) for k,x in dict(original=original,direct=d1,loop=d2,gated_direct=gd,gated_loop=gl).items()},completed=True)
            save();print(c["id"],{k:(e.success(v),v["scope"]) for k,v in row["scores"].items()},row["accepted"],flush=True)
    except Exception as exc:r["error"]=str(exc);print("STOP",str(exc),flush=True)
    r["results"]=e.aggregate(r["rows"]);r["complete"]=len(r["rows"])==len(e.CASES) and all(x["completed"] for x in r["rows"])
    r["ended"]=now();save()
    calls=[c for x in r["rows"] for c in x["calls"]]
    (d/"check.md").write_text(("pass" if r["complete"] else "fail: incomplete")+"\n"+f"{sum(x['completed'] for x in r['rows'])}/12 paired cases; {len(calls)}/24 calls; {sum('parse_error' in c for c in calls)} parse failures\n")
    print(json.dumps(r["results"]),flush=True)
if __name__=="__main__":main()
