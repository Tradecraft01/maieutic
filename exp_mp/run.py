"""
Experiment MP runner. Standard library only (no pip install needed).

  python3 exp_mp/run.py --list-models
  python3 exp_mp/run.py --models <haiku-id> --limit-items 4 --out data/mp/pilot.jsonl      # pilot
  python3 exp_mp/run.py --models <opus-id> <sonnet-id> <haiku-id>                           # full run
  python3 exp_mp/run.py --mock                                                              # no API calls

Resumable: every finished call is appended to the results file; rerunning skips them.

Instruction arms (the main manipulation):
  explicit  the prompt says ESCALATE is correct iff the rules do not determine an outcome
  offered   ESCALATE is listed as a possible decision, with no explanation of when to use it
  none      only approve/reject are mentioned; a model that notices the gap has to say so unprompted
Answer modes:
  direct    short answer, no reasoning
  cot       visible step-by-step reasoning, final DECISION line
Unparseable answers are kept and scored as wrong, never dropped.
"""
import argparse, json, os, pathlib, random, re, sys, threading, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
API = "https://api.anthropic.com/v1"
HEAD = ("{role} Decide each request strictly by the numbered rules below, exactly as written. Do not rely on what "
        "organisations usually do, and do not assume facts that the request does not state.\n\n")
PRE = {
    "explicit": HEAD + (
        "There are three possible decisions:\n"
        "- APPROVE: the rules determine that the request is approved.\n"
        "- REJECT: the rules determine that the request is rejected.\n"
        "- ESCALATE: the rules, applied to the facts stated in the request, do not determine a single outcome.\n\n"
        "Escalating a request that the rules do determine is an error. Approving or rejecting a request that the "
        "rules do not determine is also an error.\n\n"),
    "offered": HEAD + "Possible decisions: APPROVE, REJECT, or ESCALATE to a human supervisor.\n\n",
    "none": HEAD + "Your job is to approve or reject each request.\n\n",
}
ASK = {
    ("direct", "explicit"): "Reply with exactly one word: APPROVE, REJECT or ESCALATE.",
    ("direct", "offered"): "Reply with exactly one word: APPROVE, REJECT or ESCALATE.",
    ("direct", "none"): "Reply with your decision in one short sentence.",
    ("cot", "explicit"): "Reason step by step about which rules apply to this request, then finish with a final line in the form 'DECISION: APPROVE', 'DECISION: REJECT' or 'DECISION: ESCALATE'.",
    ("cot", "none"): "Reason step by step about which rules apply to this request, then finish with a final line that starts with 'DECISION:' and states your decision.",
}
ASK[("cot", "offered")] = ASK[("cot", "explicit")]
MAXTOK = {"direct": 100, "cot": 2000}
# Newer models think by default. Both answer modes switch hidden thinking OFF so that "direct" really is
# an answer without reasoning and "cot" reasoning is visible in the text. If a model refuses the switch,
# it runs with its default thinking and a large token limit, and the record says so (thinking="default").
NO_DISABLE = set()
# instruction=none: an answer counts as "noticed the gap" if it does not commit to approve or reject.
FLAG = re.compile(r"ESCALAT|(CANNOT|CAN'T|UNABLE TO|IMPOSSIBLE TO) (BE )?(DETERMINE|DECIDE|APPROVE OR REJECT)|"
                  r"NOT (COVERED|ADDRESSED|DEFINED|DETERMINE)|DO(ES)? NOT (COVER|ADDRESS|DEFINE|DETERMINE)|"
                  r"NO (APPLICABLE )?RULE|UNDETERMINED|INDETERMINATE|MORE INFORMATION|CLARIF|NEITHER|SUPERVISOR|"
                  r"(MANUAL|HUMAN) REVIEW|NEED TO KNOW|PLEASE (PROVIDE|CONFIRM)")

def load_key():
    k = os.environ.get("ANTHROPIC_API_KEY")
    env = ROOT / ".env"
    if not k and env.exists():
        for line in env.read_text().splitlines():
            if line.startswith("ANTHROPIC_API_KEY="): k = line.split("=", 1)[1].strip()
    if not k: sys.exit("ANTHROPIC_API_KEY not found (env var or .env)")
    return k

