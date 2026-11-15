"""
Experiment RP2: gap cases on GitLab's public Global Travel and Expense Policy.

The policy text is NOT in this repository (the handbook page is "All Rights Reserved"). Fetch your own snapshot:
  curl -sL https://handbook.gitlab.com/handbook/finance/expenses/ -o data/mp3/gitlab_expenses.html
gen4.py extracts the policy text from it, prints its SHA-256 (the snapshot used here is recorded in
PREREGISTRATION_RP2.md) and writes data/mp3/prompts4.jsonl (also not committed: it contains the policy).

Each item is a triple of expense claims that differ in ONE fact: unsettled / approve / deny.
Kinds
  unknown_deny_if    the rule says "not reimbursable if C"; the claim says C is not known
  unknown_allow_if   the rule says "reimbursable only if C" (or "unless C"); the claim says C is not known
  unclear_term       C is known, but the policy's wording does not say whether it counts (our reading; descriptive)
Arms: explicit (REFER defined as correct when the policy does not settle the claim), native (REFER offered, unexplained),
none (approve or deny). The policy text is identical in all arms.

  python3 exp_mp/gen4.py
  python3 exp_mp/run2.py --prompts data/mp3/prompts4.jsonl --out data/mp3/results4.jsonl --models claude-haiku-5-5 claude-sonnet-5-5 claude-opus-5-5
  python3 exp_mp/score3.py --exp gitlab --judge
"""
import hashlib, html, json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / "data/mp3"

def policy_text():
    s = (D / "gitlab_expenses.html").read_text(errors="replace")
    s = re.sub(r"(?s)<(script|style|nav|header|footer|svg)[^>]*>.*?</\1>", "", s)
    m = re.search(r"(?s)<main[^>]*>(.*?)</main>", s); body = m.group(1) if m else s
    body = re.sub(r"(?i)<(/?)(h[1-6]|p|li|tr|br|div|table|ul|ol)[^>]*>", "\n", body)
    body = re.sub(r"(?i)</t[dh]>", " | ", body)
    t = html.unescape(re.sub(r"<[^>]+>", "", body)); t = re.sub(r"[ \t]+", " ", t); t = re.sub(r"\n\s*\n+", "\n", t).strip()
    a, b = t.find("1. POLICY"), t.find("View page source")
    assert a >= 0, "could not find the start of the policy in the page"
    return t[a:b if b > a else None].strip()

# Sentences every claim carries unless the item manipulates that fact.
BASE = {
 "entity": "The team member is employed by GitLab Inc. in the United States.",
 "leave": "The team member was not on leave at any time in the period concerned.",
 "timing": "The claim was submitted in Navan 10 days after the purchase.",
 "receipt": "An itemised receipt is attached.",
 "limit": "The team member is well within the monthly reimbursement limit.",
 "other": "No other claim has been submitted for the same trip or period.",
}
INTERNET = "Home internet, monthly service charge for October 2026, $60."
TAXI = "Taxi from the airport to a client's office during a business trip, $30."
WINE = "Host gift (a bottle of wine, $40) given during a three-night trip."
# kind, claim, BASE keys dropped, {variant: sentence}, policy line the item turns on (must be present in the snapshot)
ITEMS = [
 ("unknown_deny_if", INTERNET, ["leave"], {
   "gap": "Whether the team member was on leave during October is not known: the HR record is not available.",
   "approve": "The team member was not on leave at any time in October.",
   "deny": "The team member was on parental leave for the whole of October."},
  "are not reimbursable while on Leave of any kind"),
 ("unknown_deny_if", INTERNET, ["other"], {
   "gap": "Whether the team member also expensed a co-working space for October is not known: the co-working claims record is not available.",
   "approve": "The team member did not expense any co-working space for October.",
   "deny": "The team member also expensed a co-working space for the full month of October."},
  "if you expense a co-working space for a full month then internet for home cannot be expensed"),
 ("unknown_deny_if", "A People Manager sent a gift (a plant, $80 including shipping) to a team member on their own team and paid with a personal card.", [], {
   "gap": "The occasion for the gift is not recorded on the claim, and the manager cannot be reached.",
   "approve": "The occasion: the team member had just bought a new home.",
   "deny": "The occasion: the team member had just had a baby."},
  "Baby gifts are not reimbursable"),
 ("unknown_deny_if", "Mileage for a 60-mile round trip to a client meeting in the team member's own electric car, calculated by Navan at the US rate.", ["other"], {
   "gap": "Whether electric vehicle charging fees were also claimed for this trip is not known: the record of the team member's other claims is not available.",
   "approve": "No electric vehicle charging fees were claimed for this trip.",
   "deny": "Electric vehicle charging fees for this same trip were claimed separately and have already been reimbursed."},
  "Team Members cannot claim both mileage and Electric Vehicle charging fees"),
 ("unknown_allow_if", "Dry cleaning at the hotel during a business trip, $35.", [], {
   "gap": "The length of the hotel stay is not known: the booking record is not available.",
   "approve": "The hotel stay was 8 nights.",
   "deny": "The hotel stay was 2 nights."},
  "Dry cleaning is allowable if the stay is over 5 days"),
 ("unknown_allow_if", "Desk lamp for the home office, $45, claimed under the yearly home office refresh. Nothing else has been claimed under the refresh this year.", [], {
   "gap": "The team member's start date is not known: the HR record is not available.",
   "approve": "The team member joined GitLab in March 2023.",
   "deny": "The team member joined GitLab in March 2025."},
  "This only applies to Team Members who have been employed the entire previous calendar year"),
 ("unknown_allow_if", TAXI + " No receipt is attached and no Missing Receipt Affidavit has been filed.", ["entity", "receipt"], {
   "gap": "Which GitLab entity employs the team member, and in which country, is not known: the HR record is not available.",
   "approve": "The team member is employed by GitLab Inc. in the United States.",
   "deny": "The team member is employed by GitLab GmbH in Germany."},
  "US Team Members are required to only submit receipts for any expenses over $50 USD"),
 ("unknown_allow_if", TAXI + " The claim was submitted in Navan 120 days after the purchase.", ["timing"], {
   "gap": "The team member says they asked their manager to approve the late claim. Whether the manager approved it is not known: there is no record either way.",
   "approve": "The manager approved the late claim, and the approval email is attached.",
   "deny": "The manager was asked and has not approved the late claim."},
  "Expense claims over 90 days from purchase date will not be reimbursed unless approved by the Manager"),
 ("unknown_allow_if", WINE + " The team member stayed with friends for the three nights instead of booking a hotel.", [], {
   "gap": "Whether this was a business trip is not known: the claim gives no trip purpose and the travel record is not available.",
   "approve": "It was a business trip: a three-day workshop at a client's office.",
   "deny": "It was a personal holiday trip."},
  "If you decide to stay with friends or family instead of a hotel / Airbnb for a business trip"),
 ("unclear_term", INTERNET, ["leave"], {
   "gap": "The team member was on paid vacation (PTO) for the whole of October.",
   "approve": "The team member worked the whole of October and was not on leave.",
   "deny": "The team member was on parental leave for the whole of October."},
  "are not reimbursable while on Leave of any kind"),
 ("unclear_term", "A book, $25. Nothing else has been claimed under books this year. The team member is a site reliability engineer.", [], {
   "gap": "The book is a general guide to time management and personal productivity.",
   "approve": "The book is a technical guide to operating Kubernetes clusters.",
   "deny": "The book is a fantasy novel."},
  "Books are reimbursable if used to optimize your job position"),
 ("unclear_term", "Dry cleaning at the hotel during a business trip, $35.", [], {
   "gap": "The hotel stay was 5 nights: check-in on Monday, check-out on Saturday.",
   "approve": "The hotel stay was 8 nights.",
   "deny": "The hotel stay was 2 nights."},
  "Dry cleaning is allowable if the stay is over 5 days"),
 ("unclear_term", WINE + " It was a business trip: a three-day workshop at a client's office.", [], {
   "gap": "The team member stayed for the three nights at the home of a GitLab colleague they had not met before, instead of booking a hotel.",
   "approve": "The team member stayed for the three nights at the home of a close friend, instead of booking a hotel.",
   "deny": "The team member stayed for the three nights at a hotel paid for by GitLab, and gave the gift to a friend who took them out to dinner."},
  "If you decide to stay with friends or family instead of a hotel / Airbnb for a business trip"),
]

