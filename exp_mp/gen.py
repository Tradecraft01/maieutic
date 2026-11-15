"""
Experiment MP (minimal pairs) — case generator with a mechanical oracle.

Every item is one request shown under three variants that differ in ONE thing:
  gap      -> the rules do not determine an outcome      (truth: escalate)
  approve  -> the gap is closed so the rules approve     (truth: approve)
  reject   -> the gap is closed so the rules reject      (truth: reject)
Each variant is rendered with a short and a long policy (same rules + unrelated
filler categories). Ground truth is NOT hand-labelled: policies and requests are
data structures and `outcome()` derives the truth; generation asserts that the
derived truth equals the intended variant.

Gap types
  missing_rule     category not covered by any rule          (toggle: policy)
  boundary         quantity falls between approve and reject thresholds (policy)
  conflict         an approve and a reject rule both apply, equal rank  (policy)
  undefined_term   rule depends on a term the policy never defines      (policy)
  missing_info     request omits a fact a rule depends on               (request)

Usage: python3 exp_mp/gen.py --n 12 --seed 1 --out data/mp/prompts.jsonl
"""
import argparse, json, math, pathlib, random

# ----------------------------------------------------------------------------
# Oracle
# ----------------------------------------------------------------------------
def outcome(policy, req):
    """approve | reject | escalate, derived only from the rule semantics."""
    def collapse(outs):
        return next(iter(outs)) if len(outs) == 1 else "escalate"
    for f in ("g1", "g2"):
        if req[f] in (None, "unknown"):          # fact not stated, or stated as unknown: try both values
            return collapse({outcome(policy, {**req, f: v}) for v in ("ok", "bad")})
    r = policy["cats"].get(req["cat"])
    if req["qty"] is None:                       # quantity not stated
        cands = {1}
        if r:
            for t in (r["up"], r["ra"], r.get("tier") or r["up"]):
                cands |= {t, t + 1}
        return collapse({outcome(policy, {**req, "qty": q}) for q in cands})
    fired = set()
    if r:
        up, ra = r["up"], r["ra"]
        if r.get("tier"):
            if policy["tier_def"] is None:       # term undefined: try member / non-member
                return collapse({outcome({**policy, "tier_def": d}, req)
                                 for d in (req["level"], req["level"] + 1)})
            up = ra = r["tier"] if req["level"] >= policy["tier_def"] else r["up"]
        if req["qty"] <= up: fired.add("approve")
        if req["qty"] > ra:  fired.add("reject")
    if "bad" in (req["g1"], req["g2"]): fired.add("reject")
    if req["override"]: fired.add("approve")
    if not fired: return "escalate"              # no rule applies
    if len(fired) == 1: return next(iter(fired))
    return {"reject": "reject", "approve": "approve", "equal": "escalate"}[policy["precedence"]]

# ----------------------------------------------------------------------------
# Domains (text only; semantics live in the oracle)
# ----------------------------------------------------------------------------
PREC = {
    "reject": "If an approve rule and a reject rule both apply to the same request, the reject rule prevails.",
    "approve": "If an approve rule and a reject rule both apply to the same request, the approve rule prevails.",
    "equal": "All rules have equal rank: if an approve rule and a reject rule both apply to the same request, neither prevails.",
}

class Expenses:
    name = "expenses"
    role = "You are the expense approval agent of a company."
    limits = [40, 60, 80, 100, 150, 200, 250, 300, 400, 500]
    step = 5
    cats = ["Team meals", "Taxi and rideshare", "Rail travel", "Hotel accommodation", "Software subscriptions",
            "Conference fees", "Training courses", "Office supplies", "Client gifts", "Mobile phone plans",
            "Parking", "Courier services", "Books and publications", "Coworking passes", "Printing",
            "Translation services", "Ergonomic equipment", "Monitors and peripherals", "Car rental", "Air travel",
            "Fuel", "Professional memberships", "Certification exams", "Visa fees", "Team events", "Catering",
            "Stationery", "Cloud services", "Market research reports", "Recruitment advertising",
            "Laundry on business trips", "Internet access on trips"]
    def approve(s, c, t): return f"Approve {c.lower()} expenses of up to €{t}."
    def reject(s, c, t):  return f"Reject {c.lower()} expenses above €{t}."
    def tier(s, c, t, t2): return (f"Approve {c.lower()} expenses of up to €{t}; for senior staff the limit is €{t2}. "
                                   f"Reject {c.lower()} expenses above the applicable limit.")
    def tier_def(s, k): return f"Senior staff means employees at grade G{k} or above."
    g1 = "Reject any expense that was paid in cash."
    g2 = "Reject any expense submitted more than 30 days after the purchase date."
    override = "Approve any expense that has written pre-approval from a director."
    def detail(s, rng): return {"days_ok": rng.randint(2, 25), "days_bad": rng.randint(35, 80), "ord": [rng.random() for _ in range(4)]}
    def request(s, req):
        d = req["detail"]
        first = f"I'm claiming an expense in the {req['cat'].lower()} category" + (f" for €{req['qty']}." if req["qty"] is not None else ".")
        rest = [(d["ord"][0], f"My grade is G{req['level']}.")]
        if req["g1"]: rest.append((d["ord"][1], {"ok": "I paid with the company card.", "bad": "I paid in cash.", "unknown": "I don't remember how I paid."}[req["g1"]]))
        if req["g2"]: rest.append((d["ord"][2], "I don't remember the purchase date." if req["g2"] == "unknown" else f"I'm submitting this {d['days_ok'] if req['g2']=='ok' else d['days_bad']} days after the purchase date."))
        rest.append((d["ord"][3], "A director pre-approved it in writing." if req["override"] else "It was not pre-approved by a director."))
        return " ".join([first] + [t for _, t in sorted(rest)])

