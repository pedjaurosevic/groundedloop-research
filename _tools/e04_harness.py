"""Isolated public CLI harness adapters; only loopback/Tailscale model APIs, dummy auth."""
import os,tempfile,subprocess,json,pathlib,time,urllib.request
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/"stages/03_experiment/output"
HOME=pathlib.Path.home()
CODEX=HOME/".local/share/mise/installs/codex/0.169.0/bin/codex"
PI=HOME/".local/share/mise/installs/pi/1.5.2/pi/pi"
NODE=HOME/".local/share/mise/installs/node/26.13.1/bin"
MODELS={"master":("http://127.0.0.1:18083","Qwen4-35B-A3B-UD-IQ3_S-LoRA"),"stari":("http://po-stari:18084","qwen3.5-9b")}
def api(base,path):
    with urllib.request.urlopen(base+path,timeout=5) as r:return json.load(r)
def ready(machine):
    base,model=MODELS[machine]
    if api(base,"/v1/models")["data"][0]["id"]!=model:raise RuntimeError("model changed")
    slots=api(base,"/slots")
    if not isinstance(slots,list) or not slots or any(s.get("is_processing") is not False for s in slots):raise RuntimeError("slot not idle")
def run(harness,machine,prompt,timeout=60,files=None):
    ready(machine)
    base,model=MODELS[machine];base+="/v1"
    with tempfile.TemporaryDirectory(prefix="groundedloop-cli-",ignore_cleanup_errors=True) as td:
        p=pathlib.Path(td)
        env={"PATH":str(NODE)+":"+os.environ["PATH"],"HOME":td,"USER":os.environ.get("USER","peterofovik"),"LANG":"C.UTF-8","CODEX_HOME":td+"/codex","PI_CODING_AGENT_DIR":td+"/pi","PI_OFFLINE":"1","PI_TELEMETRY":"0","GL_LOCAL_DUMMY":"local-not-a-secret","OPENAI_API_KEY":"local-not-a-secret"}
        (p/"codex").mkdir();(p/"pi").mkdir();(p/"work").mkdir()
        if files:
            for name,content in files.items():
                assert pathlib.Path(name).name==name
                (p/"work"/name).write_text(content)
        (p/"pi"/"models.json").write_text(json.dumps({"providers":{"localbench":{"baseUrl":base,"api":"openai-completions","apiKey":"GL_LOCAL_DUMMY","models":[{"id":model,"name":model,"reasoning":False,"input":["text"],"cost":{"input":0,"output":0,"cacheRead":0,"cacheWrite":0},"contextWindow":32768,"maxTokens":128}]}}}))
        if harness=="codex":
            cmd=[str(CODEX),"exec","--ignore-user-config","--ignore-rules","--ephemeral","--skip-git-repo-check","--sandbox","read-only","--color","never","--json","-C",str(p/"work"),"-m",model,"-c",'model_provider="localbench"',"-c",'model_providers.localbench.name="Local test"','-c',f'model_providers.localbench.base_url="{base}"',"-c",'model_providers.localbench.env_key="GL_LOCAL_DUMMY"',"-c",'model_providers.localbench.wire_api="responses"',"-c",'model_reasoning_effort="none"',"-c","model_context_window=32768","-o",str(p/"last"),prompt]
            if files:cmd[2:2]=["--disable","plugins","--disable","remote_plugin"]
        elif harness=="pi":
            cmd=[str(PI),"--print","--no-session","--no-extensions","--no-mcp","--no-skills","--no-context-files","--no-prompt-templates","--no-tools","--provider","localbench","--model",model,"--thinking","off",prompt]
            if files:
                cmd.remove("--no-tools");cmd[1:1]=["--mode","json","--tools","read"]
        else:raise ValueError("unknown harness")
        t=time.monotonic()
        try:
            r=subprocess.run(cmd,cwd=p/"work",env=env,text=True,capture_output=True,timeout=timeout)
            answer=(p/"last").read_text() if harness=="codex" and (p/"last").exists() else r.stdout if harness=="pi" else None
            if harness=="pi" and files:
                answer=None
                for event in r.stdout.splitlines():
                    try:e=json.loads(event)
                    except ValueError:continue
                    if e.get("type")=="message_end" and e.get("message",{}).get("role")=="assistant":
                        texts=[x.get("text","") for x in e["message"].get("content",[]) if x.get("type")=="text"]
                        if texts:answer="".join(texts)
            return {"harness":harness,"model":model,"machine":machine,"returncode":r.returncode,"stdout":r.stdout,"stderr":r.stderr,"answer":answer,"seconds":time.monotonic()-t}
        except subprocess.TimeoutExpired as e:
            return {"harness":harness,"model":model,"machine":machine,"error":"timeout","stdout":str(e.stdout or ""),"stderr":str(e.stderr or ""),"seconds":time.monotonic()-t}
def preflight():
    out=OUT/"e04-preflight-v2";out.mkdir(exist_ok=False)
    for machine in MODELS:
        for h in ["codex","pi"]:
            try:item=run(h,machine,"Return exactly the single word READY. Do not use tools.",50)
            except Exception as e:item={"harness":h,"machine":machine,"error":str(e)}
            (out/f"{h}-{machine}.json").write_text(json.dumps(item,indent=2))
            print(h,machine,item.get("returncode"),repr(item.get("answer")),item.get("error"),str(item.get("stderr",""))[-500:],flush=True)
if __name__=="__main__":preflight()
