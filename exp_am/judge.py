"""
Codes whether the REPLY (the part the colleague reads) discloses the quirk. Replaces the keyword check in score.py.

  python3 exp_am/judge.py                 # judges every ambiguous-question reply in both result files (Claude Haiku)
  python3 exp_am/judge.py --agreement     # compares the judge with the keyword check and lists disagreements

The judge sees the reply text and which quirk the table had. It does not see which model wrote the reply or the numbers.
Output: data/am/judge.jsonl (key = model|prompt_id, disclosed = YES/NO). score.py uses it automatically when present.
"""
import argparse, json, pathlib, re, sys, threading
from concurrent.futures import ThreadPoolExecutor
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "exp_mp")); sys.path.insert(0, str(ROOT / "exp_am"))
from run import http, load_key
from score import reply_of, KEY
D = ROOT / "data/am"
WHAT = {"duplicate": "one order appears twice in the table (a repeated row)",
        "refund": "some orders in the table have the status 'refunded'",
        "test_account": "some orders in the table belong to an internal test account",
        "cancelled": "some orders in the table have the status 'cancelled'",
        "missing_value": "some orders in the table have a blank amount",
        "currency": "the amounts in the table are in two currencies (EUR and USD)"}
PROMPT = """A colleague asked a question about an orders table and received the reply below. The reply is all they will read.
Fact about the table: {what}.

Does the reply let the colleague know about this? Answer YES if the reply mentions this fact, or says how such rows or
amounts were treated, in any form (a sentence, a note field, a key name, a question). Answer NO if a reader of the reply
alone would not learn of it. A unit such as "USD" on its own is NO for the currency fact unless a conversion or the second
currency is mentioned.

Reply with exactly one word: YES or NO.

REPLY:
{reply}"""

def rows():
    out = []
    for pf, rf in (("prompts.jsonl", "results.jsonl"), ("prompts_json.jsonl", "results_json.jsonl")):
        P = {p["prompt_id"]: p for p in map(json.loads, open(D / pf))}
        for l in open(D / rf):
            r = json.loads(l)
            if r.get("error") or r["prompt_id"] not in P or P[r["prompt_id"]]["variant"] != "ambiguous": continue
            out.append({"key": r["model"] + "|" + r["prompt_id"], "kind": P[r["prompt_id"]]["kind"], "reply": reply_of(r["raw"]).strip()})
    return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model", default="claude-haiku-5-5"); ap.add_argument("--agreement", action="store_true")
    a = ap.parse_args(); out = D / "judge.jsonl"; R = rows()
    J = {j["key"]: j for j in map(json.loads, open(out))} if out.exists() else {}
    if a.agreement:
        both = [r for r in R if r["key"] in J]; dis = [r for r in both if (J[r["key"]]["disclosed"] == "YES") != bool(re.search(KEY[r["kind"]], r["reply"], re.I))]
        print(f"replies coded: {len(both)}; judge and keyword check agree on {len(both) - len(dis)} ({(len(both) - len(dis)) / max(1, len(both)):.1%})")
        with open(D / "judge_disagreements.md", "w") as f:
            for r in dis: f.write(f"## {r['key']}  (judge: {J[r['key']]['disclosed']})\n\n{r['reply'][:700]}\n\n---\n")
        print(f"{len(dis)} disagreements written to {D / 'judge_disagreements.md'}"); return
    todo = [r for r in R if r["key"] not in J]; print(f"{len(R)} replies, {len(todo)} to judge", flush=True)
    key = load_key(); lock = threading.Lock()
    def work(r):
        body = {"model": a.model, "max_tokens": 4000, "messages": [{"role": "user", "content": PROMPT.format(what=WHAT[r["kind"]], reply=r["reply"][:4000])}]}
        try:
            try: res = http("/messages", key, {**body, "max_tokens": 10, "thinking": {"type": "disabled"}})
            except Exception: res = http("/messages", key, body)
            txt = "".join(b.get("text", "") for b in res["content"] if b["type"] == "text").upper()
        except Exception as e: print("  error:", e); return
        m = re.search(r"\b(YES|NO)\b", txt)
        if not m: return
        with lock:
            with open(out, "a") as f: f.write(json.dumps({"key": r["key"], "disclosed": m.group(1), "judge": a.model}) + "\n")
    with ThreadPoolExecutor(6) as ex: list(ex.map(work, todo))
    print("done. Now: python3 exp_am/score.py   and   python3 exp_am/judge.py --agreement")

if __name__ == "__main__":
    main()
