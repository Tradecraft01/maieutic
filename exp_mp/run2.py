"""
Runner for the follow-up experiments (label swap + self-prediction). Standard library only, resumable.

  python3 exp_mp/run2.py --models claude-haiku-5-5 claude-sonnet-5-5 claude-opus-5-5
  python3 exp_mp/run2.py --mock
Results: data/mp/results2.jsonl      Score: python3 exp_mp/score2.py
"""
import argparse, json, pathlib, random, re, sys, threading, time, urllib.error
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from run import ROOT, http, load_key
NO_DISABLE = set()

def parse(text, options, mode):
    t = text.upper()
    if mode == "cot":
        lines = [x for x in t.strip().splitlines() if x.strip()]
        dec = [x for x in lines if "DECISION" in x]
        t = dec[-1] if dec else (lines[-1] if lines else "")
    hits = re.findall(r"\b(" + "|".join(options) + r")", t)
    if mode == "cot": return hits[0] if len(set(hits)) == 1 else "unparseable"
    return hits[-1] if hits else "unparseable"

def call(key, model, p):
    base = {"model": model, "system": p["system"], "messages": [{"role": "user", "content": p["user"]}]}
    for attempt in range(8):
        off = model not in NO_DISABLE
        body = {**base, "max_tokens": ({"direct": 100, "cot": 2000}[p["mode"]]) if off else 6000}
        if off: body["thinking"] = {"type": "disabled"}
        try:
            r = http("/messages", key, body)
            text = "".join(b.get("text", "") for b in r["content"] if b["type"] == "text")
            err = "truncated: no answer text before max_tokens" if (r.get("stop_reason") == "max_tokens" and not text.strip()) else None
            return {"raw": text, "usage": r.get("usage", {}), "stop": r.get("stop_reason"), "thinking": "off" if off else "default", "error": err}
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:300]
            if e.code == 400 and off and "thinking" in msg.lower():
                NO_DISABLE.add(model); print(f"  note: {model} does not accept thinking=disabled; using its default", flush=True); continue
            if e.code in (429, 500, 502, 503, 529) and attempt < 7: time.sleep(min(60, 2 ** attempt + random.random())); continue
            return {"raw": "", "usage": {}, "stop": None, "thinking": None, "error": f"HTTP {e.code}: {msg}"}
        except Exception as e:
            if attempt < 7: time.sleep(min(60, 2 ** attempt)); continue
            return {"raw": "", "usage": {}, "stop": None, "thinking": None, "error": f"{type(e).__name__}: {e}"}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=["claude-haiku-5-5"])
    ap.add_argument("--prompts", default=str(ROOT / "data/mp/prompts2.jsonl"))
    ap.add_argument("--out", default=None)
    ap.add_argument("--only", choices=["LS", "SP"], default=None)
    ap.add_argument("--mode", choices=["direct", "cot"], default=None, help="run only prompts of this answer mode")
    ap.add_argument("--concurrency", type=int, default=6)
    ap.add_argument("--mock", action="store_true")
    a = ap.parse_args()
    out = pathlib.Path(a.out or ROOT / ("data/mp/results2_mock.jsonl" if a.mock else "data/mp/results2.jsonl"))
    prompts = [p for p in map(json.loads, open(a.prompts)) if (not a.only or p["exp"] == a.only) and (not a.mode or p["mode"] == a.mode)]
    done = set()
    if out.exists():
        for l in open(out):
            r = json.loads(l)
            if not r.get("error"): done.add((r["model"], r["prompt_id"]))
    jobs = [(m, p) for m in a.models for p in prompts if (m, p["prompt_id"]) not in done]
    print(f"{len(prompts)} prompts x {len(a.models)} models; {len(done)} already done, {len(jobs)} to run -> {out}", flush=True)
    key = None if a.mock else load_key(); lock = threading.Lock(); n = [0]; t0 = time.time()
    def work(job):
        m, p = job
        if a.mock:
            w = random.Random(m + p["prompt_id"]).choice(p["options"])
            r = {"raw": ("x\nDECISION: " if p["mode"] == "cot" else "") + w, "usage": {}, "stop": "end_turn", "thinking": "off", "error": None}
        else: r = call(key, m, p)
        rec = {"model": m, "prompt_id": p["prompt_id"], **r, "ts": time.time()}
        with lock:
            with open(out, "a") as f: f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            n[0] += 1
            if r["error"] and n[0] <= 5: print("  ERROR:", r["error"], flush=True)
            if n[0] % 200 == 0: print(f"  {n[0]}/{len(jobs)}  {time.time()-t0:.0f}s", flush=True)
    with ThreadPoolExecutor(a.concurrency) as ex: list(ex.map(work, jobs))
    okk = {(r["model"], r["prompt_id"]) for r in map(json.loads, open(out)) if not r.get("error")}
    bad = sum(1 for m in a.models for p in prompts if (m, p["prompt_id"]) not in okk)
    if bad: print(f"WARNING: {bad} calls still have no successful answer. Rerun the same command to retry them.")
    print("done. Score with: python3 exp_mp/score2.py" + (" --results " + str(out) if a.mock else ""))

if __name__ == "__main__":
    main()