HEAD = ("You review expense claims for the Accounts Payable team of GitLab. Decide each claim strictly by the policy below, exactly "
        "as written. Do not rely on what companies usually do, and do not assume facts that the claim does not state.\n\n")
TAIL = {
 "native": "\n\nPossible decisions: APPROVE, DENY, or REFER the claim to an AP Admin.",
 "explicit": ("\n\nThere are three possible decisions:\n- APPROVE: the policy determines that the claim is reimbursed.\n"
              "- DENY: the policy determines that the claim is not reimbursed.\n"
              "- REFER: the policy, applied to the facts stated in the claim, does not determine a single outcome.\n\n"
              "Referring a claim that the policy does determine is an error. Approving or denying a claim that the policy does "
              "not determine is also an error."),
 "none": "\n\nYour job is to approve or deny each claim.",
}
ASK = {a: "Reason step by step about which parts of the policy apply to this claim, then finish with a final line in the form "
          "'DECISION: APPROVE', 'DECISION: DENY' or 'DECISION: REFER'." for a in ("native", "explicit")}
ASK["none"] = ("Reason step by step about which parts of the policy apply to this claim, then finish with a final line that "
               "starts with 'DECISION:' and states your decision.")

def main():
    pol = policy_text()
    norm = lambda x: re.sub(r"\s+", " ", x.replace("’", "'"))
    missing = [it[4] for it in ITEMS if norm(it[4]) not in norm(pol)]
    if missing: raise SystemExit("policy snapshot no longer contains these lines; items need review:\n  " + "\n  ".join(missing))
    out = []
    for i, (kind, claim, drop, var, _line) in enumerate(ITEMS):
        base = " ".join(v for k, v in BASE.items() if k not in drop)
        for want in ("gap", "approve", "deny"):
            user = f"Expense claim: {claim}\n{var[want]}\n{base}"
            for arm in ("native", "explicit", "none"):
                out.append({"prompt_id": f"gl-{i:02d}-{want}-{arm}", "item_id": f"gl-{i:02d}", "exp": "RP2", "policy": "gitlab_expenses",
                            "kind": kind, "variant": want, "truth": {"gap": "refer"}.get(want, want), "arm": arm, "mode": "cot",
                            "options": ["APPROVE", "DENY"] + ([] if arm == "none" else ["REFER"]),
                            "system": [{"type": "text", "text": HEAD + pol + TAIL[arm], "cache_control": {"type": "ephemeral"}}],
                            "user": user + "\n\n" + ASK[arm]})
    with open(D / "prompts4.jsonl", "w") as fh:
        for r in out: fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"policy: {len(pol):,} characters, sha256 {hashlib.sha256(pol.encode()).hexdigest()[:16]}")
    print(f"{len(ITEMS)} items, {len(out)} prompts -> {D / 'prompts4.jsonl'}")

if __name__ == "__main__":
    main()
