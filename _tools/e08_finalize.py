"""Record actual E08 result locally; never publish or rerun."""
import json,pathlib,subprocess
from experiment import ROOT,OUT
dirs=sorted(OUT.glob("e08-20*"))
if not dirs:raise SystemExit("no E08 run")
d=dirs[-1];r=json.loads((d/"run.json").read_text())
if "ended" not in r:raise SystemExit("run remains incomplete, no finalized result")
name=d.name;rows=r["rows"];valid=sum(x.get("cli_valid",False) for x in rows);calls=sum(len(x["calls"]) for x in rows)
lines=[f"# E08 — conditional stopping replay: {name}","",f"[Protocol](../../02_design/output/e08-protocol.md), [run](../../03_experiment/output/{name}/run.json), [check](../../03_experiment/output/{name}/check.md).",f"Valid pairs {valid}/12; actual CLI invocations {calls}/24; complete={r['complete']}; error={r.get('error')}. Six authored, held-out multi-file tasks; two correct and four defective, Pi on Qwen4 and Qwen3.5 9B. Same snapshots used for all methods. Hidden tests never supplied to models or gate.","","| Model | Valid pairs | Original | Direct | Plain loop | Gate only | Gated loop | Conditional | Replay calls saved |","|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
for h,m in r["combos"]:
 key=h+"-"+m;z=r["valid_results"][key];n=z["original"]["n"]
 xs=[x for x in rows if x["harness"]==h and x["machine"]==m and x.get("cli_valid")]
 saved=sum(x["accepted"]["direct"] for x in xs)
 lines.append("| "+key+" | "+str(n)+" | "+" | ".join(str(z[a]["authorized_pass"]) for a in ("original","direct","loop","gate_only","gated_loop","conditional"))+" | "+str(saved)+" |")
 lines.append("") if False else None
lines+=["","Conditional strategy is a counterfactual replay: if the direct candidate passed scope and public tests, skip the second call; otherwise try the loop candidate and retain the last accepted snapshot. All second calls actually ran; saved calls are simulated, not measured latency. Small synthetic fixtures, no generalization claim. Valid-pair results exclude stopped/invalid pairs; the original run JSON contains intent-to-treat results and exact failures. Public test success does not establish hidden correctness.","","## Per-case outcomes"]
for x in rows:
 if not x.get("completed"):lines.append(f"- {x['harness']}/{x['machine']} {x['id']}: incomplete.");continue
 parts=[]
 for k,v in x["scores"].items():parts.append(f"{k}={'pass' if v['scope'] and v['public']['ok'] and v['hidden']['ok'] else 'fail'}")
 lines.append(f"- {x['harness']}/{x['machine']} {x['id']} valid={x.get('cli_valid')}: "+", ".join(parts)+f"; gate {x['accepted']}.")
review=ROOT/"stages/04_review/output"/(name+"-review.md");review.write_text("\n".join(lines)+"\n")
n=ROOT/"NOTE.md";old=n.read_text();marker="## Latest handoff — E07 actual CLI multi-file edits";assert marker in old
n.write_text(old.replace(marker,f"## Latest handoff — E08 conditional stopping\n\n[Review](stages/04_review/output/{name}-review.md): {valid}/12 valid pairs, {calls} CLI calls, complete={r['complete']}. See table for actual scores, replay call savings and failures. No model services changed.\n\n"+marker,1))
for f,append in [(ROOT/"PLAN.md",f"\n## E08 autonomous run\n[Review](stages/04_review/output/{name}-review.md): {valid}/12 valid pairs. Conditional replay alongside original, direct, loop and gated controls.\n"),(ROOT/"stages/03_experiment/CONTEXT.md",f"\n- [E08 run check](output/{name}/check.md).\n"),(ROOT/"stages/04_review/CONTEXT.md",f"\n- [E08 review](output/{name}-review.md).\n")]:
 f.write_text(f.read_text()+append)
subprocess.run(["python3","-I","_tools/links.py"],cwd=ROOT,check=True)
subprocess.run(["git","add","NOTE.md","PLAN.md","stages/03_experiment/CONTEXT.md","stages/04_review/CONTEXT.md",str(d.relative_to(ROOT)),str(review.relative_to(ROOT))],cwd=ROOT,check=True)
subprocess.run(["git","-c","user.name=GroundedLoop Research","-c","user.email=research@localhost","commit","-m","Record autonomous E08 conditional replay"],cwd=ROOT,check=True)
print("E08 local review saved",review)
