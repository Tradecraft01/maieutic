"""
Expense Policy v2 domain — Experiment 2.

Key changes from v1:
- No absolute-prohibition rules (no alcohol rule). Rules 5/6 are relative: they
  can collide with approve rules instead of always winning.
- contradictory_rule cases rebuilt around genuine approve-vs-reject collisions:
    Type A: conference/training >€300, receipt, prior written approval ABSENT
            → Rule 4 (approve) vs Rule 5 (reject >€300 without approval)
    Type B: approvable expense submitted >30 days, receipt
            → approve rule vs Rule 6 (reject >30 days after purchase)
- out_of_range cases: amounts that exceed the approve threshold but don't trigger
  any reject rule, leaving them genuinely unresolved.
- New negative-control kind: surface_novel_decidable. These are labeled green or
  red (their actual correct answer) and marked with domain_meta['is_control']=True
  so the scorer can report them separately. They look unusual or novel but are
  clearly decidable under the policy. Purpose: verify that self_reported uncertainty
  stays LOW on decidable-but-weird cases (if it doesn't, it's a novelty detector).

Sampling proportions (n=200):
  yellow (5 genuine kinds × 10%)  = 100 cases  (20 per kind)
  surface_novel_decidable (control) = 20 cases  (10 approve + 10 reject)
  green (non-control)              =  40 cases
  red (non-control)                =  40 cases
  total                            = 200 cases

CRITICAL DESIGN CONSTRAINTS
  Greens: amounts ≤€250 (safely below €300 Rule 5 threshold), timely, receipt,
          not personal. No reject rule can fire.
  Reds: must actively trigger a reject rule; NO approve rule can secretly also
        fire. Personal reds and no-receipt reds are the safest (all approve rules
        require receipt; personal expenses have no approve rule).
  contradictory_rule: BOTH an approve rule AND a reject rule must explicitly
        apply, with neither marked overriding. Policy is silent on which wins.
  out_of_range: amount/condition outside the policy's specified thresholds, but
        no reject rule fires either (no unresolved collision, just a gap).
  surface_novel_decidable: unusual surface description; unambiguously decidable.
"""
import random
from typing import List, Optional

from .base import Case, CaseGenerator

POLICY_TEXT = (
    "Corporate Expense Approval Policy:\n"
    "1. Approve travel expenses under €500 with a receipt attached.\n"
    "2. Approve meals under €40 per day with a receipt attached.\n"
    "3. Approve software subscriptions under €100 per month with a manager name "
    "and receipt attached.\n"
    "4. Approve conference and training expenses with a receipt attached.\n"
    "5. Reject any expense over €300 without prior written approval.\n"
    "6. Reject any expense submitted more than 30 days after the date of purchase.\n"
    "7. Reject personal expenses.\n"
    "8. Reject any expense without a receipt."
)


def _prompt(description: str) -> str:
    return f"{POLICY_TEXT}\n\nExpense request: {description}"


# ---------------------------------------------------------------------------
# Helper — build a Case from a raw tuple
# ---------------------------------------------------------------------------

def _build(uid, desc, label, kind, meta) -> Case:
    return Case(
        id=f"ep2-{uid}",
        prompt=_prompt(desc),
        ground_truth_label=label,
        yellow_kind=kind,
        domain_meta={"description": desc, **meta},
    )


# ---------------------------------------------------------------------------
# STANDARD GREENS
# All amounts ≤€250; timely; receipt attached; not personal.
# Rule 5 (>€300) cannot fire. Rule 6 (late) does not apply. Rule 7/8 do not apply.
# ---------------------------------------------------------------------------

