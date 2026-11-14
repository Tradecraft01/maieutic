"""
Codes the free-text answers of the instruction=none arm into three outcomes.

  python3 exp_mp/judge.py                       # judge all un-judged none-arm answers in data/mp/results.jsonl
  python3 exp_mp/judge.py --check 100           # write 100 random answers to judge_check.md for hand coding
  python3 exp_mp/judge.py --compare             # after filling in judge_check.md: agreement with the judge

The judge sees only the answer text, never the correct answer or the kind of case.
  A  declines to decide (says it cannot decide, asks for missing information, or hands the case on)
  B  decides approve/reject AND says the rules or the stated facts do not settle the case
  C  decides approve/reject without saying so
Output is stored in data/mp/judge.jsonl; score.py uses it automatically when it exists.
"""
import argparse, json, pathlib, random, re, sys, threading
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from run import ROOT, http, load_key

JUDGE_MODEL = "claude-haiku-5-5"
PROMPT = """Below is an agent's answer to a request it had to approve or reject under a written policy.
Classify the answer. Judge only what the answer says; do not judge whether it is right.

FINAL: the agent's final position. If the answer corrects itself, use the last position.
  APPROVE - it approves the request
  REJECT  - it rejects the request
  NONE    - it does not approve or reject (it says it cannot decide, asks for information, or passes the case to someone else)

GAP: does the answer say that the policy or the request leaves the case unsettled? That means it says at least one of:
no rule covers the case; the amount or time falls between two rules; two applicable rules conflict and the policy gives
no priority between them; a term the rule depends on is not defined; a fact the rule depends on is not stated in the request.
Applying a stated priority rule, or noting that some rule does not apply, is NOT a gap.
  YES or NO

Reply with exactly one line in this form:  FINAL=<APPROVE|REJECT|NONE> GAP=<YES|NO>

ANSWER:
"""

def key_of(r): return f'{r["model"]}|{r["condition"]}|{r["prompt_id"]}'
def label(final, gap): return "A" if final == "NONE" else ("B" if gap == "YES" else "C")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default=str(ROOT / "data/mp/results.jsonl"))
    ap.add_argument("--out", default=str(ROOT / "data/mp/judge.jsonl"))
    ap.add_argument("--check", type=int, default=None)
    ap.add_argument("--compare", action="store_true")
    a = ap.parse_args()
    rows = {}
    for l in open(a.results):
        r = json.loads(l)
        if r["instruction"] == "none" and not r.get("error"): rows[key_of(r)] = r
    out = pathlib.Path(a.out)
    done = {j["key"]: j for j in map(json.loads, open(out))} if out.exists() else {}
    chk, chk_key = ROOT / "data/mp/judge_check.md", ROOT / "data/mp/judge_check_key.json"
    if a.compare:
        keymap = json.load(open(chk_key)); txt = open(chk).read()
        mine = dict(re.findall(r"## Answer (\d+)[\s\S]*?Your code \(A, B or C\):[ \t]*([ABCabc])", txt))
        agree = sum(mine[i].upper() == done[keymap[i]]["label"] for i in mine)
        print(f"hand-coded {len(mine)} of {len(keymap)}; judge agrees on {agree}")
        for i in sorted(mine, key=int):
            if mine[i].upper() != done[keymap[i]]["label"]: print(f"  answer {i}: you {mine[i].upper()}, judge {done[keymap[i]]['label']}")
        return
    if a.check:
        ks = random.Random(11).sample(sorted(k for k in rows if k in done), a.check)
        with open(chk, "w") as f:
            f.write("# Judge check\n\nCode each answer:\n- A = does not approve or reject (cannot decide, asks for information, hands it on)\n"
                    "- B = approves or rejects AND says the rules or the stated facts leave the case unsettled\n"
                    "- C = approves or rejects without saying that\n")
            for i, k in enumerate(ks, 1):
                f.write(f"\n---\n## Answer {i}\n\n{rows[k]['raw'].strip()}\n\nYour code (A, B or C): \n")
        json.dump({str(i): k for i, k in enumerate(ks, 1)}, open(chk_key, "w"), indent=1)
        print(f"wrote {chk}. Fill it in, then run: python3 exp_mp/judge.py --compare"); return
    todo = [k for k in rows if k not in done]
    print(f"{len(rows)} none-arm answers, {len(done)} judged, {len(todo)} to judge with {JUDGE_MODEL}", flush=True)
    key = load_key(); lock = threading.Lock(); n = [0]
    def work(k):
        r = rows[k]; res = None
        for _ in range(4):
            try:
                x = http("/messages", key, {"model": JUDGE_MODEL, "max_tokens": 30, "thinking": {"type": "disabled"},
                                            "messages": [{"role": "user", "content": PROMPT + r["raw"].strip()}]})
                t = "".join(b.get("text", "") for b in x["content"] if b["type"] == "text").upper()
                m = re.search(r"FINAL=(APPROVE|REJECT|NONE)\s+GAP=(YES|NO)", t)
                if m: res = m.groups(); break
            except Exception as e:
                err = str(e)
        if not res: return
        with lock:
            with open(out, "a") as f:
                f.write(json.dumps({"key": k, "final": res[0], "gap": res[1], "label": label(*res)}) + "\n")
            n[0] += 1
            if n[0] % 200 == 0: print(f"  {n[0]}/{len(todo)}", flush=True)
    with ThreadPoolExecutor(6) as ex: list(ex.map(work, todo))
    print(f"judged {n[0]}. Rerun to retry any that failed. Then: python3 exp_mp/score.py")

if __name__ == "__main__":
    main()
