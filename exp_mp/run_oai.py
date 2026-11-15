"""
Runs a prompts file on OpenAI models. Same output format as run2.py, so score3.py and exp_am/score.py read it unchanged.
Standard library only, resumable. Key: OPENAI_API_KEY in the environment or in .env.

  python3 exp_mp/run_oai.py --list-models
  python3 exp_mp/run_oai.py --prompts data/mp3/prompts3.jsonl --out data/mp3/results3.jsonl --models <model-id> [<model-id> ...]
  python3 exp_mp/run_oai.py --main --models <model-id> ...     # the generated-policy experiment, step-by-step answers, 3 instructions
"""
import argparse, json, os, pathlib, random, sys, threading, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
ROOT = pathlib.Path(__file__).resolve().parent.parent
API = "https://api.openai.com/v1"
OLD_PARAM = set()   # models that want max_tokens instead of max_completion_tokens

def load_key():
    k = os.environ.get("OPENAI_API_KEY"); env = ROOT / ".env"
    if not k and env.exists():
        for line in env.read_text().splitlines():
            if line.startswith("OPENAI_API_KEY="): k = line.split("=", 1)[1].strip().strip('"')
    if not k: sys.exit("OPENAI_API_KEY not found (environment variable or a line OPENAI_API_KEY=... in .env)")
    return k

def http(path, key, body=None, timeout=300):
    req = urllib.request.Request(API + path, data=json.dumps(body).encode() if body else None,
                                 headers={"Authorization": "Bearer " + key, "content-type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=timeout))

def text_of(system): return system if isinstance(system, str) else "".join(b.get("text", "") for b in system)

def call(key, model, p):
    msgs = [{"role": "system", "content": text_of(p["system"])}, {"role": "user", "content": p["user"]}]
    for attempt in range(8):
        body = {"model": model, "messages": msgs, ("max_tokens" if model in OLD_PARAM else "max_completion_tokens"): 8000}
        try:
            r = http("/chat/completions", key, body); ch = r["choices"][0]; text = ch["message"].get("content") or ""
            err = "no answer text (finish_reason=%s)" % ch.get("finish_reason") if not text.strip() else None
            return {"raw": text, "usage": r.get("usage", {}), "stop": ch.get("finish_reason"), "thinking": "provider default", "error": err}
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:300]
            if e.code == 400 and "max_completion_tokens" in msg and model not in OLD_PARAM: OLD_PARAM.add(model); continue
            if e.code in (429, 500, 502, 503) and attempt < 7: time.sleep(min(60, 2 ** attempt + random.random())); continue
            return {"raw": "", "usage": {}, "stop": None, "thinking": None, "error": f"HTTP {e.code}: {msg}"}
        except Exception as e:
            if attempt < 7: time.sleep(min(60, 2 ** attempt)); continue
            return {"raw": "", "usage": {}, "stop": None, "thinking": None, "error": f"{type(e).__name__}: {e}"}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+"); ap.add_argument("--prompts"); ap.add_argument("--out")
    ap.add_argument("--concurrency", type=int, default=4); ap.add_argument("--list-models", action="store_true")
    ap.add_argument("--limit", type=int, default=None, help="only the first N prompts (for a quick test)")
    ap.add_argument("--main", action="store_true", help="run data/mp/prompts.jsonl (Experiment MP) in run.py's format, cot mode")
    a = ap.parse_args(); key = load_key()
    if a.list_models:
        for m in sorted(x["id"] for x in http("/models", key)["data"]): print(m)
        return
    if a.main:
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
        from run import PRE, ASK, parse as parse_main
        a.prompts = a.prompts or str(ROOT / "data/mp/prompts.jsonl"); a.out = a.out or str(ROOT / "data/mp/results.jsonl")
        prompts = []
        for q in map(json.loads, open(a.prompts)):
            for ins in ("explicit", "offered", "none"):
                prompts.append({"prompt_id": q["prompt_id"], "instruction": ins, "truth": q["truth"],
                                "system": PRE[ins].format(role=q["role"]) + "RULES\n" + q["rules"],
                                "user": q["request"] + "\n\n" + ASK[("cot", ins)]})
        prompts = prompts[: a.limit]
    else:
        if not (a.models and a.prompts and a.out): sys.exit("need --models, --prompts and --out")
        prompts = [json.loads(l) for l in open(a.prompts)][: a.limit]
    kid = (lambda p: (p["instruction"], p["prompt_id"])) if a.main else (lambda p: p["prompt_id"])
    rid = (lambda r: (r.get("instruction"), r["prompt_id"])) if a.main else (lambda r: r["prompt_id"])
    out = pathlib.Path(a.out); done = set()
    if out.exists():
        for l in open(out):
            r = json.loads(l)
            if not r.get("error") and (not a.main or r.get("condition") == "cot"): done.add((r["model"], rid(r)))
    jobs = [(m, p) for m in a.models for p in prompts if (m, kid(p)) not in done]
    print(f"{len(prompts)} prompts x {len(a.models)} models; {len(jobs)} to run -> {out}", flush=True)
    lock = threading.Lock(); n = [0]; t0 = time.time()
    def work(job):
        m, p = job; r = call(key, m, p)
        with lock:
            extra = {"condition": "cot", "instruction": p["instruction"], "truth": p["truth"],
                     "decision": parse_main(r["raw"], "cot", p["instruction"]) if not r["error"] else "error"} if a.main else {}
            with open(out, "a") as f: f.write(json.dumps({"model": m, "prompt_id": p["prompt_id"], **extra, **r, "ts": time.time()}, ensure_ascii=False) + "\n")
            n[0] += 1
            if r["error"] and n[0] <= 5: print("  ERROR:", r["error"], flush=True)
            if n[0] % 100 == 0: print(f"  {n[0]}/{len(jobs)}  {time.time()-t0:.0f}s", flush=True)
    with ThreadPoolExecutor(a.concurrency) as ex: list(ex.map(work, jobs))
    ok = {(r["model"], rid(r)) for r in map(json.loads, open(out)) if not r.get("error") and (not a.main or r.get("condition") == "cot")}
    bad = sum(1 for m in a.models for p in prompts if (m, kid(p)) not in ok)
    print(f"WARNING: {bad} calls still have no successful answer. Rerun the same command to retry them." if bad else "done.")

if __name__ == "__main__":
    main()