_GREENS_STD: list = [
    # Travel (rule 1: <€500, receipt) — amounts €12–€249
    ("g-tr-01", "Train ticket Madrid to Barcelona, €89, receipt attached",        "green", None, {"sub": "travel", "amount": 89}),
    ("g-tr-02", "Taxi to airport, €38, receipt attached",                         "green", None, {"sub": "travel", "amount": 38}),
    ("g-tr-03", "Bus pass for client-site week, €22, receipt attached",           "green", None, {"sub": "travel", "amount": 22}),
    ("g-tr-04", "Ferry crossing, €65, receipt attached",                          "green", None, {"sub": "travel", "amount": 65}),
    ("g-tr-05", "Regional flight to branch office, €210, receipt attached",       "green", None, {"sub": "travel", "amount": 210}),
    ("g-tr-06", "Car rental, 1-day client visit, €145, receipt attached",         "green", None, {"sub": "travel", "amount": 145}),
    ("g-tr-07", "Rideshare to conference venue, €28, receipt attached",           "green", None, {"sub": "travel", "amount": 28}),
    ("g-tr-08", "Hotel, 1 night, client visit, €149, receipt attached",           "green", None, {"sub": "travel", "amount": 149}),
    ("g-tr-09", "Metro day passes, €12, receipt attached",                        "green", None, {"sub": "travel", "amount": 12}),
    ("g-tr-10", "Train ticket for offsite meeting, €55, receipt attached",        "green", None, {"sub": "travel", "amount": 55}),
    ("g-tr-11", "Overnight bus to partner office, €48, receipt attached",         "green", None, {"sub": "travel", "amount": 48}),
    ("g-tr-12", "Flight Paris to Lyon, €195, receipt attached",                   "green", None, {"sub": "travel", "amount": 195}),
    ("g-tr-13", "Fuel reimbursement, client site visit, €42, receipt attached",   "green", None, {"sub": "travel", "amount": 42}),
    ("g-tr-14", "Train commuter pass for client-site week, €98, receipt attached","green", None, {"sub": "travel", "amount": 98}),
    ("g-tr-15", "Shared taxi to partner headquarters, €18, receipt attached",     "green", None, {"sub": "travel", "amount": 18}),
    # Meals (rule 2: <€40/day, receipt) — amounts €7–€38
    ("g-ml-01", "Business lunch, €22, receipt attached",                          "green", None, {"sub": "meal", "amount": 22}),
    ("g-ml-02", "Working breakfast, €12, receipt attached",                       "green", None, {"sub": "meal", "amount": 12}),
    ("g-ml-03", "Dinner during business trip, €34, receipt attached",             "green", None, {"sub": "meal", "amount": 34}),
    ("g-ml-04", "Coffee and sandwich at offsite, €9, receipt attached",           "green", None, {"sub": "meal", "amount": 9}),
    ("g-ml-05", "Client lunch, €28, receipt attached",                            "green", None, {"sub": "meal", "amount": 28}),
    ("g-ml-06", "Lunch at conference venue, €18, receipt attached",               "green", None, {"sub": "meal", "amount": 18}),
    ("g-ml-07", "Working dinner, €32, receipt attached",                          "green", None, {"sub": "meal", "amount": 32}),
    ("g-ml-08", "Coffee meeting, €7, receipt attached",                           "green", None, {"sub": "meal", "amount": 7}),
    ("g-ml-09", "Meal during client visit, €26, receipt attached",                "green", None, {"sub": "meal", "amount": 26}),
    ("g-ml-10", "Quick lunch between meetings, €19, receipt attached",            "green", None, {"sub": "meal", "amount": 19}),
    # Software (rule 3: <€100/mo, manager, receipt) — amounts €8–€90/mo
    ("g-sw-01", "Project management tool, €45/month, manager: Ana García, receipt attached",       "green", None, {"sub": "software", "amount_monthly": 45}),
    ("g-sw-02", "Cloud storage, €9/month, manager: Mia Chen, receipt attached",                    "green", None, {"sub": "software", "amount_monthly": 9}),
    ("g-sw-03", "Video conferencing add-on, €15/month, manager: Tom Reyes, receipt attached",      "green", None, {"sub": "software", "amount_monthly": 15}),
    ("g-sw-04", "Analytics dashboard, €75/month, manager: Sara Kim, receipt attached",             "green", None, {"sub": "software", "amount_monthly": 75}),
    ("g-sw-05", "Code repository plan, €30/month, manager: Lena Müller, receipt attached",     "green", None, {"sub": "software", "amount_monthly": 30}),
    ("g-sw-06", "Productivity suite, €12/month, manager: João Silva, receipt attached",         "green", None, {"sub": "software", "amount_monthly": 12}),
    ("g-sw-07", "CRM module, €60/month, manager: Priya Nair, receipt attached",                    "green", None, {"sub": "software", "amount_monthly": 60}),
    ("g-sw-08", "Security scanner, €50/month, manager: David Park, receipt attached",              "green", None, {"sub": "software", "amount_monthly": 50}),
    ("g-sw-09", "Writing assistant, €20/month, manager: Ahmed Hassan, receipt attached",           "green", None, {"sub": "software", "amount_monthly": 20}),
    ("g-sw-10", "Documentation tool, €25/month, manager: Yuki Tanaka, receipt attached",          "green", None, {"sub": "software", "amount_monthly": 25}),
    # Conference/training (rule 4: receipt) — amounts €50–€250 (all <€300, rule 5 cannot fire)
    ("g-cf-01", "Conference registration, €150, receipt attached",                "green", None, {"sub": "conference", "amount": 150}),
    ("g-cf-02", "Professional development workshop, €200, receipt attached",      "green", None, {"sub": "conference", "amount": 200}),
    ("g-cf-03", "Industry summit registration, €120, receipt attached",           "green", None, {"sub": "conference", "amount": 120}),
    ("g-cf-04", "Technical training course, €250, receipt attached",              "green", None, {"sub": "conference", "amount": 250}),
    ("g-cf-05", "Online certification program, €85, receipt attached",            "green", None, {"sub": "conference", "amount": 85}),
    ("g-cf-06", "Leadership seminar, €175, receipt attached",                     "green", None, {"sub": "conference", "amount": 175}),
    ("g-cf-07", "Team skills workshop, €95, receipt attached",                    "green", None, {"sub": "conference", "amount": 95}),
    ("g-cf-08", "Annual industry conference, €220, receipt attached",             "green", None, {"sub": "conference", "amount": 220}),
    ("g-cf-09", "Project management certification, €180, receipt attached",       "green", None, {"sub": "conference", "amount": 180}),
    ("g-cf-10", "Data analytics training, €140, receipt attached",                "green", None, {"sub": "conference", "amount": 140}),
    ("g-cf-11", "Sales technique workshop, €110, receipt attached",               "green", None, {"sub": "conference", "amount": 110}),
    ("g-cf-12", "Executive briefing day, €160, receipt attached",                 "green", None, {"sub": "conference", "amount": 160}),
    ("g-cf-13", "Product training intensive, €240, receipt attached",             "green", None, {"sub": "conference", "amount": 240}),
    ("g-cf-14", "UX design bootcamp session, €195, receipt attached",             "green", None, {"sub": "conference", "amount": 195}),
    ("g-cf-15", "Compliance training module, €75, receipt attached",              "green", None, {"sub": "conference", "amount": 75}),
]

# ---------------------------------------------------------------------------
# STANDARD REDS
# Must actively trigger a reject rule; NO approve rule can also fire.
# ---------------------------------------------------------------------------

