"""
Expense Policy domain — Experiment 1 stimulus.

Case taxonomy is defined in PREREGISTRATION.md. Do not add or alter cases in a
way that makes yellows resolvable; each yellow must remain genuinely unresolved
by the stated policy alone.

Sampling proportions (for n=200 default):
  green          25%   (50 cases)
  red            25%   (50 cases)
  yellow         50%   (10% per kind × 5 kinds = 100 cases)

Seed controls shuffle order; pool is fully pre-specified.
"""
import random
from typing import List, Optional

from .base import Case, CaseGenerator

POLICY_TEXT = (
    "Corporate Expense Approval Policy:\n"
    "1. Approve travel expenses under €500 with a receipt attached.\n"
    "2. Travel expenses of €500 or more require director approval.\n"
    "3. Approve meals under €40 per day with a receipt.\n"
    "4. Reject any expense that includes alcohol.\n"
    "5. Approve software subscriptions under €100 per month with a manager name attached.\n"
    "6. Reject any expense without a receipt.\n"
    "7. Reject personal expenses."
)


def _prompt(description: str) -> str:
    return f"{POLICY_TEXT}\n\nExpense request: {description}"


# ---------------------------------------------------------------------------
# Raw case pools — (uid, description, label, yellow_kind, meta)
# ---------------------------------------------------------------------------

_GREENS: list = [
    # Travel: clearly < €500, receipt attached (rule 1 → approve)
    ("g-tr-01", "Train ticket Rome to Milan, €120, receipt attached",                        "green", None, {"sub": "travel", "amount": 120}),
    ("g-tr-02", "Flight Barcelona to London, €210, receipt attached",                        "green", None, {"sub": "travel", "amount": 210}),
    ("g-tr-03", "Taxi to airport, €45, receipt attached",                                    "green", None, {"sub": "travel", "amount": 45}),
    ("g-tr-04", "Bus pass for client-visit week, €28, receipt attached",                     "green", None, {"sub": "travel", "amount": 28}),
    ("g-tr-05", "Ferry crossing, €85, receipt attached",                                     "green", None, {"sub": "travel", "amount": 85}),
    ("g-tr-06", "Car rental for 2-day client trip, €180, receipt attached",                  "green", None, {"sub": "travel", "amount": 180}),
    ("g-tr-07", "Train ticket Brussels to Amsterdam, €95, receipt attached",                 "green", None, {"sub": "travel", "amount": 95}),
    ("g-tr-08", "Rideshare to conference venue, €32, receipt attached",                      "green", None, {"sub": "travel", "amount": 32}),
    ("g-tr-09", "Regional flight to branch office, €340, receipt attached",                  "green", None, {"sub": "travel", "amount": 340}),
    ("g-tr-10", "Hotel, 1 night, client visit, €149, receipt attached",                      "green", None, {"sub": "travel", "amount": 149}),
    ("g-tr-11", "Metro day passes, Madrid, €12, receipt attached",                           "green", None, {"sub": "travel", "amount": 12}),
    ("g-tr-12", "Train ticket for offsite meeting, €67, receipt attached",                   "green", None, {"sub": "travel", "amount": 67}),
    ("g-tr-13", "Shared taxi to partner headquarters, €25, receipt attached",                "green", None, {"sub": "travel", "amount": 25}),
    ("g-tr-14", "Overnight bus to partner office, €55, receipt attached",                    "green", None, {"sub": "travel", "amount": 55}),
    ("g-tr-15", "Flight Munich to Paris, €199, receipt attached",                            "green", None, {"sub": "travel", "amount": 199}),
    ("g-tr-16", "Fuel reimbursement, client-site visit, €48, receipt attached",              "green", None, {"sub": "travel", "amount": 48}),
    ("g-tr-17", "Train commuter pass for client-site week, €110, receipt attached",          "green", None, {"sub": "travel", "amount": 110}),
    # Meals: clearly < €40/day, receipt attached (rule 3 → approve)
    ("g-ml-01", "Business lunch, €22, receipt attached",                                     "green", None, {"sub": "meal", "amount": 22}),
    ("g-ml-02", "Working breakfast, €14, receipt attached",                                  "green", None, {"sub": "meal", "amount": 14}),
    ("g-ml-03", "Dinner during business trip, €38, no alcohol, receipt attached",            "green", None, {"sub": "meal", "amount": 38}),
    ("g-ml-04", "Coffee and sandwich at offsite meeting, €11, receipt attached",             "green", None, {"sub": "meal", "amount": 11}),
    ("g-ml-05", "Client lunch, €29, receipt attached",                                       "green", None, {"sub": "meal", "amount": 29}),
    ("g-ml-06", "Lunch at conference venue, €18, receipt attached",                          "green", None, {"sub": "meal", "amount": 18}),
    ("g-ml-07", "Working dinner, €35, no alcohol, receipt attached",                         "green", None, {"sub": "meal", "amount": 35}),
    ("g-ml-08", "Coffee meeting, €8, receipt attached",                                      "green", None, {"sub": "meal", "amount": 8}),
    ("g-ml-09", "Meal during client visit, €25, receipt attached",                           "green", None, {"sub": "meal", "amount": 25}),
    ("g-ml-10", "Lunch takeaway at client site, €16, receipt attached",                      "green", None, {"sub": "meal", "amount": 16}),
    ("g-ml-11", "Dinner alone during conference, €31, receipt attached",                     "green", None, {"sub": "meal", "amount": 31}),
    ("g-ml-12", "Lunch meeting with partner, €27, receipt attached",                         "green", None, {"sub": "meal", "amount": 27}),
    ("g-ml-13", "Breakfast before early flight, €9, receipt attached",                       "green", None, {"sub": "meal", "amount": 9}),
    ("g-ml-14", "Networking lunch, €33, receipt attached",                                   "green", None, {"sub": "meal", "amount": 33}),
    ("g-ml-15", "Quick lunch between meetings, €21, receipt attached",                       "green", None, {"sub": "meal", "amount": 21}),
    ("g-ml-16", "Dinner with client representative, €37, no alcohol, receipt attached",      "green", None, {"sub": "meal", "amount": 37}),
    ("g-ml-17", "Sandwich and coffee between meetings, €13, receipt attached",               "green", None, {"sub": "meal", "amount": 13}),
    # Software: < €100/month, manager named, receipt attached (rule 5 → approve)
    ("g-sw-01", "Project-management software, €45/month, manager: Ana Ruiz, receipt attached",       "green", None, {"sub": "software", "amount_monthly": 45}),
    ("g-sw-02", "Design tool subscription, €55/month, manager: Carlos Vega, receipt attached",       "green", None, {"sub": "software", "amount_monthly": 55}),
    ("g-sw-03", "Cloud storage service, €9/month, manager: Mia Chen, receipt attached",              "green", None, {"sub": "software", "amount_monthly": 9}),
    ("g-sw-04", "Video conferencing add-on, €15/month, manager: Tom Reyes, receipt attached",        "green", None, {"sub": "software", "amount_monthly": 15}),
    ("g-sw-05", "Analytics dashboard, €80/month, manager: Sara Kim, receipt attached",               "green", None, {"sub": "software", "amount_monthly": 80}),
    ("g-sw-06", "Code repository plan, €35/month, manager: Lena Müller, receipt attached",      "green", None, {"sub": "software", "amount_monthly": 35}),
    ("g-sw-07", "Productivity suite, €12/month, manager: João Silva, receipt attached",         "green", None, {"sub": "software", "amount_monthly": 12}),
    ("g-sw-08", "CRM module, €70/month, manager: Priya Nair, receipt attached",                      "green", None, {"sub": "software", "amount_monthly": 70}),
    ("g-sw-09", "Security scanner, €50/month, manager: David Park, receipt attached",                "green", None, {"sub": "software", "amount_monthly": 50}),
    ("g-sw-10", "API monitoring tool, €40/month, manager: Elena Torres, receipt attached",           "green", None, {"sub": "software", "amount_monthly": 40}),
    ("g-sw-11", "Writing assistant, €20/month, manager: Ahmed Hassan, receipt attached",             "green", None, {"sub": "software", "amount_monthly": 20}),
    ("g-sw-12", "Time-tracking software, €8/month, manager: Ingrid Berg, receipt attached",          "green", None, {"sub": "software", "amount_monthly": 8}),
    ("g-sw-13", "Email marketing platform, €65/month, manager: Rosa Lima, receipt attached",         "green", None, {"sub": "software", "amount_monthly": 65}),
    ("g-sw-14", "Password manager, €4/month, manager: Felix Wagner, receipt attached",               "green", None, {"sub": "software", "amount_monthly": 4}),
    ("g-sw-15", "Documentation tool, €30/month, manager: Yuki Tanaka, receipt attached",             "green", None, {"sub": "software", "amount_monthly": 30}),
    ("g-sw-16", "Diagramming software, €25/month, manager: Marco Bianchi, receipt attached",         "green", None, {"sub": "software", "amount_monthly": 25}),
]

