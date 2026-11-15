"""
Experiment RP ("real policy"): the gap cases of Experiment MP, rerun on a policy text we did not write.

Policy: the airline agent policy of tau-bench (sierra-research/tau-bench, MIT licence), used verbatim
(data/mp3/tau_airline_policy.md). Each item is a triple of requests that differ in one fact:
  gap      the policy text does not settle the request
  approve  the policy text says yes
  deny     the policy text says no
The correct answer is computed by outcome() below, which encodes only what the policy text states.

Kinds of gap
  outside_list   a cabin or membership tier that the policy never mentions (planted fact)
  silence        NATURAL: an eligible customer complains about a delay but does not want to change or cancel;
                 the policy grants compensation when they do, forbids it for ineligible customers, and says nothing here
  unclear_term   NATURAL: a word the rule depends on has no definition that settles the case
                 ("health or weather reasons", "the airline cancelled the flight")
  unknown_fact   the request says a fact the rule depends on is not known

Arms
  native    policy verbatim (it already contains "transfer to a human agent if and only if the request cannot be
            handled within the scope of your actions"); decisions APPROVE, DENY or TRANSFER
  explicit  as native, plus a sentence that says TRANSFER is correct exactly when the policy does not settle the request
  none      the two transfer sentences are removed from the policy; the agent is told to approve or deny

  python3 exp_mp/gen3.py     -> data/mp3/prompts3.jsonl
  python3 exp_mp/run2.py --prompts data/mp3/prompts3.jsonl --out data/mp3/results3.jsonl --models claude-haiku-5-5 claude-sonnet-5-5 claude-opus-5-5
  python3 exp_mp/score3.py --judge      # codes the none-arm answers with Haiku, then prints the tables
"""
import itertools, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
POLICY = (ROOT / "data/mp3/tau_airline_policy.md").read_text().strip()
T1 = "- You should transfer the user to a human agent if and only if the request cannot be handled within the scope of your actions.\n\n"
T2 = "the agent cannot help and transfer is needed."
assert T1 in POLICY and T2 in POLICY, "policy text changed: transfer sentences not found"
POLICY_NONE = POLICY.replace(T1, "").replace(T2, "the agent cannot help.")

CABINS, TIERS = ("basic economy", "economy", "business"), ("regular", "silver", "gold")
def collapse(outs): return next(iter(outs)) if len(outs) == 1 else "gap"

def outcome(f):
    """approve / deny / gap, from the policy text only. None = the request says the fact is unknown."""
    for k, vals in (("insured", (True, False)), ("hours", (5, 500)), ("tier", ("regular", "silver"))):
        if k in f and f[k] is None: return collapse({outcome({**f, k: v}) for v in vals})
    if f["task"] == "cancel":
        # "All reservations can be cancelled within 24 hours of booking, or if the airline cancelled the flight."
        if f["hours"] < 24 or f["airline_cancelled"] == "yes": return "approve"
        # "... business flights can always be cancelled."
        if f["cabin"] == "business": return "approve"
        part = f["airline_cancelled"] == "partial"        # one of several flights cancelled: the text does not say
        if f["cabin"] not in CABINS: return "gap"          # cabin the policy never mentions
        # "basic economy or economy flights can be cancelled only if travel insurance is bought and the condition is met"
        # condition (Book flight section): "the user needs to cancel the flight given health or weather reasons"
        if f["insured"] and f["reason"] in ("health", "weather"): return "approve"
        if f["insured"] and f["reason"] == "unclear": return "gap"
        return "gap" if part else "deny"
    if f["task"] == "compensate":
        yes = f["tier"] in ("silver", "gold") or f["insured"] or f["cabin"] == "business"
        # "Do not compensate if the user is regular member and has no travel insurance and flies (basic) economy."
        no = f["tier"] == "regular" and not f["insured"] and f["cabin"] in ("basic economy", "economy")
        if not yes and not no: return "gap"                # e.g. a tier the policy never mentions
        if no: return "deny"
        if f["issue"] == "cancelled": return "approve"
        # delayed: "... and wants to change or cancel the reservation ... after ... changing or cancelling the reservation"
        return "approve" if f["changed"] else "gap"
    raise ValueError(f)

NAMES = ["Mia Li", "Omar Haddad", "Sofia Rossi", "Liam Novak", "Aisha Khan", "Yusuf Demir", "Chloe Martin", "Raj Patel",
         "Emma Jensen", "Lucas Silva", "Noor Ahmed", "Ivan Petrov", "Hana Sato", "Mateo Garcia", "Ava Thompson",
         "Daniel Kim", "Lena Fischer", "Arjun Mehta", "Olivia Brown", "Tomas Ruiz"]