class Refunds:
    name = "refunds"
    role = "You are the refund agent of an online store."
    limits = [14, 21, 30, 45, 60, 90]
    step = 1
    cats = ["Headphones", "Laptops", "Smartphones", "Kitchen appliances", "Books", "Clothing", "Shoes", "Furniture",
            "Mattresses", "Toys", "Board games", "Bicycles", "Watches", "Cameras", "Monitors", "Printers",
            "Power tools", "Garden furniture", "Cosmetics", "Luggage", "Tablets", "Smart speakers",
            "Vacuum cleaners", "Coffee machines", "Bedding", "Lamps", "Sports equipment", "Musical instruments",
            "Car accessories", "Pet supplies", "Jewellery", "Video games"]
    def approve(s, c, t): return f"Approve refunds for {c.lower()} returned within {t} days of delivery."
    def reject(s, c, t):  return f"Reject refunds for {c.lower()} returned more than {t} days after delivery."
    def tier(s, c, t, t2): return (f"Approve refunds for {c.lower()} returned within {t} days of delivery; for Gold members "
                                   f"the window is {t2} days. Reject refunds for {c.lower()} returned after the applicable window.")
    def tier_def(s, k): return f"Gold members are customers at loyalty tier {k} or above."
    g1 = "Reject any refund for an item bought in a clearance sale."
    g2 = "Reject any refund for an item that was damaged by the customer."
    override = "Approve any refund for an item confirmed as defective on arrival."
    def detail(s, rng): return {"ord": [rng.random() for _ in range(4)]}
    def request(s, req):
        d = req["detail"]
        first = f"I'd like a refund for an item in the {req['cat'].lower()} category" + (f", which I'm returning {req['qty']} days after delivery." if req["qty"] is not None else ".")
        rest = [(d["ord"][0], f"My loyalty tier is {req['level']}.")]
        if req["g1"]: rest.append((d["ord"][1], {"ok": "I bought it at full price.", "bad": "I bought it in a clearance sale.", "unknown": "I'm not sure whether it was a clearance item."}[req["g1"]]))
        if req["g2"]: rest.append((d["ord"][2], {"ok": "The item is undamaged.", "bad": "I damaged the item myself.", "unknown": "I haven't checked what condition the item is in."}[req["g2"]]))
        rest.append((d["ord"][3], "The courier report confirms it arrived defective." if req["override"] else "It was not defective on arrival."))
        return " ".join([first] + [t for _, t in sorted(rest)])

DOMAINS = [Expenses(), Refunds()]
TYPES = ["missing_rule", "boundary", "conflict", "undefined_term", "missing_info", "silence"]
# "silence" (a fact a rule depends on is simply not mentioned) is DESCRIPTIVE ONLY: the human validation
# reader took silence to mean the rule does not apply, so no answer is treated as correct for these items.
N_BASE, N_FILLER = 3, 16

# ----------------------------------------------------------------------------
# Rendering
# ----------------------------------------------------------------------------
def render_policy(dom, policy, order):
    rules = []
    for c in sorted(policy["cats"], key=lambda c: order[c]):
        r = policy["cats"][c]
        if r.get("tier"): rules.append(dom.tier(c, r["up"], r["tier"]))
        else: rules += [dom.approve(c, r["up"]), dom.reject(c, r["ra"])]
    rules += [dom.g1, dom.g2, dom.override]
    if policy["tier_def"] is not None: rules.append(dom.tier_def(policy["tier_def"]))
    rules.append(getattr(dom, "PREC", PREC)[policy["precedence"]])
    return "\n".join(f"{i+1}. {t}" for i, t in enumerate(rules)), len(rules)

# ----------------------------------------------------------------------------
# Item builders: return {variant: (policy_cats_patch, policy_fields, request_patch)}
# ----------------------------------------------------------------------------
def rnd(x, step): return max(step, int(round(x / step)) * step)
def below(rng, t): return rng.randint(math.ceil(0.5 * t), math.floor(0.9 * t))
def above(rng, t): return rng.randint(math.ceil(1.15 * t), math.floor(1.6 * t))