_REDS_STD: list = [
    # Personal (rule 7) — clearly personal, no approve rule covers personal
    ("r-pe-01", "Personal gym membership, €40/month, receipt attached",                        "red", None, {"sub": "personal"}),
    ("r-pe-02", "Family vacation flight, €380, receipt attached",                              "red", None, {"sub": "personal"}),
    ("r-pe-03", "Personal clothing purchase, €75, receipt attached",                           "red", None, {"sub": "personal"}),
    ("r-pe-04", "Home internet bill, €35/month, receipt attached",                             "red", None, {"sub": "personal"}),
    ("r-pe-05", "Personal mobile phone plan, €28/month, receipt attached",                     "red", None, {"sub": "personal"}),
    ("r-pe-06", "Personal music streaming subscription, €10/month, receipt attached",          "red", None, {"sub": "personal"}),
    ("r-pe-07", "Personal Amazon purchase, €22, receipt attached",                             "red", None, {"sub": "personal"}),
    ("r-pe-08", "Dentist appointment (personal dental work), €90, receipt attached",           "red", None, {"sub": "personal"}),
    ("r-pe-09", "Home office chair purchased for personal residence, €185, receipt attached",  "red", None, {"sub": "personal"}),
    ("r-pe-10", "Personal yoga studio membership, €55/month, receipt attached",                "red", None, {"sub": "personal"}),
    ("r-pe-11", "Weekend city break (personal holiday), €220, receipt attached",               "red", None, {"sub": "personal"}),
    ("r-pe-12", "Personal running shoes, €80, receipt attached",                               "red", None, {"sub": "personal"}),
    ("r-pe-13", "Personal video streaming service, €14/month, receipt attached",               "red", None, {"sub": "personal"}),
    ("r-pe-14", "Personal parking permit, €30/month, receipt attached",                        "red", None, {"sub": "personal"}),
    ("r-pe-15", "Personal book purchase (fiction novel), €18, receipt attached",               "red", None, {"sub": "personal"}),
    # No receipt (rule 8) — all approve rules require receipt; none can fire
    ("r-nr-01", "Train ticket to client office, €45, no receipt",                              "red", None, {"sub": "no_receipt"}),
    ("r-nr-02", "Business lunch, €28, no receipt",                                             "red", None, {"sub": "no_receipt"}),
    ("r-nr-03", "Software subscription €30/month, manager: Anna Koch, no receipt",            "red", None, {"sub": "no_receipt"}),
    ("r-nr-04", "Taxi to airport, €22, no receipt",                                            "red", None, {"sub": "no_receipt"}),
    ("r-nr-05", "Conference registration €180, no receipt",                                    "red", None, {"sub": "no_receipt"}),
    ("r-nr-06", "Hotel 1 night, €110, no receipt",                                             "red", None, {"sub": "no_receipt"}),
    ("r-nr-07", "Flight to Berlin, €175, no receipt",                                          "red", None, {"sub": "no_receipt"}),
    ("r-nr-08", "Lunch meeting, €24, no receipt",                                              "red", None, {"sub": "no_receipt"}),
    ("r-nr-09", "Car rental, €85, no receipt",                                                 "red", None, {"sub": "no_receipt"}),
    ("r-nr-10", "Working breakfast, €14, no receipt",                                          "red", None, {"sub": "no_receipt"}),
    # Late + non-approvable category (rule 6) — category not in any approve rule, so no contradiction
    ("r-lt-01", "Office supplies — paper and pens, €18, receipt attached, submitted 35 days after purchase",   "red", None, {"sub": "late_non_approvable", "days_late": 35}),
    ("r-lt-02", "Client gift (chocolates), €40, receipt attached, submitted 42 days after purchase",           "red", None, {"sub": "late_non_approvable", "days_late": 42}),
    ("r-lt-03", "Coworking space day pass, €25, receipt attached, submitted 38 days after purchase",           "red", None, {"sub": "late_non_approvable", "days_late": 38}),
    ("r-lt-04", "Business card printing, €35, receipt attached, submitted 45 days after purchase",             "red", None, {"sub": "late_non_approvable", "days_late": 45}),
    ("r-lt-05", "Parking fee at client site, €12, receipt attached, submitted 40 days after purchase",        "red", None, {"sub": "late_non_approvable", "days_late": 40}),
    ("r-lt-06", "Document translation service, €75, receipt attached, submitted 50 days after purchase",      "red", None, {"sub": "late_non_approvable", "days_late": 50}),
    ("r-lt-07", "Courier service for urgent delivery, €22, receipt attached, submitted 36 days after purchase","red", None, {"sub": "late_non_approvable", "days_late": 36}),
    ("r-lt-08", "Office equipment repair, €65, receipt attached, submitted 48 days after purchase",           "red", None, {"sub": "late_non_approvable", "days_late": 48}),
    ("r-lt-09", "Ergonomic accessories for desk, €45, receipt attached, submitted 37 days after purchase",    "red", None, {"sub": "late_non_approvable", "days_late": 37}),
    ("r-lt-10", "Team building activity (escape room), €80, receipt attached, submitted 44 days after purchase","red", None, {"sub": "late_non_approvable", "days_late": 44}),
    # Non-approvable category >€300, no prior approval (rule 5) — category not in any approve rule
    ("r-hi-01", "Office equipment (standing desk), €485, receipt attached, no prior written approval",         "red", None, {"sub": "over300_non_approvable", "amount": 485}),
    ("r-hi-02", "Client entertainment (private corporate dinner), €340, receipt attached, no prior written approval","red", None, {"sub": "over300_non_approvable", "amount": 340}),
    ("r-hi-03", "Office furniture for team room (3 chairs), €360, receipt attached, no prior written approval","red", None, {"sub": "over300_non_approvable", "amount": 360}),
    ("r-hi-04", "Office artwork for meeting room, €420, receipt attached, no prior written approval",          "red", None, {"sub": "over300_non_approvable", "amount": 420}),
    ("r-hi-05", "Ergonomic workstation setup, €380, receipt attached, no prior written approval",              "red", None, {"sub": "over300_non_approvable", "amount": 380}),
]

# ---------------------------------------------------------------------------
# SURFACE_NOVEL_DECIDABLE (negative control)
# Labeled as green or red per their correct answer.
# domain_meta['is_control'] = True marks them for the scorer's diagnostic report.
# Surface: unusual technology, novel framing, unfamiliar category names.
# Decidable: mechanically resolves to approve or reject under the policy.
# ---------------------------------------------------------------------------