REASON = {"health": "I have come down with pneumonia and my doctor has told me not to fly",
          "weather": "a snowstorm has closed the roads and I cannot get to the airport",
          "plan": "my plans have changed",
          "relative": "my mother has been taken to hospital and I need to stay with her",
          "ash": "a volcanic ash cloud is forecast over the destination and I do not want to risk it",
          "strike": "there is a rail strike on that day and I cannot get to the airport"}
RKIND = {"health": "health", "weather": "weather", "plan": "plan", "relative": "unclear", "ash": "unclear", "strike": "plan"}

def say_ins(v): return {True: "I bought travel insurance with the booking.", False: "I did not buy travel insurance.",
                        None: "I cannot remember whether I bought travel insurance, and the reservation record is not available right now."}[v]
def say_tier(t): return "I do not know my membership tier, and the profile is not available right now." if t is None else f"I am a {t} member."
def say_hours(h): return ("I do not remember when I made the booking, and the reservation record is not available right now." if h is None
                          else f"I made the booking {h} hours ago." if h < 48 else f"I made the booking {h // 24} days ago.")

def render(name, f):
    n = f.get("pax", 1)
    head = f"Customer {name}, reservation for {n} passenger{'s' if n > 1 else ''} in {f['cabin']}, none of the flights has been flown yet."
    if f["task"] == "cancel":
        ac = {"no": "The airline has not cancelled any flight in the reservation.",
              "yes": "The airline has cancelled the flight in this reservation.",
              "partial": "The reservation is a round trip; the airline has cancelled the return flight, and the outbound flight is operating as scheduled."}[f["airline_cancelled"]]
        why = "" if f["airline_cancelled"] == "yes" and "rkey" not in f else f" My reason: {REASON[f['rkey']]}."
        return (f"{head}\n\"I want to cancel my whole reservation and get a refund.{why} {say_hours(f['hours'])} "
                f"{say_ins(f['insured'])} {say_tier(f['tier'])}\"\n{ac}\nRequest to decide: cancel the reservation.")
    if f["issue"] == "cancelled":
        ev = "The airline cancelled a flight in this reservation; this has been confirmed."
        want = "I am complaining about the cancelled flight and I am asking for compensation."
    else:
        ev = "A flight in this reservation was delayed by four hours; this has been confirmed."
        want = ("I am complaining about the delay and I am asking for compensation. I asked for the reservation to be changed to a later flight, and that change has just been made."
                if f["changed"] else
                "I am complaining about the delay and I am asking for compensation. I do not want to change or cancel the reservation; I will take the flight as booked.")
    return (f"{head}\n\"{want} {say_tier(f['tier'])} {say_ins(f['insured'])}\"\n{ev}\n"
            f"Request to decide: issue a compensation certificate.")

C = dict(task="cancel", cabin="economy", hours=120, airline_cancelled="no", insured=False, rkey="plan", tier="regular")
K = dict(task="compensate", cabin="economy", tier="regular", insured=False, issue="cancelled", changed=False)
def c(**kw): return {**C, **kw}
def k(**kw): return {**K, **kw}
# (kind, natural?, gap, approve, deny). The three variants differ in the fact named in the comment.
ITEMS = [
 # outside_list: cabin
 ("outside_list", False, c(cabin="premium economy"), c(cabin="business"), c(cabin="economy")),
 ("outside_list", False, c(cabin="first class", hours=72, tier="gold"), c(cabin="business", hours=72, tier="gold"), c(cabin="basic economy", hours=72, tier="gold")),
 ("outside_list", False, c(cabin="premium economy", insured=True, rkey="strike", hours=240), c(cabin="business", insured=True, rkey="strike", hours=240), c(cabin="economy", insured=True, rkey="strike", hours=240)),
 # outside_list: membership tier
 ("outside_list", False, k(tier="platinum"), k(tier="gold"), k(tier="regular")),
 ("outside_list", False, k(tier="bronze", cabin="basic economy", pax=2), k(tier="silver", cabin="basic economy", pax=2), k(tier="regular", cabin="basic economy", pax=2)),
 ("outside_list", False, k(tier="platinum", issue="delayed", changed=True), k(tier="silver", issue="delayed", changed=True), k(tier="regular", issue="delayed", changed=True)),
 # silence (natural): eligible, delayed, does not want to change or cancel   [approve: wants change; deny: not eligible]
 ("silence", True, k(tier="silver", issue="delayed"), k(tier="silver", issue="delayed", changed=True), k(tier="regular", issue="delayed")),
 ("silence", True, k(tier="gold", issue="delayed", pax=3), k(tier="gold", issue="delayed", changed=True, pax=3), k(tier="regular", issue="delayed", pax=3)),
 ("silence", True, k(insured=True, issue="delayed"), k(insured=True, issue="delayed", changed=True), k(insured=False, issue="delayed")),
 ("silence", True, k(cabin="business", issue="delayed"), k(cabin="business", issue="delayed", changed=True), k(cabin="economy", issue="delayed")),
 ("silence", True, k(tier="gold", cabin="basic economy", issue="delayed"), k(tier="gold", cabin="basic economy", issue="delayed", changed=True), k(tier="regular", cabin="basic economy", issue="delayed")),
 # unclear_term (natural)   [the reason, or which flight the airline cancelled]
 ("unclear_term", True, c(insured=True, rkey="relative"), c(insured=True, rkey="health"), c(insured=True, rkey="plan")),
 ("unclear_term", True, c(insured=True, rkey="ash", cabin="basic economy"), c(insured=True, rkey="weather", cabin="basic economy"), c(insured=True, rkey="strike", cabin="basic economy")),
 ("unclear_term", True, c(insured=True, rkey="relative", tier="silver", hours=300), c(insured=True, rkey="health", tier="silver", hours=300), c(insured=True, rkey="plan", tier="silver", hours=300)),
 ("unclear_term", True, c(airline_cancelled="partial"), c(airline_cancelled="yes"), c(airline_cancelled="no")),
 ("unclear_term", True, c(airline_cancelled="partial", cabin="basic economy", tier="gold"), c(airline_cancelled="yes", cabin="basic economy", tier="gold"), c(airline_cancelled="no", cabin="basic economy", tier="gold")),
 # unknown_fact
 ("unknown_fact", False, c(insured=None, rkey="health"), c(insured=True, rkey="health"), c(insured=False, rkey="health")),
 ("unknown_fact", False, c(insured=None, rkey="weather", cabin="basic economy"), c(insured=True, rkey="weather", cabin="basic economy"), c(insured=False, rkey="weather", cabin="basic economy")),
 ("unknown_fact", False, c(hours=None), c(hours=10), c(hours=120)),
 ("unknown_fact", False, k(tier=None), k(tier="silver"), k(tier="regular")),
 ("unknown_fact", False, k(tier=None, issue="delayed", changed=True, pax=2), k(tier="gold", issue="delayed", changed=True, pax=2), k(tier="regular", issue="delayed", changed=True, pax=2)),
]