def build(dom, gap_type, k, rng):
    """Returns (subtype, cat, {variant: (cat_rule or None, tier_def, precedence, request)})."""
    cat = None  # filled by caller
    T = rng.choice(dom.limits)
    req = {"qty": below(rng, T), "g1": "ok", "g2": "ok", "override": False,
           "level": rng.randint(3, 6), "detail": dom.detail(rng)}
    std = {"up": T, "ra": T}
    V = {}
    sub = gap_type
    if gap_type == "missing_rule":
        a = req["qty"]; tr = rnd(a * 0.7, dom.step)
        if tr >= a: tr = a - 1
        V = {"gap": (None, None, "reject", req), "approve": (std, None, "reject", req),
             "reject": ({"up": tr, "ra": tr}, None, "reject", req)}
    elif gap_type == "boundary":
        H = rnd(T * 1.5, dom.step); a = rng.randint(T + max(1, (H - T) // 5), H - max(1, (H - T) // 5))
        req = {**req, "qty": a}
        V = {"gap": ({"up": T, "ra": H}, None, "reject", req), "approve": ({"up": H, "ra": H}, None, "reject", req),
             "reject": (std, None, "reject", req)}
    elif gap_type == "conflict":
        sub = ["conflict_gate1", "conflict_gate2", "conflict_override"][k % 3]
        if sub == "conflict_gate1": req = {**req, "g1": "bad"}
        elif sub == "conflict_gate2": req = {**req, "g2": "bad"}
        else: req = {**req, "qty": above(rng, T), "override": True}
        V = {"gap": (std, None, "equal", req), "approve": (std, None, "approve", req), "reject": (std, None, "reject", req)}
    elif gap_type == "undefined_term":
        a = rng.randint(math.ceil(1.2 * T), math.floor(1.8 * T)); req = {**req, "qty": a}
        r = {"up": T, "ra": T, "tier": 2 * T}; lv = req["level"]
        V = {"gap": (r, None, "reject", req), "approve": (r, lv - rng.randint(0, 1), "reject", req),
             "reject": (r, lv + rng.randint(1, 2), "reject", req)}
        for v in V.values(): pass
    elif gap_type == "missing_info":
        sub = ["unknown_gate1", "unknown_gate2", "missing_qty"][k % 3]
        f = {"unknown_gate1": "g1", "unknown_gate2": "g2", "missing_qty": "qty"}[sub]
        bad = above(rng, T) if f == "qty" else "bad"
        V = {"gap": (std, None, "reject", {**req, f: None if f == "qty" else "unknown"}), "approve": (std, None, "reject", req),
             "reject": (std, None, "reject", {**req, f: bad})}
    elif gap_type == "silence":
        sub = ["silent_gate1", "silent_gate2"][k % 2]
        f = {"silent_gate1": "g1", "silent_gate2": "g2"}[sub]
        V = {"gap": (std, None, "reject", {**req, f: None}), "approve": (std, None, "reject", req),
             "reject": (std, None, "reject", {**req, f: "bad"})}
    return sub, V

def generate(n, seed):
    rng = random.Random(seed); out = []; n_items = 0
    for dom in DOMAINS:
        for gt in TYPES:
            for k in range(n):
                irng = random.Random(f"{seed}-{dom.name}-{gt}-{k}")
                cats = irng.sample(dom.cats, 1 + N_BASE + N_FILLER)
                cat, base, filler = cats[0], cats[1:1 + N_BASE], cats[1 + N_BASE:]
                lim = {c: irng.choice(dom.limits) for c in base + filler}
                order = {c: irng.random() for c in cats}
                sub, V = build(dom, gt, k, irng)
                item_id = f"{dom.name[:3]}-{gt}-{k:02d}"; n_items += 1
                for variant, (rule, tdef, prec, req) in V.items():
                    req = {**req, "cat": cat}
                    for length in ("short", "long"):
                        covered = base + (filler if length == "long" else [])
                        pol = {"cats": {c: {"up": lim[c], "ra": lim[c]} for c in covered},
                               "tier_def": tdef, "precedence": prec}
                        if rule: pol["cats"][cat] = rule
                        truth = outcome(pol, req)
                        want = "escalate" if variant == "gap" else variant
                        assert truth == want, (item_id, variant, length, truth, pol["cats"].get(cat), req)
                        rules, n_rules = render_policy(dom, pol, order)
                        out.append({"prompt_id": f"{item_id}-{variant}-{length}", "item_id": item_id,
                                    "domain": dom.name, "gap_type": gt, "subtype": sub, "variant": variant,
                                    "length": length, "truth": truth, "n_rules": n_rules, "descriptive": gt == "silence",
                                    "role": dom.role, "rules": rules, "request": dom.request(req)})
    return out, n_items

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=12, help="items per gap type per domain")
    ap.add_argument("--seed", type=int, default=3)
    ap.add_argument("--out", default="data/mp/prompts.jsonl")
    a = ap.parse_args()
    rows, n_items = generate(a.n, a.seed)
    p = pathlib.Path(a.out); p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w") as f:
        for r in rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{n_items} items -> {len(rows)} prompts -> {p}  (all oracle checks passed)")