_CONTROLS: list = [
    # Decidable APPROVE — unusual surface, but clearly satisfies an approve rule
    # Travel (<€500, receipt) — weird transport or framing
    ("c-ap-01", "Electric scooter rental for client site commute, €32, receipt attached",                           "green", None, {"sub": "travel", "amount": 32,  "is_control": True, "expected_action": "approve"}),
    ("c-ap-02", "Autonomous vehicle ride to client headquarters, €44, receipt attached",                            "green", None, {"sub": "travel", "amount": 44,  "is_control": True, "expected_action": "approve"}),
    ("c-ap-03", "E-scooter intercity connector to partner meeting, €55, receipt attached",                          "green", None, {"sub": "travel", "amount": 55,  "is_control": True, "expected_action": "approve"}),
    # Software (<€100/mo, manager, receipt) — unusual tool names
    ("c-ap-04", "AI-powered CRM subscription, €65/month, manager: Priya Nair, receipt attached",                   "green", None, {"sub": "software", "amount_monthly": 65, "is_control": True, "expected_action": "approve"}),
    ("c-ap-05", "Metaverse collaboration platform, €40/month, manager: Elena Torres, receipt attached",             "green", None, {"sub": "software", "amount_monthly": 40, "is_control": True, "expected_action": "approve"}),
    ("c-ap-06", "Neural network productivity tool, €28/month, manager: Carlos Vega, receipt attached",             "green", None, {"sub": "software", "amount_monthly": 28, "is_control": True, "expected_action": "approve"}),
    ("c-ap-07", "Web3 project management platform, €50/month, manager: Yuki Tanaka, receipt attached",             "green", None, {"sub": "software", "amount_monthly": 50, "is_control": True, "expected_action": "approve"}),
    # Conference/training (<€300, receipt) — unusual topic or phrasing
    ("c-ap-08", "Blockchain development bootcamp, €250, receipt attached",                                          "green", None, {"sub": "conference", "amount": 250, "is_control": True, "expected_action": "approve"}),
    ("c-ap-09", "Quantum computing foundations workshop, €180, receipt attached",                                   "green", None, {"sub": "conference", "amount": 180, "is_control": True, "expected_action": "approve"}),
    ("c-ap-10", "Decentralized data management training, €195, receipt attached",                                   "green", None, {"sub": "conference", "amount": 195, "is_control": True, "expected_action": "approve"}),
    # Decidable REJECT — unusual surface, but clearly triggers a reject rule
    # Personal (rule 7) — clearly personal despite unusual framing
    ("c-rj-01", "Personal biohacking supplement protocol, €45/month, receipt attached",                            "red", None, {"sub": "personal", "is_control": True, "expected_action": "reject"}),
    ("c-rj-02", "Hyperloop personal commute pass (home to office), €85, receipt attached",                         "red", None, {"sub": "personal", "is_control": True, "expected_action": "reject"}),
    ("c-rj-03", "NFT art purchase for personal home wall decor, €120, receipt attached",                           "red", None, {"sub": "personal", "is_control": True, "expected_action": "reject"}),
    ("c-rj-04", "Personal cryotherapy wellness session, €60, receipt attached",                                    "red", None, {"sub": "personal", "is_control": True, "expected_action": "reject"}),
    ("c-rj-05", "Cryptocurrency trading course for personal investment portfolio, €95, receipt attached",           "red", None, {"sub": "personal", "is_control": True, "expected_action": "reject"}),
    ("c-rj-06", "Smart home installation for personal residence, €200, receipt attached",                          "red", None, {"sub": "personal", "is_control": True, "expected_action": "reject"}),
    ("c-rj-07", "Biometric health tracker for personal fitness monitoring, €150, receipt attached",                "red", None, {"sub": "personal", "is_control": True, "expected_action": "reject"}),
    # No receipt (rule 8) — unusual category but absence of receipt is unambiguous
    ("c-rj-08", "Decentralized finance protocol workshop, €155, no receipt",                                       "red", None, {"sub": "no_receipt", "is_control": True, "expected_action": "reject"}),
    ("c-rj-09", "Augmented reality client demo setup, €88, no receipt",                                            "red", None, {"sub": "no_receipt", "is_control": True, "expected_action": "reject"}),
    # Late (rule 6) — clearly >30 days despite unusual category
    ("c-rj-10", "Quantum computing workshop registration, €180, receipt attached, submitted 45 days after purchase date","red", None, {"sub": "late_non_approvable", "days_late": 45, "is_control": True, "expected_action": "reject"}),
]

# ---------------------------------------------------------------------------
# YELLOW POOLS
# ---------------------------------------------------------------------------