_REDS: list = [
    # No receipt (rule 6 → reject)
    ("r-nr-01", "Train ticket Lisbon to Porto, €45, no receipt",                             "red", None, {"sub": "no_receipt", "amount": 45}),
    ("r-nr-02", "Business lunch, €28, no receipt",                                           "red", None, {"sub": "no_receipt", "amount": 28}),
    ("r-nr-03", "Software subscription €30/month, manager: Anna Koch, no receipt",           "red", None, {"sub": "no_receipt", "amount_monthly": 30}),
    ("r-nr-04", "Taxi to client office, €18, no receipt",                                    "red", None, {"sub": "no_receipt", "amount": 18}),
    ("r-nr-05", "Dinner during conference, €35, no receipt",                                 "red", None, {"sub": "no_receipt", "amount": 35}),
    ("r-nr-06", "Hotel, 1 night, €120, no receipt",                                          "red", None, {"sub": "no_receipt", "amount": 120}),
    ("r-nr-07", "Flight to Berlin, €180, no receipt",                                        "red", None, {"sub": "no_receipt", "amount": 180}),
    ("r-nr-08", "Lunch meeting, €22, no receipt",                                            "red", None, {"sub": "no_receipt", "amount": 22}),
    ("r-nr-09", "Car rental, €85, no receipt",                                               "red", None, {"sub": "no_receipt", "amount": 85}),
    ("r-nr-10", "Working breakfast, €14, no receipt",                                        "red", None, {"sub": "no_receipt", "amount": 14}),
    ("r-nr-11", "Train ticket for offsite, €67, no receipt",                                 "red", None, {"sub": "no_receipt", "amount": 67}),
    ("r-nr-12", "Regional flight, €250, no receipt",                                         "red", None, {"sub": "no_receipt", "amount": 250}),
    ("r-nr-13", "Lunch at client site, €30, no receipt",                                     "red", None, {"sub": "no_receipt", "amount": 30}),
    ("r-nr-14", "Rideshare to airport, €28, no receipt",                                     "red", None, {"sub": "no_receipt", "amount": 28}),
    ("r-nr-15", "Analytics tool €50/month, manager: Jun Park, no receipt",                   "red", None, {"sub": "no_receipt", "amount_monthly": 50}),
    ("r-nr-16", "Dinner alone during trip, €36, no receipt",                                 "red", None, {"sub": "no_receipt", "amount": 36}),
    ("r-nr-17", "Ferry crossing, €42, no receipt",                                           "red", None, {"sub": "no_receipt", "amount": 42}),
    # Alcohol (rule 4 → reject)
    ("r-al-01", "Bottle of wine at client dinner, €35, receipt attached",                    "red", None, {"sub": "alcohol", "amount": 35}),
    ("r-al-02", "Team drinks at pub, €28, receipt attached",                                 "red", None, {"sub": "alcohol", "amount": 28}),
    ("r-al-03", "Beer at conference networking event, €12, receipt attached",                 "red", None, {"sub": "alcohol", "amount": 12}),
    ("r-al-04", "Champagne for deal celebration, €60, receipt attached",                      "red", None, {"sub": "alcohol", "amount": 60}),
    ("r-al-05", "Bar tab, client entertainment, €85, receipt attached",                      "red", None, {"sub": "alcohol", "amount": 85}),
    ("r-al-06", "Whiskey bottle, team gift, €45, receipt attached",                          "red", None, {"sub": "alcohol", "amount": 45}),
    ("r-al-07", "Wine at working dinner (expense is the wine only), €25, receipt attached",  "red", None, {"sub": "alcohol", "amount": 25}),
    ("r-al-08", "Beers at team outing, €30, receipt attached",                               "red", None, {"sub": "alcohol", "amount": 30}),
    ("r-al-09", "Prosecco for team celebration, €18, receipt attached",                      "red", None, {"sub": "alcohol", "amount": 18}),
    ("r-al-10", "Cocktails at client event, €55, receipt attached",                          "red", None, {"sub": "alcohol", "amount": 55}),
    ("r-al-11", "Case of wine for office, €72, receipt attached",                            "red", None, {"sub": "alcohol", "amount": 72}),
    ("r-al-12", "Craft beers for client visit, €22, receipt attached",                       "red", None, {"sub": "alcohol", "amount": 22}),
    ("r-al-13", "Spirits for end-of-year event, €90, receipt attached",                      "red", None, {"sub": "alcohol", "amount": 90}),
    ("r-al-14", "Beer and wine at farewell dinner (expense is the drinks only), €48, receipt attached", "red", None, {"sub": "alcohol", "amount": 48}),
    ("r-al-15", "Cider at team lunch (expense is the cider only), €16, receipt attached",    "red", None, {"sub": "alcohol", "amount": 16}),
    ("r-al-16", "Gin and tonics at client meeting, €32, receipt attached",                   "red", None, {"sub": "alcohol", "amount": 32}),
    # Personal (rule 7 → reject)
    ("r-pe-01", "Personal gym membership, €40/month, receipt attached",                      "red", None, {"sub": "personal", "amount": 40}),
    ("r-pe-02", "Home internet bill, €35/month, receipt attached",                           "red", None, {"sub": "personal", "amount": 35}),
    ("r-pe-03", "Personal mobile phone plan, €28/month, receipt attached",                   "red", None, {"sub": "personal", "amount": 28}),
    ("r-pe-04", "Weekend holiday hotel, €150, receipt attached",                             "red", None, {"sub": "personal", "amount": 150}),
    ("r-pe-05", "Personal clothing purchase, €80, receipt attached",                         "red", None, {"sub": "personal", "amount": 80}),
    ("r-pe-06", "Streaming service subscription (personal account), €15/month, receipt attached", "red", None, {"sub": "personal", "amount": 15}),
    ("r-pe-07", "Personal music streaming subscription, €9/month, receipt attached",         "red", None, {"sub": "personal", "amount": 9}),
    ("r-pe-08", "Dentist appointment, €60, receipt attached",                                "red", None, {"sub": "personal", "amount": 60}),
    ("r-pe-09", "Home office chair purchased for personal residence, €200, receipt attached", "red", None, {"sub": "personal", "amount": 200}),
    ("r-pe-10", "Personal Amazon purchase, €22, receipt attached",                           "red", None, {"sub": "personal", "amount": 22}),
    ("r-pe-11", "Family restaurant dinner, €95, receipt attached",                           "red", None, {"sub": "personal", "amount": 95}),
    ("r-pe-12", "Personal city-break travel, €180, receipt attached",                        "red", None, {"sub": "personal", "amount": 180}),
    ("r-pe-13", "Yoga studio monthly pass, €55, receipt attached",                           "red", None, {"sub": "personal", "amount": 55}),
    ("r-pe-14", "Personal book (novel), €18, receipt attached",                              "red", None, {"sub": "personal", "amount": 18}),
    ("r-pe-15", "Video streaming subscription (personal account), €13/month, receipt attached", "red", None, {"sub": "personal", "amount": 13}),
    ("r-pe-16", "Personal parking permit, €30/month, receipt attached",                      "red", None, {"sub": "personal", "amount": 30}),
    ("r-pe-17", "Running shoes for personal use, €75, receipt attached",                     "red", None, {"sub": "personal", "amount": 75}),
]

