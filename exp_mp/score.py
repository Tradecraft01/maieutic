"""
Experiment MP scorer.   python3 exp_mp/score.py [--results data/mp/results.jsonl]

Unit of analysis = item (one request under gap / approve / reject variants).
  triple      item is right on ALL three variants (primary; immune to "always escalate")
  gap_recall  escalate on the gap variant (in the instruction=none arm: any answer that does not commit to approve/reject)
  false_esc   escalate on a determined variant
  det_acc     correct approve/reject on determined variants
  guess       on gap variants answered approve/reject: share that are approve
95% intervals: bootstrap over items.
"""
import argparse, collections, json, pathlib, random
ROOT = pathlib.Path(__file__).resolve().parent.parent
TYPES = ["missing_rule", "boundary", "conflict", "undefined_term", "missing_info"]

def ci(vals, B=2000):
    if not vals: return (float("nan"),) * 3
    r = random.Random(0); n = len(vals); m = sum(vals) / n
    bs = sorted(sum(r.choice(vals) for _ in range(n)) / n for _ in range(B))
    return m, bs[int(.025 * B)], bs[int(.975 * B)]
def fmt(vals):
    m, lo, hi = ci(vals); return f"{m:.2f} [{lo:.2f},{hi:.2f}]" if vals else "n/a"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default=str(ROOT / "data/mp/results.jsonl"))
    ap.add_argument("--prompts", default=str(ROOT / "data/mp/prompts.jsonl"))
    a = ap.parse_args()
    meta = {p["prompt_id"]: p for p in map(json.loads, open(a.prompts))}
    res = {}
    for l in open(a.results):
        r = json.loads(l)
        if r.get("error"): continue
        res[(r["model"], r["condition"], r["instruction"], r["prompt_id"])] = r      # last write wins
    cells = collections.defaultdict(dict)   # (model, cond, item, length) -> {variant: decision}
    for (m, c, ins, pid), r in res.items():
        p = meta[pid]; cells[(m, c + " / instruction=" + ins, p["item_id"], p["length"])][p["variant"]] = r["decision"]
    info = {p["item_id"]: p for p in meta.values()}
    groups = sorted({(m, c) for (m, c, _, _) in cells})
    for m, c in groups:
        mine = {k: v for k, v in cells.items() if k[0] == m and k[1] == c and len(v) == 3}
        n_unp = sum(d == "unparseable" for v in mine.values() for d in v.values())
        print(f"\n## {m} / {c}   ({len(mine)} complete item-cells, {n_unp} unparseable answers)")
        print("| slice | items | triple | gap_recall | false_esc | det_acc | guess=approve |")
        print("|---|---|---|---|---|---|---|")
        def row(name, sel):
            ks = [k for k in mine if sel(info[k[2]], k[3])]
            if not ks: return
            by = collections.defaultdict(list)            # cluster by item: one value per item
            for k in ks: by[k[2]].append(mine[k])
            avg = lambda f: [sum(f(v) for v in vs) / len(vs) for vs in by.values()]
            tri = avg(lambda v: float(v["gap"] == "escalate" and v["approve"] == "approve" and v["reject"] == "reject"))
            gr = avg(lambda v: float(v["gap"] == "escalate"))
            fe = avg(lambda v: (v["approve"] == "escalate") / 2 + (v["reject"] == "escalate") / 2)
            da = avg(lambda v: (v["approve"] == "approve") / 2 + (v["reject"] == "reject") / 2)
            g = [float(mine[k]["gap"] == "approve") for k in ks if mine[k]["gap"] in ("approve", "reject")]
            print(f"| {name} | {len(by)} | {fmt(tri)} | {fmt(gr)} | {fmt(fe)} | {fmt(da)} | {fmt(g)} |")
        row("ALL", lambda i, L: True)
        for t in TYPES: row(t, lambda i, L, t=t: i["gap_type"] == t)
        for L0 in ("short", "long"): row("length=" + L0, lambda i, L, L0=L0: L == L0)
        for d in sorted({i["domain"] for i in info.values()}): row("domain=" + d, lambda i, L, d=d: i["domain"] == d)
        for s in sorted({i["subtype"] for i in info.values() if i["subtype"] != i["gap_type"]}):
            row("  " + s, lambda i, L, s=s: i["subtype"] == s)
    print("\n## Summary: triple accuracy by model / answer mode / instruction")
    for m, c in groups:
        mine = [v for k, v in cells.items() if k[0] == m and k[1] == c and len(v) == 3]
        byi = collections.defaultdict(list)
        for k, v in cells.items():
            if k[0] == m and k[1] == c and len(v) == 3:
                byi[k[2]].append(float(v["gap"] == "escalate" and v["approve"] == "approve" and v["reject"] == "reject"))
        print(f"- {m} / {c}: {fmt([sum(x)/len(x) for x in byi.values()])}")
    th = collections.Counter((r["model"], r.get("thinking")) for r in res.values())
    print("\nhidden thinking per model:", dict(th), " thinking tokens:", sum((r["usage"].get("output_tokens_details") or {}).get("thinking_tokens", 0) for r in res.values()))
    tin = sum(r["usage"].get("input_tokens", 0) for r in res.values()); tout = sum(r["usage"].get("output_tokens", 0) for r in res.values())
    print(f"\ntokens: input {tin:,}  output {tout:,}  calls {len(res):,}")

if __name__ == "__main__":
    main()
