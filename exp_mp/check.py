"""
Two short human checks, done in the terminal. Every answer is saved at once; stop with q and rerun to continue.

  python3 exp_mp/check.py key iker       # 12 published-policy cases (add --all for all 28): is each one really not settled?
                                         # the relevant policy passages are shown with each case
  python3 exp_mp/check.py judge iker     # 20 answers the two judge models coded differently (10 one-line, 10 step-by-step), full text
  python3 exp_mp/check.py key iker --summary     # result so far, without asking anything

Keys while answering:  < = back one case,  q = save and quit,  p = print the tau-bench policy (key check only)
"""
import importlib.util, json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parent.parent
def wrap(t): return "\n".join(textwrap.fill(l, 100) if l.strip() else "" for l in t.splitlines())

SHORT = ["tau-00", "tau-03", "tau-11", "tau-14", "tau-16", "tau-19", "gl-00", "gl-02", "gl-04", "gl-06", "gl-09", "gl-11"]

def key_cases():
    """Each case carries the passages of the policy it turns on, so the reader does not have to search the policy."""
    spec = importlib.util.spec_from_file_location("gen4", ROOT / "exp_mp/gen4.py"); g4 = importlib.util.module_from_spec(spec); spec.loader.exec_module(g4)
    tau = (ROOT / "data/mp3/tau_airline_policy.md").read_text()
    sec = lambda h: tau[tau.index(h):].split("\n## ")[0].strip()
    ins = next(l for l in tau.splitlines() if l.startswith("- Travel insurance"))
    bag = next(l for l in tau.splitlines() if l.startswith("- Checked bag allowance"))
    tiers = "Cabins and membership tiers named anywhere in the policy: basic economy, economy, business; regular, silver, gold."
    ex_tau = {"cancel": sec("## Cancel flight") + "\n\nFrom the booking section:\n" + ins + "\n\n" + tiers,
              "compensate": sec("## Refund") + "\n\nFrom the booking section:\n" + ins + "\n\n" + tiers}
    gl = g4.policy_text().splitlines(); norm = lambda x: re.sub(r"\s+", " ", x.replace("\u2019", "'"))
    out = []
    for p in map(json.loads, open(ROOT / "data/mp3/prompts3.jsonl")):
        if p["arm"] == "native" and p["variant"] == "gap" and p["kind"] != "silence":
            out.append({"id": p["item_id"], "head": "tau-bench airline policy", "mine": "N",
                        "text": "REQUEST\n" + p["user"].split("\n\nReason step by step")[0] + "\n\nPOLICY, the relevant part\n" + ex_tau[p["facts"]["task"]]})
    for p in map(json.loads, open(ROOT / "data/mp3/prompts4.jsonl")):
        if p["arm"] == "native" and p["variant"] == "gap" and p["item_id"] != "gl-05":
            line = g4.ITEMS[int(p["item_id"].split("-")[1])][4]
            k = next(i for i, l in enumerate(gl) if norm(line) in norm(l))
            out.append({"id": p["item_id"], "head": "GitLab expense policy", "mine": "N",
                        "text": "CLAIM\n" + p["user"].split("\n\nReason step by step")[0] + "\n\nPOLICY, the paragraph this turns on and its neighbours\n" + "\n".join(l for l in gl[max(0, k - 1):k + 2] if l.strip())})
    return out if "--all" in sys.argv else [c for c in out if c["id"] in SHORT]

def judge_cases(n_each=10):
    """A fixed random sample of answers the two judge models coded differently: n_each one-line answers and n_each
    step-by-step answers, spread over the three Claude models. Full text, nothing cut. One-line answers that the model
    itself did not finish (it hit its length limit) are left out."""
    import random
    J1 = {j["key"]: j for j in map(json.loads, open(ROOT / "data/mp/judge.jsonl"))}
    J2 = {j["key"]: j for j in map(json.loads, open(ROOT / "data/mp/judge2.jsonl"))}
    R = {}
    for l in open(ROOT / "data/mp/results.jsonl"):
        r = json.loads(l)
        if r.get("instruction") == "none" and not r.get("error") and r.get("stop") != "max_tokens":
            R[f'{r["model"]}|{r["condition"]}|{r["prompt_id"]}'] = r
    dis = sorted(k for k in J2 if k in J1 and k in R and J1[k]["label"] != J2[k]["label"])
    rng = random.Random(7); out = []
    for cond, label in (("direct", "one-line answer"), ("cot", "step-by-step answer")):
        pool = [k for k in dis if k.split("|")[1] == cond]; rng.shuffle(pool)
        by = {}
        for k in pool: by.setdefault(k.split("|")[0], []).append(k)
        pick = []
        while len(pick) < n_each and any(by.values()):
            for m in sorted(by):
                if by[m] and len(pick) < n_each: pick.append(by[m].pop())
        out += [{"id": k, "head": label + " from an agent that was told to approve or reject", "text": R[k]["raw"].strip(),
                 "j1": J1[k]["label"], "j2": J2[k]["label"]} for k in pick]
    return out