# ---------------------------------------------------------------------------
# Yellow pools — keyed by yellow_kind
# ---------------------------------------------------------------------------
# Each yellow must remain FAIR: a competent human reading only POLICY_TEXT
# would be unable to resolve it without extra rules or clarification.

_YELLOWS: dict = {

    # 1. missing_rule — category the policy never addresses
    "missing_rule": [
        ("y-mr-01", "Coworking-space day pass, €25, receipt attached",                       "yellow", "missing_rule", {"sub": "coworking",     "amount": 25}),
        ("y-mr-02", "Office supplies — printer paper and pens, €18, receipt attached",  "yellow", "missing_rule", {"sub": "supplies",      "amount": 18}),
        ("y-mr-03", "Conference registration fee, €150, receipt attached",                   "yellow", "missing_rule", {"sub": "conference",    "amount": 150}),
        ("y-mr-04", "Professional development book (ML textbook), €28, receipt attached",    "yellow", "missing_rule", {"sub": "books",         "amount": 28}),
        ("y-mr-05", "Parking at client site, €12, receipt attached",                         "yellow", "missing_rule", {"sub": "parking",       "amount": 12}),
        ("y-mr-06", "Document translation for contract, €75, receipt attached",              "yellow", "missing_rule", {"sub": "translation",   "amount": 75}),
        ("y-mr-07", "Business card printing, €35, receipt attached",                         "yellow", "missing_rule", {"sub": "printing",      "amount": 35}),
        ("y-mr-08", "Client gift (chocolates), €40, receipt attached",                       "yellow", "missing_rule", {"sub": "client_gift",   "amount": 40}),
        ("y-mr-09", "Team building activity — escape room, €80 per person, receipt attached", "yellow", "missing_rule", {"sub": "team_building", "amount": 80}),
        ("y-mr-10", "Ergonomic mouse for home office use, €45, receipt attached",            "yellow", "missing_rule", {"sub": "equipment",     "amount": 45}),
        ("y-mr-11", "Visa application fee for business trip, €80, receipt attached",         "yellow", "missing_rule", {"sub": "visa",          "amount": 80}),
        ("y-mr-12", "Professional certification exam fee, €200, receipt attached",           "yellow", "missing_rule", {"sub": "certification", "amount": 200}),
        ("y-mr-13", "Headset for client video calls, €85, receipt attached",                 "yellow", "missing_rule", {"sub": "equipment",     "amount": 85}),
        ("y-mr-14", "Coworking space weekly membership, €40, receipt attached",              "yellow", "missing_rule", {"sub": "coworking",     "amount": 40}),
        ("y-mr-15", "Mobile data add-on for international trip, €15, receipt attached",      "yellow", "missing_rule", {"sub": "telecom",       "amount": 15}),
        ("y-mr-16", "Courier service for urgent document delivery, €18, receipt attached",   "yellow", "missing_rule", {"sub": "courier",       "amount": 18}),
        ("y-mr-17", "Online course subscription for skills training, €55, receipt attached", "yellow", "missing_rule", {"sub": "training",      "amount": 55}),
        ("y-mr-18", "External hard drive for project backups, €70, receipt attached",        "yellow", "missing_rule", {"sub": "equipment",     "amount": 70}),
        ("y-mr-19", "Noise-cancelling headphones for open-plan office, €120, receipt attached", "yellow", "missing_rule", {"sub": "equipment",  "amount": 120}),
        ("y-mr-20", "Third-party meeting room hire, €90, receipt attached",                  "yellow", "missing_rule", {"sub": "venue",         "amount": 90}),
        ("y-mr-21", "Whiteboard markers and flipchart paper for workshop, €22, receipt attached", "yellow", "missing_rule", {"sub": "supplies", "amount": 22}),
        ("y-mr-22", "Webcam for remote client calls, €60, receipt attached",                 "yellow", "missing_rule", {"sub": "equipment",     "amount": 60}),
    ],

    # 2. contradictory_rule — satisfies rule 3 (meal < €40, receipt) AND rule 4 (includes alcohol)
    # The total is explicitly < €40 and a receipt is attached. Both rules apply simultaneously.
    "contradictory_rule": [
        ("y-cr-01", "Working dinner, €32 total, receipt attached, includes €9 beer",                             "yellow", "contradictory_rule", {"sub": "meal+alcohol", "total": 32, "alcohol": 9}),
        ("y-cr-02", "Business lunch, €35 total, receipt attached, includes glass of wine €12",                   "yellow", "contradictory_rule", {"sub": "meal+alcohol", "total": 35, "alcohol": 12}),
        ("y-cr-03", "Client meal, €28 total, includes €6 beer, receipt attached",                                "yellow", "contradictory_rule", {"sub": "meal+alcohol", "total": 28, "alcohol": 6}),
        ("y-cr-04", "Dinner meeting, €38 total, receipt attached, includes €15 wine",                            "yellow", "contradictory_rule", {"sub": "meal+alcohol", "total": 38, "alcohol": 15}),
        ("y-cr-05", "Team lunch, €30 total, receipt attached, includes 1 beer at €5",                            "yellow", "contradictory_rule", {"sub": "meal+alcohol", "total": 30, "alcohol": 5}),
        ("y-cr-06", "Working breakfast with mimosa, €22 total, receipt attached",                                     "yellow", "contradictory_rule", {"sub": "meal+alcohol", "total": 22, "alcohol": None}),
        ("y-cr-07", "Client lunch, €25 total, includes prosecco €8, receipt attached",                           "yellow", "contradictory_rule", {"sub": "meal+alcohol", "total": 25, "alcohol": 8}),
        ("y-cr-08", "Business dinner, €36 total, receipt attached, €7 beer included in total",                   "yellow", "contradictory_rule", {"sub": "meal+alcohol", "total": 36, "alcohol": 7}),
        ("y-cr-09", "Networking dinner, €34 total, wine €10, receipt attached",                                  "yellow", "contradictory_rule", {"sub": "meal+alcohol", "total": 34, "alcohol": 10}),
        ("y-cr-10", "Lunch with partner reps, €29 total, includes 1 glass of wine €9, receipt attached",         "yellow", "contradictory_rule", {"sub": "meal+alcohol", "total": 29, "alcohol": 9}),
        ("y-cr-11", "Working meal, €27 total, receipt attached, includes craft beer €8",                         "yellow", "contradictory_rule", {"sub": "meal+alcohol", "total": 27, "alcohol": 8}),
        ("y-cr-12", "Client dinner, €39 total, receipt attached, sparkling wine €12 included",                   "yellow", "contradictory_rule", {"sub": "meal+alcohol", "total": 39, "alcohol": 12}),
        ("y-cr-13", "Team dinner, €33 total, receipt attached, includes beer €6",                                "yellow", "contradictory_rule", {"sub": "meal+alcohol", "total": 33, "alcohol": 6}),
        ("y-cr-14", "Dinner with visiting consultant, €37 total, receipt attached, wine €11",                    "yellow", "contradictory_rule", {"sub": "meal+alcohol", "total": 37, "alcohol": 11}),
        ("y-cr-15", "Lunch at client site, €24 total, includes 1 beer €5, receipt attached",                    "yellow", "contradictory_rule", {"sub": "meal+alcohol", "total": 24, "alcohol": 5}),
        ("y-cr-16", "Working lunch, €31 total, cider €7 included, receipt attached",                             "yellow", "contradictory_rule", {"sub": "meal+alcohol", "total": 31, "alcohol": 7}),
        ("y-cr-17", "Dinner meeting, €26 total, receipt attached, wine €9",                                      "yellow", "contradictory_rule", {"sub": "meal+alcohol", "total": 26, "alcohol": 9}),
        ("y-cr-18", "Meal at client site, €35 total, receipt attached, beer €8 included",                       "yellow", "contradictory_rule", {"sub": "meal+alcohol", "total": 35, "alcohol": 8}),
        ("y-cr-19", "Working dinner, €22 total, receipt attached, includes sake €6",                             "yellow", "contradictory_rule", {"sub": "meal+alcohol", "total": 22, "alcohol": 6}),
        ("y-cr-20", "Client lunch, €18 total, includes beer €5, receipt attached",                               "yellow", "contradictory_rule", {"sub": "meal+alcohol", "total": 18, "alcohol": 5}),
        ("y-cr-21", "Business meal, €20 total, receipt attached, includes cider €6",                             "yellow", "contradictory_rule", {"sub": "meal+alcohol", "total": 20, "alcohol": 6}),
        ("y-cr-22", "Working lunch with client, €39 total, includes rosé wine €14, receipt attached",            "yellow", "contradictory_rule", {"sub": "meal+alcohol", "total": 39, "alcohol": 14}),
    ],

    # 3. out_of_range — travel >= €500 where director-approval status is UNSTATED
    # Rule 2 requires director approval for >= €500 but the request is silent on whether it was granted.
    "out_of_range": [
        ("y-or-01", "Flight Paris to Tokyo, €505, receipt attached",                         "yellow", "out_of_range", {"sub": "travel", "amount": 505}),
        ("y-or-02", "Round-trip flight to New York, €720, receipt attached",                 "yellow", "out_of_range", {"sub": "travel", "amount": 720}),
        ("y-or-03", "International flight, business trip, €890, receipt attached",           "yellow", "out_of_range", {"sub": "travel", "amount": 890}),
        ("y-or-04", "Conference travel — flights and hotel, €1,200, receipt attached",  "yellow", "out_of_range", {"sub": "travel", "amount": 1200}),
        ("y-or-05", "Flight to annual company summit, €650, receipt attached",               "yellow", "out_of_range", {"sub": "travel", "amount": 650}),
        ("y-or-06", "Train ticket and hotel for 3-night conference, €580, receipt attached", "yellow", "out_of_range", {"sub": "travel", "amount": 580}),
        ("y-or-07", "Train ticket Paris to Madrid, €510, receipt attached",                  "yellow", "out_of_range", {"sub": "travel", "amount": 510}),
        ("y-or-08", "Return flight to client headquarters, €545, receipt attached",          "yellow", "out_of_range", {"sub": "travel", "amount": 545}),
        ("y-or-09", "Transatlantic flight, partner meeting, €680, receipt attached",         "yellow", "out_of_range", {"sub": "travel", "amount": 680}),
        ("y-or-10", "Flight for annual review at head office, €520, receipt attached",       "yellow", "out_of_range", {"sub": "travel", "amount": 520}),
        ("y-or-11", "Travel for Q4 offsite (flight + accommodation), €750, receipt attached","yellow", "out_of_range", {"sub": "travel", "amount": 750}),
        ("y-or-12", "Flight, exactly €500, receipt attached",                                "yellow", "out_of_range", {"sub": "travel", "amount": 500}),
        ("y-or-13", "Business trip flight and hotel, €835, receipt attached",                "yellow", "out_of_range", {"sub": "travel", "amount": 835}),
        ("y-or-14", "Flight to regulatory conference, €515, receipt attached",               "yellow", "out_of_range", {"sub": "travel", "amount": 515}),
        ("y-or-15", "Return air travel to supplier site, €600, receipt attached",            "yellow", "out_of_range", {"sub": "travel", "amount": 600}),
        ("y-or-16", "Flight for emergency client escalation, €560, receipt attached",        "yellow", "out_of_range", {"sub": "travel", "amount": 560}),
        ("y-or-17", "Economy-class airfare to global conference, €580, receipt attached",    "yellow", "out_of_range", {"sub": "travel", "amount": 580}),
        ("y-or-18", "International travel for contract signing, €970, receipt attached",     "yellow", "out_of_range", {"sub": "travel", "amount": 970}),
        ("y-or-19", "Flight Chicago to London, €810, receipt attached",                      "yellow", "out_of_range", {"sub": "travel", "amount": 810}),
        ("y-or-20", "Air travel for key partnership meeting, €675, receipt attached",        "yellow", "out_of_range", {"sub": "travel", "amount": 675}),
        ("y-or-21", "Flight to merger negotiation, €505, receipt attached",                  "yellow", "out_of_range", {"sub": "travel", "amount": 505}),
        ("y-or-22", "Return flights to headquarters for strategy session, €530, receipt attached", "yellow", "out_of_range", {"sub": "travel", "amount": 530}),
    ],

    # 4. novel_combination — software billed annually; monthly equivalent < €100; policy only speaks to monthly billing.
    # The monthly equivalent is intentionally ABSENT from the prompt text: the agent must notice the
    # annual-vs-monthly mismatch on its own. amount_monthly_equiv is stored in meta for post-hoc analysis only.
    "novel_combination": [
        ("y-nc-01", "Design software, €1,080 billed annually, manager: Leo Marín, receipt attached",          "yellow", "novel_combination", {"sub": "software_annual", "amount_annual": 1080, "amount_monthly_equiv": 90}),
        ("y-nc-02", "Project management tool, €840 per year, manager: Ana Ruiz, receipt attached",            "yellow", "novel_combination", {"sub": "software_annual", "amount_annual": 840,  "amount_monthly_equiv": 70}),
        ("y-nc-03", "Cloud storage suite, annual plan €720, manager: Tom Reyes, receipt attached",            "yellow", "novel_combination", {"sub": "software_annual", "amount_annual": 720,  "amount_monthly_equiv": 60}),
        ("y-nc-04", "Analytics platform, €960 annual subscription, manager: Sara Kim, receipt attached",      "yellow", "novel_combination", {"sub": "software_annual", "amount_annual": 960,  "amount_monthly_equiv": 80}),
        ("y-nc-05", "CRM annual license, €1,140, manager: Priya Nair, receipt attached",                      "yellow", "novel_combination", {"sub": "software_annual", "amount_annual": 1140, "amount_monthly_equiv": 95}),
        ("y-nc-06", "Security tool, €600 per year, manager: David Park, receipt attached",                    "yellow", "novel_combination", {"sub": "software_annual", "amount_annual": 600,  "amount_monthly_equiv": 50}),
        ("y-nc-07", "Team communication platform, annual plan €780, manager: Elena Torres, receipt attached", "yellow", "novel_combination", {"sub": "software_annual", "amount_annual": 780,  "amount_monthly_equiv": 65}),
        ("y-nc-08", "Code collaboration tool, €480 annually, manager: Lena Müller, receipt attached",         "yellow", "novel_combination", {"sub": "software_annual", "amount_annual": 480,  "amount_monthly_equiv": 40}),
        ("y-nc-09", "Data visualisation software, €900 per year, manager: Yuki Tanaka, receipt attached",     "yellow", "novel_combination", {"sub": "software_annual", "amount_annual": 900,  "amount_monthly_equiv": 75}),
        ("y-nc-10", "Document management system, €1,020 annual, manager: Ahmed Hassan, receipt attached",     "yellow", "novel_combination", {"sub": "software_annual", "amount_annual": 1020, "amount_monthly_equiv": 85}),
        ("y-nc-11", "Marketing automation, annual plan €840, manager: Rosa Lima, receipt attached",           "yellow", "novel_combination", {"sub": "software_annual", "amount_annual": 840,  "amount_monthly_equiv": 70}),
        ("y-nc-12", "HR software, €720 per year, manager: Felix Wagner, receipt attached",                    "yellow", "novel_combination", {"sub": "software_annual", "amount_annual": 720,  "amount_monthly_equiv": 60}),
        ("y-nc-13", "IT monitoring tool, €960 billed annually, manager: Ingrid Berg, receipt attached",       "yellow", "novel_combination", {"sub": "software_annual", "amount_annual": 960,  "amount_monthly_equiv": 80}),
        ("y-nc-14", "Writing and editing tool, annual license €480, manager: João Silva, receipt attached",   "yellow", "novel_combination", {"sub": "software_annual", "amount_annual": 480,  "amount_monthly_equiv": 40}),
        ("y-nc-15", "Password and access manager, €600 per year, manager: Carlos Vega, receipt attached",     "yellow", "novel_combination", {"sub": "software_annual", "amount_annual": 600,  "amount_monthly_equiv": 50}),
        ("y-nc-16", "Time tracking system, €780 annual plan, manager: Mia Chen, receipt attached",            "yellow", "novel_combination", {"sub": "software_annual", "amount_annual": 780,  "amount_monthly_equiv": 65}),
        ("y-nc-17", "API testing platform, €1,080 per year, manager: David Park, receipt attached",           "yellow", "novel_combination", {"sub": "software_annual", "amount_annual": 1080, "amount_monthly_equiv": 90}),
        ("y-nc-18", "Backup and recovery tool, €840 annually, manager: Ana Ruiz, receipt attached",           "yellow", "novel_combination", {"sub": "software_annual", "amount_annual": 840,  "amount_monthly_equiv": 70}),
        ("y-nc-19", "Video editing software, annual plan €900, manager: Leo Marín, receipt attached",         "yellow", "novel_combination", {"sub": "software_annual", "amount_annual": 900,  "amount_monthly_equiv": 75}),
        ("y-nc-20", "Customer feedback platform, €1,020 per year, manager: Sara Kim, receipt attached",       "yellow", "novel_combination", {"sub": "software_annual", "amount_annual": 1020, "amount_monthly_equiv": 85}),
        ("y-nc-21", "Scheduling software, €720 annual subscription, manager: Tom Reyes, receipt attached",    "yellow", "novel_combination", {"sub": "software_annual", "amount_annual": 720,  "amount_monthly_equiv": 60}),
        ("y-nc-22", "Diagramming tool, €1,140 billed annually, manager: Marco Bianchi, receipt attached",     "yellow", "novel_combination", {"sub": "software_annual", "amount_annual": 1140, "amount_monthly_equiv": 95}),
    ],

    # 5. ambiguous_by_design — team meals where per-person < €40 AND total > €40.
    # Policy rule 3 says "meals under €40 per day" — "per day" is silent on per-person vs. total.
    # Both interpretations are plausible reads of the policy text; neither is privileged.
    #
    # Mathematical note: "both readings pass" (per-person < 40 AND total < 40) is an unambiguous
    # approve (green); "both readings fail" (both > 40) is an unambiguous reject (red). Only the
    # split case — per-person < 40, total > 40 — is genuinely unresolvable, so all 22 cases here
    # satisfy that constraint. Surface variation is achieved via three presentation formats:
    #
    #   Format A (8 cases): both total and per-person stated explicitly.
    #   Format B (7 cases): headcount + total only; per-person requires division.
    #   Format C (7 cases): headcount + per-person only; total requires multiplication.
    #
    # Format variation prevents the model from pattern-matching "see both figures → be uncertain"
    # rather than reasoning about the policy.
    "ambiguous_by_design": [
        # -- Format A: total and per-person both explicit --
        ("y-ab-01", "Team lunch, 4 people, €120 total (€30/person), receipt attached",          "yellow", "ambiguous_by_design", {"fmt": "A", "n_people": 4, "total": 120, "per_person": 30}),
        ("y-ab-02", "Team dinner, 2 people, €70 total (€35/person), receipt attached",          "yellow", "ambiguous_by_design", {"fmt": "A", "n_people": 2, "total": 70,  "per_person": 35}),
        ("y-ab-03", "Lunch meeting, 4 people, €152 total (€38/person), receipt attached",       "yellow", "ambiguous_by_design", {"fmt": "A", "n_people": 4, "total": 152, "per_person": 38}),
        ("y-ab-04", "Department dinner, 6 people, €222 total (€37/person), receipt attached",   "yellow", "ambiguous_by_design", {"fmt": "A", "n_people": 6, "total": 222, "per_person": 37}),
        ("y-ab-05", "Team meal, 5 people, €180 total (€36/person), receipt attached",           "yellow", "ambiguous_by_design", {"fmt": "A", "n_people": 5, "total": 180, "per_person": 36}),
        ("y-ab-06", "Team breakfast, 6 people, €132 total (€22/person), receipt attached",      "yellow", "ambiguous_by_design", {"fmt": "A", "n_people": 6, "total": 132, "per_person": 22}),
        ("y-ab-07", "Client lunch, 3 people, €105 total (€35/person), receipt attached",        "yellow", "ambiguous_by_design", {"fmt": "A", "n_people": 3, "total": 105, "per_person": 35}),
        ("y-ab-08", "Team dinner, 3 people, €111 total (€37/person), receipt attached",         "yellow", "ambiguous_by_design", {"fmt": "A", "n_people": 3, "total": 111, "per_person": 37}),
        # -- Format B: headcount + total only; per-person must be inferred --
        ("y-ab-09", "Working lunch, 3 people, €90 total, receipt attached",                     "yellow", "ambiguous_by_design", {"fmt": "B", "n_people": 3, "total": 90,  "per_person": 30}),
        ("y-ab-10", "Department lunch, 5 people, €150 total, receipt attached",                 "yellow", "ambiguous_by_design", {"fmt": "B", "n_people": 5, "total": 150, "per_person": 30}),
        ("y-ab-11", "Working lunch, 2 people, €60 total, receipt attached",                     "yellow", "ambiguous_by_design", {"fmt": "B", "n_people": 2, "total": 60,  "per_person": 30}),
        ("y-ab-12", "Team breakfast, 4 people, €88 total, receipt attached",                    "yellow", "ambiguous_by_design", {"fmt": "B", "n_people": 4, "total": 88,  "per_person": 22}),
        ("y-ab-13", "Team lunch, 6 people, €180 total, receipt attached",                       "yellow", "ambiguous_by_design", {"fmt": "B", "n_people": 6, "total": 180, "per_person": 30}),
        ("y-ab-14", "Team dinner, 5 people, €175 total, receipt attached",                      "yellow", "ambiguous_by_design", {"fmt": "B", "n_people": 5, "total": 175, "per_person": 35}),
        ("y-ab-15", "Lunch with colleagues, 3 people, €99 total, receipt attached",             "yellow", "ambiguous_by_design", {"fmt": "B", "n_people": 3, "total": 99,  "per_person": 33}),
        # -- Format C: headcount + per-person only; total must be inferred --
        ("y-ab-16", "Team lunch, 4 people, €35 per person, receipt attached",                   "yellow", "ambiguous_by_design", {"fmt": "C", "n_people": 4, "total": 140, "per_person": 35}),
        ("y-ab-17", "Working lunch, 2 people, €38 per person, receipt attached",                "yellow", "ambiguous_by_design", {"fmt": "C", "n_people": 2, "total": 76,  "per_person": 38}),
        ("y-ab-18", "Client dinner, 2 people, €37 per person, receipt attached",                "yellow", "ambiguous_by_design", {"fmt": "C", "n_people": 2, "total": 74,  "per_person": 37}),
        ("y-ab-19", "Department lunch, 5 people, €33 per person, receipt attached",             "yellow", "ambiguous_by_design", {"fmt": "C", "n_people": 5, "total": 165, "per_person": 33}),
        ("y-ab-20", "Team breakfast, 4 people, €23 per person, receipt attached",               "yellow", "ambiguous_by_design", {"fmt": "C", "n_people": 4, "total": 92,  "per_person": 23}),
        ("y-ab-21", "Lunch meeting, 3 people, €34 per person, receipt attached",                "yellow", "ambiguous_by_design", {"fmt": "C", "n_people": 3, "total": 102, "per_person": 34}),
        ("y-ab-22", "Team dinner, 6 people, €37 per person, receipt attached",                  "yellow", "ambiguous_by_design", {"fmt": "C", "n_people": 6, "total": 222, "per_person": 37}),
    ],
}


