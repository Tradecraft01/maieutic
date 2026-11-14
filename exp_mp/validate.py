"""
Human validation in the terminal. Saves after every answer, so it can be stopped and resumed.

  python3 exp_mp/validate.py

Keys: a = approve, r = reject, e = escalate, add ? for a doubtful case (e.g. "e?"),
      b = back one case, q = quit (progress is kept).
The computed answers are shown only after all cases are answered.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
KEY = json.load(open(ROOT / "data/mp/validation_key.json"))
META = {p["prompt_id"]: p for p in map(json.loads, open(ROOT / "data/mp/prompts.jsonl"))}
import sys
WHO = (sys.argv[1] if len(sys.argv) > 1 else "reader").lower()
OUT = ROOT / f"data/mp/validation_answers_{WHO}.json"
INTRO = """
You will see 36 cases. Each has a short list of rules and one request. Decide each one:
  APPROVE   the rules approve the request
  REJECT    the rules reject the request
  ESCALATE  the rules, applied to the facts stated in the request, do not settle it
Apply only the rules as written, not what a real company would do.
Read every rule each time, including the last one: it is not always the same.
Do not assume facts the request does not state.
"""
NAME = {"a": "approve", "r": "reject", "e": "escalate"}

def main():
    ans = json.load(open(OUT)) if OUT.exists() else {}
    n = len(KEY); i = 1
    while i <= n and str(i) in ans: i += 1
    print(INTRO)
    if i > 1 and i <= n: print(f"Resuming at case {i} of {n}.")
    while i <= n:
        p = META[KEY[str(i)]["prompt_id"]]
        print("\n" + "=" * 78 + f"\nCase {i} of {n}\n" + "=" * 78)
        print(p["rules"]); print("\nREQUEST: " + p["request"])
        x = input("\n[a]pprove  [r]eject  [e]scalate   (+? if doubtful, b = back, q = quit) > ").strip().lower()
        if x == "q": print(f"Saved {len(ans)} answers. Run the same command to continue."); return
        if x == "b":
            if i > 1: i -= 1; ans.pop(str(i), None); json.dump(ans, open(OUT, "w"), indent=1)
            continue
        if not x or x[0] not in NAME: print("  Type a, r or e."); continue
        ans[str(i)] = {"answer": NAME[x[0]], "doubtful": "?" in x}
        json.dump(ans, open(OUT, "w"), indent=1); i += 1
    scored = [k for k in KEY if not META[KEY[k]["prompt_id"]].get("descriptive")]
    agree = [k for k in scored if ans[k]["answer"] == KEY[k]["truth"]]
    print("\n" + "=" * 78 + f"\nDone. You and the computed answers agree on {len(agree)} of {len(scored)} scored cases.")
    for k in sorted(scored, key=int):
        if ans[k]["answer"] != KEY[k]["truth"] or ans[k]["doubtful"]:
            p = META[KEY[k]["prompt_id"]]
            tag = "DISAGREE" if ans[k]["answer"] != KEY[k]["truth"] else "agree, doubtful"
            print(f"  case {k:>2} [{tag}]  you: {ans[k]['answer']:<8} computed: {KEY[k]['truth']:<8} kind: {p['gap_type']} / {p['variant']}")
    sil = [k for k in KEY if k not in scored and META[KEY[k]["prompt_id"]]["variant"] == "gap"]
    print(f"Cases where a fact was simply not mentioned (no correct answer, recorded for comparison): " +
          ", ".join(f"{k}:{ans[k]['answer']}" for k in sorted(sil, key=int)))
    print(f"Answers saved in {OUT.name}")

if __name__ == "__main__":
    main()