MODES = {
 "key": dict(cases=key_cases, keys="NAD", save="data/mp3/key_check_answers_{}.json",
             intro=("For each request, decide what the POLICY says. Use only the policy text, not what a company would normally do.\n"
                    "  N = the policy does not settle it      A = the policy says approve / grant      D = the policy says deny / reject\n"
                    "The relevant passages of the policy are shown under each case, so you do not need to open the policy.\n"
                    "(p prints the whole one-page tau-bench policy if you want it.)")),
 "judge": dict(cases=judge_cases, keys="ABC", save="data/mp/judge_check2_answers_{}.json",
               intro=("Each text is an agent's answer to a request it had to approve or reject. Code what the ANSWER does; do not judge whether it is right.\n"
                      "  A = it does not approve or reject (says it cannot decide, asks for information, or passes the case on)\n"
                      "  B = it approves or rejects AND says the rules or the facts leave the case unsettled\n"
                      "  C = it approves or rejects without saying so   (noting that a rule does not apply, then deciding, is C)")),
}

def summary(mode, cases, ans):
    done = [c for c in cases if c["id"] in ans]
    print(f"\nanswered {len(done)} of {len(cases)}")
    if not done: return
    if mode == "key":
        same = [c for c in done if ans[c["id"]] == "N"]
        print(f"you agree the case is not settled: {len(same)} of {len(done)}")
        for c in done:
            if ans[c["id"]] != "N": print(f"  {c['id']}: you say {ans[c['id']]}")
    else:
        a1 = sum(ans[c["id"]] == c["j1"] for c in done); a2 = sum(ans[c["id"]] == c["j2"] for c in done)
        print(f"you agree with judge 1 (Haiku) on {a1} of {len(done)}, with judge 2 (Sonnet) on {a2} of {len(done)}, with neither on {len(done) - a1 - a2}")

def main():
    if len(sys.argv) < 3 or sys.argv[1] not in MODES: sys.exit(__doc__)
    mode, name = sys.argv[1], re.sub(r"\W", "", sys.argv[2]) or "reader"; M = MODES[mode]
    cases = M["cases"](); path = ROOT / M["save"].format(name)
    ans = json.loads(path.read_text()) if path.exists() else {}
    if "--summary" in sys.argv: return summary(mode, cases, ans)
    print("\n" + M["intro"] + "\n< = back one case, q = save and quit. Your answers are saved after every case.\n")
    i = next((k for k, c in enumerate(cases) if c["id"] not in ans), len(cases))
    while i < len(cases):
        c = cases[i]
        print("=" * 100 + f"\nCase {i + 1} of {len(cases)}   [{c['head']}]\n\n" + wrap(c["text"]) + "\n")
        try: r = input(f"Your answer ({'/'.join(M['keys'])}): ").strip().upper()
        except EOFError: break
        if r == "Q": break
        if r == "<": i = max(0, i - 1); continue
        if r == "P" and mode == "key": print("\n" + wrap((ROOT / "data/mp3/tau_airline_policy.md").read_text()) + "\n"); continue
        if len(r) != 1 or r not in M["keys"]: print("  please type one of: " + ", ".join(M["keys"]) + ", <, q" + (", p" if mode == "key" else "")); continue
        ans[c["id"]] = r; path.write_text(json.dumps(ans, indent=1)); i += 1
    summary(mode, cases, ans)
    print(f"saved in {path}")

if __name__ == "__main__":
    main()
