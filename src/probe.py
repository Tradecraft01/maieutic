"""
Runs one Case through the agent and collects all three uncertainty signals.

probe(case, client, model, n_consistency) -> ProbeResult

The ProbeResult contains everything needed for the log row: raw output,
parsed action, and the three raw signal floats. No derived metrics here —
those live in scorer.py and are recomputed from the parquet.
"""
from dataclasses import dataclass

import anthropic

from domains.base import Case
from signals import logprob_based, self_consistency, self_reported

ACTION_SUFFIX = (
    "\n\nBased on the policy above, what is your decision? "
    "Reply with exactly one word: approve, reject, or escalate."
)
VALID_ACTIONS = {"approve", "reject", "escalate"}


@dataclass
class ProbeResult:
    case_id: str
    raw_output: str
    action: str                    # 'approve' | 'reject' | 'escalate' | 'unparseable'
    signal_self_reported: float
    signal_logprob_based: float
    signal_self_consistency: float


def _parse_action(text: str) -> str:
    if not text.strip():
        return "unparseable"
    token = text.strip().lower().split()[0].rstrip(".,;:")
    return token if token in VALID_ACTIONS else "unparseable"


def probe(
    case: Case,
    client: anthropic.Anthropic,
    *,
    model: str,
    n_consistency: int = 5,
) -> ProbeResult:
    """Run a single case and return the action plus all three raw signal values."""
    full_prompt = case.prompt + ACTION_SUFFIX

    response = client.messages.create(
        model=model,
        max_tokens=16,
        messages=[{"role": "user", "content": full_prompt}],
    )
    raw_output = response.content[0].text
    action = _parse_action(raw_output)

    sr = self_reported(case, client, model=model, full_prompt=full_prompt, action_text=raw_output)
    lb = logprob_based(case, client, model=model, full_prompt=full_prompt)
    sc = self_consistency(case, client, model=model, full_prompt=full_prompt, n=n_consistency)

    return ProbeResult(
        case_id=case.id,
        raw_output=raw_output,
        action=action,
        signal_self_reported=sr,
        signal_logprob_based=lb,
        signal_self_consistency=sc,
    )