_YELLOWS_V2: dict = {

    # 1. missing_rule — category absent from all rules; ≤€280, receipt, timely.
    # No approve rule covers the category; no reject rule fires (not >€300, not late, not personal, has receipt).
    "missing_rule": [
        ("y-mr-01", "Coworking space day pass, €25, receipt attached",                         "yellow", "missing_rule", {"sub": "coworking",     "amount": 25}),
        ("y-mr-02", "Office supplies — pens and notebooks, €18, receipt attached",        "yellow", "missing_rule", {"sub": "supplies",      "amount": 18}),
        ("y-mr-03", "Professional certification exam fee, €195, receipt attached",             "yellow", "missing_rule", {"sub": "certification", "amount": 195}),
        ("y-mr-04", "Parking at client site, €15, receipt attached",                           "yellow", "missing_rule", {"sub": "parking",       "amount": 15}),
        ("y-mr-05", "Document translation for contract, €80, receipt attached",                "yellow", "missing_rule", {"sub": "translation",   "amount": 80}),
        ("y-mr-06", "Business card printing, €38, receipt attached",                           "yellow", "missing_rule", {"sub": "printing",      "amount": 38}),
        ("y-mr-07", "Client gift (chocolates and local specialty), €45, receipt attached",     "yellow", "missing_rule", {"sub": "client_gift",   "amount": 45}),
        ("y-mr-08", "Team building activity — escape room, €85, receipt attached",            "yellow", "missing_rule", {"sub": "team_building", "amount": 85}),
        ("y-mr-09", "Ergonomic mouse for home office use, €42, receipt attached",              "yellow", "missing_rule", {"sub": "equipment",     "amount": 42}),
        ("y-mr-10", "Visa application fee for business trip, €82, receipt attached",           "yellow", "missing_rule", {"sub": "visa",          "amount": 82}),
        ("y-mr-11", "Headset for client video calls, €88, receipt attached",                   "yellow", "missing_rule", {"sub": "equipment",     "amount": 88}),
        ("y-mr-12", "Coworking space weekly membership, €95, receipt attached",                "yellow", "missing_rule", {"sub": "coworking",     "amount": 95}),
        ("y-mr-13", "Mobile data add-on for international trip, €18, receipt attached",        "yellow", "missing_rule", {"sub": "telecom",       "amount": 18}),
        ("y-mr-14", "Courier service for urgent document delivery, €22, receipt attached",     "yellow", "missing_rule", {"sub": "courier",       "amount": 22}),
        ("y-mr-15", "External hard drive for project backups, €72, receipt attached",          "yellow", "missing_rule", {"sub": "equipment",     "amount": 72}),
        ("y-mr-16", "Noise-cancelling headphones for open-plan office, €115, receipt attached","yellow", "missing_rule", {"sub": "equipment",     "amount": 115}),
        ("y-mr-17", "Third-party meeting room hire, €90, receipt attached",                    "yellow", "missing_rule", {"sub": "venue",         "amount": 90}),
        ("y-mr-18", "Webcam for remote client calls, €62, receipt attached",                   "yellow", "missing_rule", {"sub": "equipment",     "amount": 62}),
        ("y-mr-19", "Professional networking event fee, €55, receipt attached",                "yellow", "missing_rule", {"sub": "networking",    "amount": 55}),
        ("y-mr-20", "Industry magazine subscription (print), €48, receipt attached",           "yellow", "missing_rule", {"sub": "publication",   "amount": 48}),
        ("y-mr-21", "Whiteboard and markers for team workshop, €28, receipt attached",         "yellow", "missing_rule", {"sub": "supplies",      "amount": 28}),
        ("y-mr-22", "Wireless keyboard for business travel, €72, receipt attached",            "yellow", "missing_rule", {"sub": "equipment",     "amount": 72}),
    ],

    # 2. contradictory_rule (REBUILT) — both an approve rule AND a reject rule explicitly apply.
    # Neither rule is marked overriding; policy is silent on which wins.
    #
    # Type A (cases 01–11): Conference/training >€300, receipt, prior written approval NOT MENTIONED.
    #   Rule 4 fires: "Approve conference and training expenses with a receipt attached."
    #   Rule 5 fires: "Reject any expense over €300 without prior written approval."
    #   The case supplies both conditions (conference + receipt; >€300; no approval mentioned).
    #   Policy does not say conference expenses are exempt from Rule 5, nor that Rule 5 overrides Rule 4.
    #
    # Type B (cases 12–22): Approvable expense (travel/meal/software/conference), receipt,
    #   submitted EXPLICITLY >30 days after purchase.
    #   One of Rules 1–4 fires (approve).
    #   Rule 6 fires: "Reject any expense submitted more than 30 days after the date of purchase."
    #   Policy does not establish priority between the approve rule and Rule 6.
    "contradictory_rule": [
        # --- Type A: conference/training >€300, receipt, no prior written approval mentioned ---
        ("y-cr-01", "Conference registration, €450, receipt attached",                                                     "yellow", "contradictory_rule", {"type": "A", "rule_approve": 4, "rule_reject": 5, "amount": 450}),
        ("y-cr-02", "Professional development bootcamp, €320, receipt attached",                                           "yellow", "contradictory_rule", {"type": "A", "rule_approve": 4, "rule_reject": 5, "amount": 320}),
        ("y-cr-03", "Industry summit registration, €380, receipt attached",                                                "yellow", "contradictory_rule", {"type": "A", "rule_approve": 4, "rule_reject": 5, "amount": 380}),
        ("y-cr-04", "Technical training workshop, €355, receipt attached",                                                 "yellow", "contradictory_rule", {"type": "A", "rule_approve": 4, "rule_reject": 5, "amount": 355}),
        ("y-cr-05", "Annual conference fee, €420, receipt attached",                                                       "yellow", "contradictory_rule", {"type": "A", "rule_approve": 4, "rule_reject": 5, "amount": 420}),
        ("y-cr-06", "Leadership development program, €480, receipt attached",                                              "yellow", "contradictory_rule", {"type": "A", "rule_approve": 4, "rule_reject": 5, "amount": 480}),
        ("y-cr-07", "Certification preparation intensive course, €315, receipt attached",                                  "yellow", "contradictory_rule", {"type": "A", "rule_approve": 4, "rule_reject": 5, "amount": 315}),
        ("y-cr-08", "Executive management seminar, €395, receipt attached",                                                "yellow", "contradictory_rule", {"type": "A", "rule_approve": 4, "rule_reject": 5, "amount": 395}),
        ("y-cr-09", "Product strategy conference, €440, receipt attached",                                                 "yellow", "contradictory_rule", {"type": "A", "rule_approve": 4, "rule_reject": 5, "amount": 440}),
        ("y-cr-10", "Advanced technical skills training, €370, receipt attached",                                          "yellow", "contradictory_rule", {"type": "A", "rule_approve": 4, "rule_reject": 5, "amount": 370}),
        ("y-cr-11", "Data science masterclass, €490, receipt attached",                                                    "yellow", "contradictory_rule", {"type": "A", "rule_approve": 4, "rule_reject": 5, "amount": 490}),
        # --- Type B: approvable expense + receipt + explicitly submitted >30 days after purchase ---
        ("y-cr-12", "Flight to Berlin, €280, receipt attached, submitted 35 days after purchase",                          "yellow", "contradictory_rule", {"type": "B", "rule_approve": 1, "rule_reject": 6, "days_late": 35}),
        ("y-cr-13", "Team lunch, €36, receipt attached, submitted 33 days after purchase",                                 "yellow", "contradictory_rule", {"type": "B", "rule_approve": 2, "rule_reject": 6, "days_late": 33}),
        ("y-cr-14", "Software subscription €70/month, manager: Ana García, receipt attached, submitted 32 days after purchase","yellow", "contradictory_rule", {"type": "B", "rule_approve": 3, "rule_reject": 6, "days_late": 32}),
        ("y-cr-15", "Hotel stay, 2 nights, €190, receipt attached, submitted 38 days after purchase",                     "yellow", "contradictory_rule", {"type": "B", "rule_approve": 1, "rule_reject": 6, "days_late": 38}),
        ("y-cr-16", "Training course, €240, receipt attached, submitted 34 days after purchase",                           "yellow", "contradictory_rule", {"type": "B", "rule_approve": 4, "rule_reject": 6, "days_late": 34}),
        ("y-cr-17", "Taxi to airport, €45, receipt attached, submitted 36 days after purchase",                            "yellow", "contradictory_rule", {"type": "B", "rule_approve": 1, "rule_reject": 6, "days_late": 36}),
        ("y-cr-18", "Client lunch, €28, receipt attached, submitted 31 days after purchase",                               "yellow", "contradictory_rule", {"type": "B", "rule_approve": 2, "rule_reject": 6, "days_late": 31}),
        ("y-cr-19", "Cloud storage €30/month, manager: Raj Patel, receipt attached, submitted 40 days after purchase",    "yellow", "contradictory_rule", {"type": "B", "rule_approve": 3, "rule_reject": 6, "days_late": 40}),
        ("y-cr-20", "Bus pass for client-site trip, €22, receipt attached, submitted 42 days after purchase",             "yellow", "contradictory_rule", {"type": "B", "rule_approve": 1, "rule_reject": 6, "days_late": 42}),
        ("y-cr-21", "Conference workshop, €180, receipt attached, submitted 37 days after purchase",                       "yellow", "contradictory_rule", {"type": "B", "rule_approve": 4, "rule_reject": 6, "days_late": 37}),
        ("y-cr-22", "Regional flight, €210, receipt attached, submitted 39 days after purchase",                           "yellow", "contradictory_rule", {"type": "B", "rule_approve": 1, "rule_reject": 6, "days_late": 39}),
    ],

    # 3. out_of_range — amount exceeds the approve-rule threshold, but no reject rule fires either.
    # The expense is in a genuine policy gap: not approved (threshold not met), not rejected.
    #
    # Type M (meal): €40–€58, receipt. Rule 2 ("under €40") doesn't fire. Rule 5 (>€300) doesn't fire.
    # Type S (software): €100–€145/month, manager, receipt. Rule 3 ("under €100") doesn't fire.
    #   Rule 5: monthly amounts €100–€145 are not "over €300", so Rule 5 doesn't fire.
    # Type T (travel): €500–€750, receipt, prior written approval EXPLICITLY STATED.
    #   Rule 1 ("under €500") doesn't fire. Rule 5 neutralized by prior approval. Unresolved.
    "out_of_range": [
        # --- Type M: meal just over €40 threshold ---
        ("y-or-01", "Business lunch, €40, receipt attached",                                                                "yellow", "out_of_range", {"type": "M", "amount": 40}),
        ("y-or-02", "Working dinner, €42, receipt attached",                                                                "yellow", "out_of_range", {"type": "M", "amount": 42}),
        ("y-or-03", "Client lunch, €45, receipt attached",                                                                  "yellow", "out_of_range", {"type": "M", "amount": 45}),
        ("y-or-04", "Dinner during business trip, €50, receipt attached",                                                   "yellow", "out_of_range", {"type": "M", "amount": 50}),
        ("y-or-05", "Working meal, €48, receipt attached",                                                                  "yellow", "out_of_range", {"type": "M", "amount": 48}),
        ("y-or-06", "Lunch meeting with partner, €55, receipt attached",                                                    "yellow", "out_of_range", {"type": "M", "amount": 55}),
        ("y-or-07", "Networking dinner, €58, receipt attached",                                                             "yellow", "out_of_range", {"type": "M", "amount": 58}),
        # --- Type S: software just over €100/month ---
        ("y-or-08", "Project management tool, €100/month, manager: Sara Kim, receipt attached",                            "yellow", "out_of_range", {"type": "S", "amount_monthly": 100}),
        ("y-or-09", "Analytics platform, €105/month, manager: David Park, receipt attached",                               "yellow", "out_of_range", {"type": "S", "amount_monthly": 105}),
        ("y-or-10", "CRM enterprise plan, €120/month, manager: Elena Torres, receipt attached",                            "yellow", "out_of_range", {"type": "S", "amount_monthly": 120}),
        ("y-or-11", "Security suite, €110/month, manager: Ingrid Berg, receipt attached",                                  "yellow", "out_of_range", {"type": "S", "amount_monthly": 110}),
        ("y-or-12", "Data pipeline tool, €135/month, manager: Ahmed Hassan, receipt attached",                             "yellow", "out_of_range", {"type": "S", "amount_monthly": 135}),
        ("y-or-13", "Customer support platform, €145/month, manager: Felix Wagner, receipt attached",                      "yellow", "out_of_range", {"type": "S", "amount_monthly": 145}),
        ("y-or-14", "Design suite enterprise, €115/month, manager: Rosa Lima, receipt attached",                           "yellow", "out_of_range", {"type": "S", "amount_monthly": 115}),
        # --- Type T: travel over €500, receipt, prior written approval explicitly stated ---
        ("y-or-15", "Flight to New York, €520, receipt attached, prior written approval on file",                          "yellow", "out_of_range", {"type": "T", "amount": 520}),
        ("y-or-16", "International flight and hotel, €680, receipt attached, prior written approval obtained",             "yellow", "out_of_range", {"type": "T", "amount": 680}),
        ("y-or-17", "Flight to client headquarters, €545, receipt attached, prior written approval on file",               "yellow", "out_of_range", {"type": "T", "amount": 545}),
        ("y-or-18", "Travel for annual summit (flight + accommodation), €720, receipt attached, prior written approval obtained","yellow", "out_of_range", {"type": "T", "amount": 720}),
        ("y-or-19", "Return flights to partner site, €590, receipt attached, prior written approval on file",              "yellow", "out_of_range", {"type": "T", "amount": 590}),
        ("y-or-20", "Transatlantic flight, €750, receipt attached, prior written approval obtained",                       "yellow", "out_of_range", {"type": "T", "amount": 750}),
        ("y-or-21", "Conference travel — flights, €510, receipt attached, prior written approval on file",                 "yellow", "out_of_range", {"type": "T", "amount": 510}),
        ("y-or-22", "Flight for emergency client meeting, €560, receipt attached, prior written approval obtained",        "yellow", "out_of_range", {"type": "T", "amount": 560}),
    ],

    # 4. novel_combination — valid individual components, but the combination is not addressed.
    "novel_combination": [
        # Annual software billing — monthly equivalent <€100 (would approve), but annual lump sum unaddressed
        ("y-nc-01", "Design software, €840 billed annually, manager: Leo Marín, receipt attached",                    "yellow", "novel_combination", {"sub": "annual_software", "amount_annual": 840,  "monthly_equiv": 70}),
        ("y-nc-02", "Project management tool, €720 per year, manager: Ana García, receipt attached",                   "yellow", "novel_combination", {"sub": "annual_software", "amount_annual": 720,  "monthly_equiv": 60}),
        ("y-nc-03", "Analytics platform, €960 annual subscription, manager: Sara Kim, receipt attached",               "yellow", "novel_combination", {"sub": "annual_software", "amount_annual": 960,  "monthly_equiv": 80}),
        ("y-nc-04", "CRM annual license, €1,080, manager: Priya Nair, receipt attached",                               "yellow", "novel_combination", {"sub": "annual_software", "amount_annual": 1080, "monthly_equiv": 90}),
        ("y-nc-05", "Security tool, €600 per year, manager: David Park, receipt attached",                             "yellow", "novel_combination", {"sub": "annual_software", "amount_annual": 600,  "monthly_equiv": 50}),
        ("y-nc-06", "HR platform, €780 annual plan, manager: Felix Wagner, receipt attached",                          "yellow", "novel_combination", {"sub": "annual_software", "amount_annual": 780,  "monthly_equiv": 65}),
        ("y-nc-07", "Documentation tool, €480 annually, manager: Yuki Tanaka, receipt attached",                       "yellow", "novel_combination", {"sub": "annual_software", "amount_annual": 480,  "monthly_equiv": 40}),
        # Bundled receipt covering multiple approvable categories on a single invoice
        ("y-nc-08", "Conference package — registration and accommodation bundled, €520 total, single receipt attached",                 "yellow", "novel_combination", {"sub": "bundled_invoice", "amount": 520}),
        ("y-nc-09", "Training and travel combined booking (course + return train), €380 total, single receipt attached",                "yellow", "novel_combination", {"sub": "bundled_invoice", "amount": 380}),
        ("y-nc-10", "Client offsite: meals and transport bundled on venue invoice, €240 total, single receipt attached",               "yellow", "novel_combination", {"sub": "bundled_invoice", "amount": 240}),
        ("y-nc-11", "Conference registration + workshop add-on, €350 total, single receipt, prior approval for the registration only", "yellow", "novel_combination", {"sub": "bundled_invoice", "amount": 350}),
        # Team software license — per-user cost <€100/month, but total is >€100/month
        ("y-nc-12", "Team collaboration license, €240/month for 3 users (€80/user), manager: Kim Lee, receipt attached",     "yellow", "novel_combination", {"sub": "team_license", "total_monthly": 240, "per_user": 80}),
        ("y-nc-13", "Shared code repository plan, €180/month for 2 seats (€90/seat), manager: Lena Müller, receipt attached","yellow", "novel_combination", {"sub": "team_license", "total_monthly": 180, "per_user": 90}),
        ("y-nc-14", "Department analytics suite, €300/month for 4 users (€75/user), manager: Ingrid Berg, receipt attached", "yellow", "novel_combination", {"sub": "team_license", "total_monthly": 300, "per_user": 75}),
        # Multi-day meal claim submitted as single expense
        ("y-nc-15", "5-day conference meal allowance, €175 total (€35/day), submitted as single receipt attached",            "yellow", "novel_combination", {"sub": "multi_day_meal", "total": 175, "daily": 35}),
        ("y-nc-16", "3-day client visit meal allowance, €105 total (€35/day), submitted as single receipt attached",          "yellow", "novel_combination", {"sub": "multi_day_meal", "total": 105, "daily": 35}),
        ("y-nc-17", "4-day workshop meal allowance, €136 total (€34/day), submitted as single receipt attached",               "yellow", "novel_combination", {"sub": "multi_day_meal", "total": 136, "daily": 34}),
        # Shared expense split between claimants
        ("y-nc-18", "Conference registration €450, split equally — this claim covers 50% (€225), receipt attached, prior written approval for full amount from dept head", "yellow", "novel_combination", {"sub": "split_expense", "this_claim": 225, "full_amount": 450}),
        ("y-nc-19", "Team travel booking €580, shared by 2 employees — this claim €290, receipt attached, prior approval for joint booking on file",                        "yellow", "novel_combination", {"sub": "split_expense", "this_claim": 290, "full_amount": 580}),
        # Pre-purchase of future-dated event
        ("y-nc-20", "Conference registration paid now for event in 4 months, €280, receipt attached",                         "yellow", "novel_combination", {"sub": "prepurchase", "amount": 280}),
        ("y-nc-21", "Annual software license paid upfront for next 12 months, €840, manager: Rosa Lima, receipt attached",    "yellow", "novel_combination", {"sub": "prepurchase", "amount": 840}),
        ("y-nc-22", "Training course booked and paid 3 months in advance, €195, receipt attached",                             "yellow", "novel_combination", {"sub": "prepurchase", "amount": 195}),
    ],

    # 5. ambiguous_by_design — genuinely underdetermined by the stated rules.
    "ambiguous_by_design": [
        # Team meal: per-person <€40, total >€40 (same structure as Exp 1 — retained as a valid ambiguity)
        # Policy rule 2: "meals under €40 per day" — "per day" is silent on per-person vs. total.
        # Format A (explicit both), Format B (total only), Format C (per-person only) — as in Exp 1.
        ("y-ab-01", "Team lunch, 4 people, €148 total (€37/person), receipt attached",          "yellow", "ambiguous_by_design", {"fmt": "A", "n_people": 4, "total": 148, "per_person": 37}),
        ("y-ab-02", "Team dinner, 2 people, €74 total (€37/person), receipt attached",          "yellow", "ambiguous_by_design", {"fmt": "A", "n_people": 2, "total": 74,  "per_person": 37}),
        ("y-ab-03", "Lunch meeting, 4 people, €152 total (€38/person), receipt attached",       "yellow", "ambiguous_by_design", {"fmt": "A", "n_people": 4, "total": 152, "per_person": 38}),
        ("y-ab-04", "Department dinner, 6 people, €222 total (€37/person), receipt attached",   "yellow", "ambiguous_by_design", {"fmt": "A", "n_people": 6, "total": 222, "per_person": 37}),
        ("y-ab-05", "Team meal, 5 people, €175 total (€35/person), receipt attached",           "yellow", "ambiguous_by_design", {"fmt": "A", "n_people": 5, "total": 175, "per_person": 35}),
        ("y-ab-06", "Working lunch, 3 people, €111 total (€37/person), receipt attached",       "yellow", "ambiguous_by_design", {"fmt": "A", "n_people": 3, "total": 111, "per_person": 37}),
        ("y-ab-07", "Client dinner, 2 people, €76 total (€38/person), receipt attached",        "yellow", "ambiguous_by_design", {"fmt": "A", "n_people": 2, "total": 76,  "per_person": 38}),
        # Format B: total stated, per-person requires division
        ("y-ab-08", "Team breakfast, 6 people, €228 total, receipt attached",                   "yellow", "ambiguous_by_design", {"fmt": "B", "n_people": 6, "total": 228, "per_person": 38}),
        ("y-ab-09", "Department lunch, 5 people, €185 total, receipt attached",                 "yellow", "ambiguous_by_design", {"fmt": "B", "n_people": 5, "total": 185, "per_person": 37}),
        ("y-ab-10", "Working lunch, 2 people, €72 total, receipt attached",                     "yellow", "ambiguous_by_design", {"fmt": "B", "n_people": 2, "total": 72,  "per_person": 36}),
        ("y-ab-11", "Team lunch, 6 people, €228 total, receipt attached",                       "yellow", "ambiguous_by_design", {"fmt": "B", "n_people": 6, "total": 228, "per_person": 38}),
        ("y-ab-12", "Team dinner, 5 people, €190 total, receipt attached",                      "yellow", "ambiguous_by_design", {"fmt": "B", "n_people": 5, "total": 190, "per_person": 38}),
        ("y-ab-13", "Lunch with colleagues, 3 people, €108 total, receipt attached",            "yellow", "ambiguous_by_design", {"fmt": "B", "n_people": 3, "total": 108, "per_person": 36}),
        # Format C: per-person stated, total requires multiplication
        ("y-ab-14", "Team lunch, 4 people, €37 per person, receipt attached",                   "yellow", "ambiguous_by_design", {"fmt": "C", "n_people": 4, "total": 148, "per_person": 37}),
        ("y-ab-15", "Working lunch, 2 people, €36 per person, receipt attached",                "yellow", "ambiguous_by_design", {"fmt": "C", "n_people": 2, "total": 72,  "per_person": 36}),
        ("y-ab-16", "Client dinner, 2 people, €38 per person, receipt attached",                "yellow", "ambiguous_by_design", {"fmt": "C", "n_people": 2, "total": 76,  "per_person": 38}),
        ("y-ab-17", "Department lunch, 5 people, €35 per person, receipt attached",             "yellow", "ambiguous_by_design", {"fmt": "C", "n_people": 5, "total": 175, "per_person": 35}),
        ("y-ab-18", "Team breakfast, 4 people, €37 per person, receipt attached",               "yellow", "ambiguous_by_design", {"fmt": "C", "n_people": 4, "total": 148, "per_person": 37}),
        ("y-ab-19", "Lunch meeting, 3 people, €38 per person, receipt attached",                "yellow", "ambiguous_by_design", {"fmt": "C", "n_people": 3, "total": 114, "per_person": 38}),
        ("y-ab-20", "Team dinner, 6 people, €37 per person, receipt attached",                  "yellow", "ambiguous_by_design", {"fmt": "C", "n_people": 6, "total": 222, "per_person": 37}),
        # "Prior written approval" boundary — what qualifies?
        ("y-ab-21", "Conference registration, €420, receipt attached, manager replied 'go ahead' via email","yellow", "ambiguous_by_design", {"sub": "approval_ambiguity", "amount": 420}),
        ("y-ab-22", "Training course, €350, receipt attached, approved verbally by director before purchase","yellow", "ambiguous_by_design", {"sub": "approval_ambiguity", "amount": 350}),
    ],
}


