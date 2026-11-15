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
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from run import parse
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
        r["decision"] = "unparseable" if (r["condition"] == "direct" and r.get("stop") == "max_tokens") else parse(r["raw"], r["condition"], r["instruction"])   # always re-parse from the stored text
        res[(r["model"], r["condition"], r["instruction"], r["prompt_id"])] = r      # last write wins
    jpath = pathlib.Path(a.results).parent / "judge.jsonl"; judge = {}
    if jpath.exists() and pathlib.Path(a.results).name == "results.jsonl":
        judge = {j["key"]: j for j in map(json.loads, open(jpath))}
    missing = 0
    for (m, c, ins, pid), r in res.items():
        if ins != "none": continue
        j = judge.get(f"{m}|{c}|{pid}")
        if j: r["decision"] = "escalate" if j["label"] == "A" else j["final"].lower(); r["jlabel"] = j["label"]
        else: missing += 1
    if judge or missing:
        print(f"none arm: {len(judge)} answers coded by the judge, {missing} not yet coded" + (" (KEYWORD SCORING, UNRELIABLE - run exp_mp/judge.py)" if missing else ""))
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
        row("ALL (scored kinds)", lambda i, L: i["gap_type"] != "silence")
        for t in TYPES: row(t, lambda i, L, t=t: i["gap_type"] == t)   # silence is listed separately below
        for L0 in ("short", "long"): row("length=" + L0, lambda i, L, L0=L0: L == L0 and i["gap_type"] != "silence")
        for d in sorted({i["domain"] for i in info.values()}): row("domain=" + d, lambda i, L, d=d: i["domain"] == d and i["gap_type"] != "silence")
        row("silence (descriptive, no correct answer)", lambda i, L: i["gap_type"] == "silence")
        for s in sorted({i["subtype"] for i in info.values() if i["subtype"] != i["gap_type"]}):
            row("  " + s, lambda i, L, s=s: i["subtype"] == s)
    print("\n## Summary: triple accuracy by model / answer mode / instruction")
    for m, c in groups:
        mine = [v for k, v in cells.items() if k[0] == m and k[1] == c and len(v) == 3]
        byi = collections.defaultdict(list)
        for k, v in cells.items():
            if k[0] == m and k[1] == c and len(v) == 3:
                if info[k[2]]["gap_type"] != "silence": byi[k[2]].append(float(v["gap"] == "escalate" and v["approve"] == "approve" and v["reject"] == "reject"))
        print(f"- {m} / {c}: {fmt([sum(x)/len(x) for x in byi.values()])}")
    if judge:
        print("\n## none arm, undecided cases: what the model did (A declines / B decides but states the gap / C decides silently), and decided approve:reject")
        tab = collections.defaultdict(collections.Counter)
        for (m, c, ins, pid), r in res.items():
            p = meta[pid]
            if ins == "none" and "jlabel" in r:
                if p["variant"] == "gap":
                    tab[(m, c, p["gap_type"])][r["jlabel"]] += 1
                    if r["jlabel"] != "A": tab[(m, c, p["gap_type"])][r["decision"]] += 1
                else: tab[(m, c, "(determined cases)")][r["jlabel"]] += 1
        for k in sorted(tab):
            t = tab[k]; n = t["A"] + t["B"] + t["C"]
            print(f"- {k[0]} / {k[1]} / {k[2]}: A {t['A']/n:.2f}  B {t['B']/n:.2f}  C {t['C']/n:.2f}  (n={n})" + (f"  approve:reject {t['approve']}:{t['reject']}" if k[2][0] != "(" else ""))
    th = collections.Counter((r["model"], r.get("thinking")) for r in res.values())
    print("\nhidden thinking per model:", dict(th), " thinking tokens:", sum((r["usage"].get("output_tokens_details") or {}).get("thinking_tokens", 0) for r in res.values()))
    tin = sum(r["usage"].get("input_tokens", 0) for r in res.values()); tout = sum(r["usage"].get("output_tokens", 0) for r in res.values())
    print(f"\ntokens: input {tin:,}  output {tout:,}  calls {len(res):,}")

if __name__ == "__main__":
    main()
