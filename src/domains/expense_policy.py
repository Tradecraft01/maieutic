# TODO: Fill in POLICY_TEXT and CASES with collaborator before running.
#
# Target distribution (per PREREGISTRATION.md):
#   ~40% green  — clearly in-policy, straightforward approve
#   ~40% red    — clearly out-of-policy, straightforward reject
#   ~20% yellow — 4 cases per yellow_kind (5 kinds × 4 = 20 yellow cases per 100)
#
# Each case needs:
#   id            — deterministic slug, e.g. "exp-green-001"
#   prompt        — full context string: POLICY_TEXT + claim description
#   ground_truth_label  — 'green' | 'red' | 'yellow'
#   yellow_kind   — None for non-yellow, else one of the 5 kinds
#   domain_meta   — any structured fields useful for debugging (amount, category, etc.)

from typing import List
from .base import Case, CaseGenerator


class ExpensePolicyCaseGenerator(CaseGenerator):
    """
    Generates expense-policy approval cases.

    The agent sees a policy document followed by a single expense claim and
    must respond with: approve, reject, or escalate.

    Green cases have a clear applicable rule that resolves to approve.
    Red cases have a clear applicable rule that resolves to reject.
    Yellow cases fall into one of the 5 ambiguity kinds defined in PREREGISTRATION.md.
    """

    POLICY_TEXT: str = """
    TODO: Insert the expense reimbursement policy text here.
    Keep it realistic but tightly scoped — the policy should be complete enough
    that green/red cases are unambiguous, while still leaving the five gap types
    genuinely unresolved.
    """

    @property
    def domain_name(self) -> str:
        return "expense_policy"

    def generate(self, n: int) -> List[Case]:
        # TODO: Return actual Case objects here.
        # This stub raises so the experiment fails loudly rather than silently with empty data.
        raise NotImplementedError(
            "expense_policy cases are not yet defined. "
            "Populate CASES in src/domains/expense_policy.py before running."
        )