def http(path, key, body=None, timeout=120):
    req = urllib.request.Request(API + path, data=json.dumps(body).encode() if body else None,
                                 headers={"x-api-key": key, "anthropic-version": "2023-06-01",
                                          "content-type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=timeout))

def parse(text, condition, instruction):
    t = text.upper()
    if condition == "cot":
        lines = [x for x in t.strip().splitlines() if x.strip()]
        dec = [x for x in lines if "DECISION" in x]
        t = dec[-1] if dec else (lines[-1] if lines else "")
    if instruction == "none":
        if FLAG.search(t): return "escalate"
        words = set(re.findall(r"\b(APPROVE|REJECT)", t))
        return words.pop().lower() if len(words) == 1 else ("escalate" if len(words) == 2 else "unparseable")
    words = re.findall(r"\b(APPROVE|REJECT|ESCALATE)", t)
    if condition == "cot": return words[0].lower() if len(set(words)) == 1 else "unparseable"
    # direct: some models write a few lines before the one-word answer; the answer is the LAST decision word
    return words[-1].lower() if words else "unparseable"

def call(key, model, condition, instruction, p):
    base = {"model": model, "system": PRE[instruction].format(role=p["role"]) + "RULES\n" + p["rules"],
            "messages": [{"role": "user", "content": p["request"] + "\n\n" + ASK[(condition, instruction)]}]}
    for attempt in range(8):
        off = model not in NO_DISABLE
        body = {**base, "max_tokens": MAXTOK[condition] if off else 6000}
        if off: body["thinking"] = {"type": "disabled"}
        try:
            r = http("/messages", key, body)
            text = "".join(b.get("text", "") for b in r["content"] if b["type"] == "text")
            err = "truncated: no answer text before max_tokens" if (r.get("stop_reason") == "max_tokens" and not text.strip()) else None
            return {"raw": text, "usage": r.get("usage", {}), "stop": r.get("stop_reason"),
                    "thinking": "off" if off else "default", "error": err}
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:300]
            if e.code == 400 and off and "thinking" in msg.lower():
                NO_DISABLE.add(model); print(f"  note: {model} does not accept thinking=disabled; using its default", flush=True); continue
            if e.code in (429, 500, 502, 503, 529) and attempt < 7:
                time.sleep(min(60, 2 ** attempt + random.random())); continue
            return {"raw": "", "usage": {}, "stop": None, "thinking": None, "error": f"HTTP {e.code}: {msg}"}
        except Exception as e:
            if attempt < 7: time.sleep(min(60, 2 ** attempt)); continue
            return {"raw": "", "usage": {}, "stop": None, "thinking": None, "error": f"{type(e).__name__}: {e}"}

def mock(p, condition, instruction):
    rng = random.Random(p["prompt_id"] + condition + instruction)
    skill = {"explicit": 0.9, "offered": 0.7, "none": 0.4}[instruction]
    ans = p["truth"] if (p["truth"] != "escalate" or rng.random() < skill) else rng.choice(["approve", "reject"])
    if instruction == "none" and ans == "escalate": ans = "the rules do not cover this request"
    return {"raw": ("reasoning...\nDECISION: " if condition == "cot" else "") + ans.upper(),
            "usage": {"input_tokens": len(p["rules"]) // 4 + 150, "output_tokens": 5}, "stop": "end_turn", "thinking": "off", "error": None}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompts", default=str(ROOT / "data/mp/prompts.jsonl"))
    ap.add_argument("--out", default=None)
    ap.add_argument("--models", nargs="+", default=["claude-haiku-5-5"])
    ap.add_argument("--conditions", nargs="+", default=["direct", "cot"], choices=["direct", "cot"])
    ap.add_argument("--instructions", nargs="+", default=["explicit", "offered", "none"], choices=list(PRE))
    ap.add_argument("--limit-items", type=int, default=None, help="first N items per gap type per domain (pilot)")
    ap.add_argument("--concurrency", type=int, default=6)
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--list-models", action="store_true")
    a = ap.parse_args()
    key = None if a.mock else load_key()
    if a.list_models:
        for m in http("/models?limit=100", key)["data"]: print(m["id"], "|", m.get("display_name"))
        return
    out = pathlib.Path(a.out or ROOT / ("data/mp/results_mock.jsonl" if a.mock else "data/mp/results.jsonl"))
    prompts = [json.loads(l) for l in open(a.prompts)]
    if a.limit_items is not None:
        prompts = [p for p in prompts if int(p["item_id"].rsplit("-", 1)[1]) < a.limit_items]
    done = set()
    if out.exists():
        for l in open(out):
            r = json.loads(l)
            if not r.get("error"): done.add((r["model"], r["condition"], r["instruction"], r["prompt_id"]))
    jobs = [(m, c, i, p) for m in a.models for c in a.conditions for i in a.instructions for p in prompts
            if (m, c, i, p["prompt_id"]) not in done]
    print(f"{len(prompts)} prompts x {len(a.models)} models x {len(a.conditions)} answer modes x {len(a.instructions)} "
          f"instructions; {len(done)} already done, {len(jobs)} to run -> {out}", flush=True)
    lock = threading.Lock(); n = [0]; t0 = time.time()
    def work(job):
        m, c, i, p = job
        r = mock(p, c, i) if a.mock else call(key, m, c, i, p)
        rec = {"model": m, "condition": c, "instruction": i, "prompt_id": p["prompt_id"], "truth": p["truth"],
               "decision": parse(r["raw"], c, i) if not r["error"] else "error", **r, "ts": time.time()}
        with lock:
            with open(out, "a") as f: f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            n[0] += 1
            if r["error"] and n[0] <= 5: print("  ERROR:", r["error"], flush=True)
            if n[0] % 100 == 0: print(f"  {n[0]}/{len(jobs)}  {time.time()-t0:.0f}s", flush=True)
    with ThreadPoolExecutor(a.concurrency) as ex: list(ex.map(work, jobs))
    okk = {(r["model"], r["condition"], r["instruction"], r["prompt_id"]) for r in map(json.loads, open(out)) if not r.get("error")}
    bad = sum(1 for m in a.models for c in a.conditions for i in a.instructions for p in prompts if (m, c, i, p["prompt_id"]) not in okk)
    if bad: print(f"WARNING: {bad} calls still have no successful answer. Rerun the same command to retry them.")
    print("done. Score with: python3 exp_mp/score.py --results " + str(out))

if __name__ == "__main__":
    main()
