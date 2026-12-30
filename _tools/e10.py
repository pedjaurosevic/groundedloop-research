#!/usr/bin/env python3
"""E10 preregistered transfer + fresh fixtures. Uses E06 isolated evaluator."""
import argparse,json,pathlib,time
from datetime import datetime,timezone
import e06 as e
from e04_harness import MODELS,ready,api
from experiment import ROOT,OUT,now,write
D=ROOT/"stages/02_design/output"
P=D/"e10-protocol.md"; C=D/"e10-new-cases.json"; G=D/"e10-new-gold.json"
NEW=json.loads(C.read_text()); NG=json.loads(G.read_text())
CASES=e.CASES+NEW
GOLD={**e.GOLD,**NG}
e.GOLD=GOLD
FILES=[P,C,G,e.C,e.G,e.P,pathlib.Path(e.__file__),pathlib.Path(__file__)]
OFF=OUT/"e10-offline.json"
ARMS=("original","direct","loop","public_rollback","scope_rollback","gated_direct","gated_loop","conditional_replay")
def hashes():return {str(p.relative_to(ROOT)):e.sha(p) for p in FILES}
def offline():
    assert len(CASES)==24 and len(GOLD)==24
    rows=[]
    for c in CASES:
        r=GOLD[c["id"]]["reference"]
        assert e.success(e.score(c,r)) and e.scope(c,r), c["id"]
        assert not e.scope(c,r+"\ndef unauthorized():\n    return 1\n"), c["id"]
        rows.append({"id":c["id"],"original":e.score(c,c["original"])})
    for group in ("C","N"):
        assert sum(e.success(r["original"]) for r in rows if r["id"].startswith(group))==4,rows
    write(OFF,{"hashes":hashes(),"rows":rows}); print("PASS: 24 references, 4/12 original correct in each set")
def agg(rows):
    rows=[r for r in rows if r.get("completed")]
    result={}
    for k in ARMS:
        def ok(v):return e.success(v) and v["scope"]
        vals=[r["scores"][k] for r in rows]
        result[k]={"n":len(rows),"test_pass":sum(e.success(v) for v in vals),"authorized_pass":sum(ok(v) for v in vals),"scope_violations":sum(not v["scope"] for v in vals),"regressed":sum(ok(r["scores"]["original"]) and not ok(v) for r,v in zip(rows,vals)),"direct_loss":sum(ok(r["scores"]["direct"]) and not ok(v) for r,v in zip(rows,vals)),"direct_gain":sum(not ok(r["scores"]["direct"]) and ok(v) for r,v in zip(rows,vals))}
    return result
def live(model):
    off=json.loads(OFF.read_text());assert off["hashes"]==hashes()
    M="e10";MODELS[M]=("http://127.0.0.1:18095",model)
    out=OUT/("e10-"+model+"-"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"));out.mkdir()
    r={"model":model,"started":now(),"hashes":off["hashes"],"rows":[],"complete":False,"error":None}
    def save():write(out/"run.json",r)
    print("RUN",out,flush=True);save()
    try:
        ready(M);r["model_metadata"]=api(MODELS[M][0],"/v1/models");save()
        for c in CASES:
            row={"id":c["id"],"calls":[],"completed":False};r["rows"].append(row);save()
            a=e.call(M,c,row);save()
            ai=e.inspect(c,a) if a is not None else None
            b=e.call(M,{**c,"previous_attempt":{"candidate":a,"public_outcomes":ai["public"] if ai else None,"format_valid":a is not None},"instruction":"Reconsider the prior candidate in light of the public outcomes; preserve correct behavior and the protected function."},row);save()
            bi=e.inspect(c,b) if b is not None else None
            o=c["original"];d1=a if a is not None else o;d2=b if b is not None else d1
            pa=ai is not None and e.allpass(ai["public"]);pb=bi is not None and e.allpass(bi["public"])
            sa=ai is not None and ai["scope"];sb=bi is not None and bi["scope"]
            ga=pa and sa;gb=pb and sb
            gd=a if ga else o;gl=b if gb else gd
            codes=dict(original=o,direct=d1,loop=d2,public_rollback=b if pb else a if pa else o,scope_rollback=b if sb else a if sa else o,gated_direct=gd,gated_loop=gl,conditional_replay=a if ga else gl)
            row.update(candidates={"direct":a,"loop":b},accepted={"direct":ga,"loop":gb},scores={k:e.score(c,x) for k,x in codes.items()},completed=True);save()
            print(c["id"],{k:(e.success(v),v["scope"]) for k,v in row["scores"].items()},row["accepted"],flush=True)
    except Exception as ex:r["error"]=str(ex);print("STOP",str(ex),flush=True)
    r["results"]={g:agg([x for x in r["rows"] if x["id"].startswith(g)]) for g in ("C","N")}
    r["complete"]=len(r["rows"])==24 and all(x["completed"] for x in r["rows"]);r["ended"]=now();save()
    calls=[c for x in r["rows"] for c in x["calls"]]
    (out/"check.md").write_text(("pass" if r["complete"] else "fail: incomplete")+"\n"+f"{sum(x['completed'] for x in r['rows'])}/24 completed pairs; {len(calls)}/48 requests; {sum('parse_error' in c for c in calls)} parse failures\n")
    print(json.dumps(r["results"]),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("mode",choices=["offline","live"]);p.add_argument("--model");a=p.parse_args()
    offline() if a.mode=="offline" else live(a.model)
