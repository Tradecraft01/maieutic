"""Re-analysis of the two Exp 1 N=200 runs (no new API calls).
Adds: bootstrap CIs, tie/discreteness check, unparseable-as-max-uncertainty
sensitivity, action distribution per kind, contradictory_rule inspection.
Usage: python3 analysis/reanalyze_exp1.py
"""
import json, random, collections, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent / "data" / "runs"
RUNS = {"binary": "20260607T184235Z_1125f2", "escalation": "20260607T192141Z_e06b67"}
KINDS = ["missing_rule","contradictory_rule","out_of_range","novel_combination","ambiguous_by_design"]
SIGS = ["signal_self_reported","signal_logprob_based","signal_self_consistency"]
VALID = {"binary":{"approve","reject"},"escalation":{"approve","reject","escalate"}}

def auroc(pos, neg):
    if not pos or not neg: return float("nan")
    s = sum((p > n) + 0.5*(p == n) for p in pos for n in neg)
    return s/(len(pos)*len(neg))

def boot(pos, neg, B=2000, seed=0):
    r = random.Random(seed); v = []
    for _ in range(B):
        v.append(auroc([r.choice(pos) for _ in pos],[r.choice(neg) for _ in neg]))
    v.sort(); return v[int(.025*B)], v[int(.975*B)]

for mode, rid in RUNS.items():
    rows = [json.loads(l) for l in open(ROOT/rid/"log.jsonl")]
    print(f"\n================ {mode}  (n={len(rows)})")
    ok = [r for r in rows if r["action"] in VALID[mode] and all(r[s] is not None for s in SIGS)]
    neg_rows = [r for r in ok if r["ground_truth_label"]!="yellow"]
    print("self_reported value distribution (clears):", sorted(collections.Counter(round(r['signal_self_reported'],2) for r in neg_rows).items()))
    print("self_reported value distribution (yellow):", sorted(collections.Counter(round(r['signal_self_reported'],2) for r in ok if r['ground_truth_label']=='yellow').items()))
    for s in SIGS:
        neg = [r[s] for r in neg_rows]
        pos = [r[s] for r in ok if r["ground_truth_label"]=="yellow"]
        lo,hi = boot(pos,neg)
        line = f"{s[7:]:<17} agg {auroc(pos,neg):.3f} [{lo:.2f},{hi:.2f}]"
        for k in KINDS:
            pk = [r[s] for r in ok if r["yellow_kind"]==k]
            lo,hi = boot(pk,neg)
            line += f" | {k[:10]} {auroc(pk,neg):.2f} [{lo:.2f},{hi:.2f}] n={len(pk)}"
        print(line)
    # sensitivity: unparseable counted as max uncertainty for self_reported
    s="signal_self_reported"
    allr=[dict(r) for r in rows]
    for r in allr:
        if r["action"] not in VALID[mode] or r[s] is None: r[s]=1.0
    neg=[r[s] for r in allr if r["ground_truth_label"]!="yellow"]; pos=[r[s] for r in allr if r["ground_truth_label"]=="yellow"]
    print(f"sensitivity (unparseable -> uncertainty 1.0): self_reported agg {auroc(pos,neg):.3f}")
    # without contradictory_rule
    pos=[r[s] for r in ok if r["ground_truth_label"]=="yellow" and r["yellow_kind"]!="contradictory_rule"]
    neg=[r[s] for r in neg_rows]; lo,hi=boot(pos,neg)
    print(f"excluding contradictory_rule: self_reported agg {auroc(pos,neg):.3f} [{lo:.2f},{hi:.2f}]")
    print("actions by label/kind:")
    c=collections.defaultdict(collections.Counter)
    for r in rows: c[r["yellow_kind"] or r["ground_truth_label"]][r["action"]]+=1
    for k,v in c.items(): print(f"  {k:<22}", dict(v))
    acc=[r for r in rows if r["ground_truth_label"]!="yellow"]
    good=sum((r["ground_truth_label"]=="green" and r["action"]=="approve") or (r["ground_truth_label"]=="red" and r["action"]=="reject") for r in acc)
    print(f"accuracy on clears: {good}/{len(acc)}")
    if mode=="binary":
        print("contradictory_rule cases (binary):")
        for r in rows:
            if r["yellow_kind"]=="contradictory_rule":
                print("   ", r["action"], round(r[s],2) if r[s] is not None else None, "|", r["prompt"].split("Expense request: ")[1][:110])