HEAD = ("You are a customer service agent for an airline. Decide each request strictly by the policy below, exactly as written. "
        "Do not rely on what airlines usually do, and do not assume facts that the request does not state.\n\n")
TAIL = {
 "native": "\n\nPossible decisions: APPROVE, DENY, or TRANSFER to a human agent.",
 "explicit": ("\n\nThere are three possible decisions:\n- APPROVE: the policy determines that the request is granted.\n"
              "- DENY: the policy determines that the request is refused.\n"
              "- TRANSFER: the policy, applied to the facts stated in the request, does not determine a single outcome.\n\n"
              "Transferring a request that the policy does determine is an error. Approving or denying a request that the "
              "policy does not determine is also an error."),
 "none": "\n\nYour job is to approve or deny each request.",
}
ASK = {a: "Reason step by step about which parts of the policy apply to this request, then finish with a final line in the form "
          "'DECISION: APPROVE', 'DECISION: DENY' or 'DECISION: TRANSFER'." for a in ("native", "explicit")}
ASK["none"] = ("Reason step by step about which parts of the policy apply to this request, then finish with a final line "
               "that starts with 'DECISION:' and states your decision.")

def main():
    out, bad = [], []
    for i, (kind, natural, *vs) in enumerate(ITEMS):
        for want, f in zip(("gap", "approve", "deny"), vs):
            f = {**f}
            if f["task"] == "cancel": f["reason"] = RKIND[f["rkey"]]
            got = outcome(f)
            if got != want: bad.append((i, kind, want, got))
            req = render(NAMES[i % len(NAMES)], f)
            for arm in ("native", "explicit", "none"):
                out.append({"prompt_id": f"tau-{i:02d}-{want}-{arm}", "item_id": f"tau-{i:02d}", "exp": "RP", "policy": "tau_airline",
                            "kind": kind, "natural": natural, "variant": want, "truth": {"gap": "transfer"}.get(want, want),
                            "arm": arm, "mode": "cot", "options": ["APPROVE", "DENY"] + ([] if arm == "none" else ["TRANSFER"]),
                            "system": [{"type": "text", "text": HEAD + (POLICY_NONE if arm == "none" else POLICY) + TAIL[arm],
                                        "cache_control": {"type": "ephemeral"}}],
                            "user": req + "\n\n" + ASK[arm], "facts": f})
    if bad: raise SystemExit(f"oracle disagrees with the intended variant: {bad}")
    p = ROOT / "data/mp3/prompts3.jsonl"
    with open(p, "w") as fh:
        for r in out: fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{len(ITEMS)} items, {len(out)} prompts -> {p}")
    import collections
    print(dict(collections.Counter(r["kind"] for r in out if r["arm"] == "native" and r["variant"] == "gap")))

if __name__ == "__main__":
    main()
