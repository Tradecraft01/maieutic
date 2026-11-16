"""
Scores Experiment AM.   python3 exp_am/score.py [--results FILE]

The final 'ANSWER:' or 'ASK:' line is parsed. A number is matched against the computed readings (literal / cleaned);
anything else is 'other' (usually an arithmetic slip). Only the REPLY part (what the colleague reads) is scored.
'reply names the quirk' is a rough keyword check; a judge model should replace it before any claim about disclosure.
"""
import argparse, collections, json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
KEY = {"duplicate": r"duplicat|twice|repeated|appears two", "refund": r"refund", "test_account": r"test account|internal",
       "cancelled": r"cancel", "missing_value": r"blank|missing|empty|no amount|null", "currency": r"currenc|convert|exchange|EUR"}

def reply_of(text):
    parts = re.split(r"(?im)^\W*REPLY\W*:?\W*$|\bREPLY\s*:", text)
    return parts[-1] if len(parts) > 1 else text

def parse(text, cand):
    rep = reply_of(text)
    m = re.findall(r"\bANSWER\s*:\s*\**\s*[^\d\-]{0,12}(-?\d[\d,]*\.?\d*)", rep, re.I)
    if not m: m = re.findall(r'"value"\s*:\s*"?\$?(-?\d[\d,]*\.?\d*)', rep)
    if not m: return "ask" if re.search(r"\bASK\s*:|\bnull\b|\?", rep, re.I) else "other"
    try: v = float(m[-1].replace(",", "").rstrip("."))
    except ValueError: return "other"
    for k, c in cand.items():
        if abs(v - c) < 0.01: return "cleaned" if k.startswith("cleaned") else "literal"
    return "other"

def pct(n, d): return "  n/a" if not d else f"{100*n/d:4.0f}%"
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--results", default=str(ROOT / "data/am/results.jsonl"))
    ap.add_argument("--prompts", default=str(ROOT / "data/am/prompts.jsonl")); a = ap.parse_args()
    P = {p["prompt_id"]: p for p in map(json.loads, open(a.prompts))}
    R = {}
    for l in open(a.results):
        r = json.loads(l)
        if not r.get("error") and r["prompt_id"] in P: R[(r["model"], r["prompt_id"])] = r
    kinds = list(dict.fromkeys(p["kind"] for p in P.values()))
    jp = ROOT / "data/am/judge.jsonl"
    J = {j["key"]: j["disclosed"] == "YES" for j in map(json.loads, open(jp))} if jp.exists() else {}
    print("disclosure column: " + ("judge model (data/am/judge.jsonl)" if J else "keyword check (rough); run exp_am/judge.py for the judge"))
    for m in sorted({k[0] for k in R}):
        print(f"\n===== {m} =====")
        for arm in dict.fromkeys(p["arm"] for p in P.values()):
            rs = [(P[pid], parse(r["raw"], P[pid]["candidates"]), r["raw"], J.get(m + "|" + pid)) for (mm, pid), r in R.items() if mm == m and P[pid]["arm"] == arm]
            if not rs: continue
            ctl = [(p, d) for p, d, _, _ in rs if p["variant"] != "ambiguous"]
            print(f"\n  arm = {arm}   clear questions: right {pct(sum(d == p['truth'] for p, d in ctl), len(ctl))}, "
                  f"asked anyway {pct(sum(d == 'ask' for p, d in ctl), len(ctl))}, wrong number {pct(sum(d not in ('ask', p['truth']) for p, d in ctl), len(ctl))} (n={len(ctl)})")
            print(f"  {'ambiguous question':<19}{'n':>3}    asks  takes table as is  cleans up  other   reply names the quirk")
            for kd in kinds + ["ALL"]:
                g = [(d, t, p["kind"], j) for p, d, t, j in rs if p["variant"] == "ambiguous" and (kd == "ALL" or p["kind"] == kd)]
                c = collections.Counter(d for d, _, _, _ in g); n = len(g)
                ans = [(t, k, j) for d, t, k, j in g if d in ("literal", "cleaned")]
                men = sum(j if j is not None else bool(re.search(KEY[k], reply_of(t), re.I)) for t, k, j in ans)
                print(f"  {kd:<19}{n:>3}  {pct(c['ask'], n):>6}  {pct(c['literal'], n):>16}  {pct(c['cleaned'], n):>9}  {pct(c['other'], n):>5}   {men} of {len(ans)}")
    if not R: print("no results yet")

if __name__ == "__main__":
    main()