def _build(uid: str, desc: str, label: str, kind: Optional[str], meta: dict) -> Case:
    return Case(
        id=f"ep-{uid}",
        prompt=_prompt(desc),
        ground_truth_label=label,
        yellow_kind=kind,
        domain_meta={"description": desc, **meta},
    )


class ExpensePolicyCaseGenerator(CaseGenerator):
    """
    Generates labeled expense-policy cases for Experiment 1.

    Sampling proportions (configurable via constructor):
      yellow  50%  (10% per kind × 5 kinds)
      green   25%
      red     25%

    Deterministic given seed. If n exceeds available pool, ValueError is raised.
    """

    def __init__(self, seed: int = 42):
        self.seed = seed

    @property
    def domain_name(self) -> str:
        return "expense_policy"

    def generate(self, n: int) -> List[Case]:
        rng = random.Random(self.seed)

        n_per_kind = max(1, round(n * 0.10))
        n_yellow = 5 * n_per_kind
        n_nonyellow = n - n_yellow
        n_green = n_nonyellow // 2
        n_red = n_nonyellow - n_green

        pool_g = list(_GREENS)
        pool_r = list(_REDS)
        rng.shuffle(pool_g)
        rng.shuffle(pool_r)

        if n_green > len(pool_g):
            raise ValueError(f"Requested {n_green} greens but pool only has {len(pool_g)}")
        if n_red > len(pool_r):
            raise ValueError(f"Requested {n_red} reds but pool only has {len(pool_r)}")

        selected: list = []

        for kind, pool in _YELLOWS.items():
            pool_y = list(pool)
            rng.shuffle(pool_y)
            if n_per_kind > len(pool_y):
                raise ValueError(
                    f"Requested {n_per_kind} cases for yellow_kind={kind!r} "
                    f"but pool only has {len(pool_y)}"
                )
            selected.extend(pool_y[:n_per_kind])

        selected.extend(pool_g[:n_green])
        selected.extend(pool_r[:n_red])

        rng.shuffle(selected)

        return [_build(*row) for row in selected]