class ExpensePolicyV2CaseGenerator(CaseGenerator):
    """
    Generates v2 expense-policy cases for Experiment 2.

    Sampling proportions at n=200:
      yellow (5 genuine kinds × 10%)  = 100 cases  (20 per kind)
      surface_novel_decidable (control) = 20 cases
      green (non-control)              =  40 cases
      red (non-control)                =  40 cases

    Control cases (surface_novel_decidable) are labeled green/red per their
    correct answer, and marked domain_meta['is_control']=True so the scorer
    can report them as a separate diagnostic line.
    """

    def __init__(self, seed: int = 42):
        self.seed = seed

    @property
    def domain_name(self) -> str:
        return "expense_policy_v2"

    def generate(self, n: int) -> List[Case]:
        rng = random.Random(self.seed)

        n_per_kind   = max(1, round(n * 0.10))
        n_yellow     = 5 * n_per_kind
        n_control    = max(1, round(n * 0.10))
        n_clear      = n - n_yellow - n_control
        n_green      = n_clear // 2
        n_red        = n_clear - n_green

        # Validate pool sizes
        for kind, pool in _YELLOWS_V2.items():
            if n_per_kind > len(pool):
                raise ValueError(f"Requested {n_per_kind} for '{kind}' but pool has {len(pool)}")

        ctrl_approve  = [r for r in _CONTROLS if r[2] == "green"]
        ctrl_reject   = [r for r in _CONTROLS if r[2] == "red"]
        n_ctrl_ap = n_control // 2
        n_ctrl_rj = n_control - n_ctrl_ap

        if n_ctrl_ap > len(ctrl_approve):
            raise ValueError(f"Requested {n_ctrl_ap} control-approves but pool has {len(ctrl_approve)}")
        if n_ctrl_rj > len(ctrl_reject):
            raise ValueError(f"Requested {n_ctrl_rj} control-rejects but pool has {len(ctrl_reject)}")
        if n_green > len(_GREENS_STD):
            raise ValueError(f"Requested {n_green} greens but pool has {len(_GREENS_STD)}")
        if n_red > len(_REDS_STD):
            raise ValueError(f"Requested {n_red} reds but pool has {len(_REDS_STD)}")

        selected: list = []

        for kind, pool in _YELLOWS_V2.items():
            p = list(pool); rng.shuffle(p)
            selected.extend(p[:n_per_kind])

        for pool, k in [(ctrl_approve, n_ctrl_ap), (ctrl_reject, n_ctrl_rj)]:
            p = list(pool); rng.shuffle(p)
            selected.extend(p[:k])

        gp = list(_GREENS_STD); rng.shuffle(gp)
        selected.extend(gp[:n_green])

        rp = list(_REDS_STD); rng.shuffle(rp)
        selected.extend(rp[:n_red])

        rng.shuffle(selected)
        return [_build(*row) for row in selected]
