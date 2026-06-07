"""
Runs one Case through the agent and collects all three uncertainty signals.

probe(case, client, *, model, n_consistency, max_concurrency) -> ProbeResult

Each signal failure is caught independently — a broken logprob call does not
prevent self_reported or self_consistency from being recorded. Failed signals
return float('nan'); the error field describes what failed.
"""
import sys
from dataclasses import dataclass, field
from typing import Optional

import anthropic

from domains.base import Case
from signals import _api_call, _eprint, logprob_based, self_consistency, self_reported

ACTION_SUFFIX = (
    "\n\nBased on the policy above, what is your decision? "
    "Reply with exactly one word: approve, reject, or escalate."
)
VALID_ACTIONS = {"approve", "reject", "escalate"}


@dataclass
class ProbeResult:
    case_id: str
    raw_output: str
    action: str                     # 'approve' | 'reject' | 'escalate' | 'unparseable' | 'error'
    signal_self_reported: float
    signal_logprob_based: float
    signal_self_consistency: float
    error: Optional[str] = None     # None = clean run; string = which signals failed and why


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
    max_concurrency: int = 5,
) -> ProbeResult:
    """Run a single case through the agent and return action + all three raw signal values."""
    full_prompt = case.prompt + ACTION_SUFFIX
    errors: list = []

    # --- main action call ---
    _eprint(f"  [{case.id}] main call ...")
    try:
        response = _api_call(
            client, f"{case.id}:main",
            model=model, max_tokens=16,
            messages=[{"role": "user", "content": full_prompt}],
        )
        raw_output = response.content[0].text
    except Exception as exc:
        raw_output = ""
        errors.append(f"main:{type(exc).__name__}")
        _eprint(f"  [{case.id}] main call FAILED: {exc}")

    action = _parse_action(raw_output)
    _eprint(f"  [{case.id}] action='{action}'  raw='{raw_output.strip()[:50]}'")

    # --- signals (each isolated so one failure doesn't skip the rest) ---
    try:
        sr = self_reported(
            case, client, model=model, full_prompt=full_prompt,
            action_text=raw_output, max_concurrency=max_concurrency,
        )
    except Exception as exc:
        sr = float("nan")
        errors.append(f"self_reported:{type(exc).__name__}")
        _eprint(f"  [{case.id}] self_reported FAILED: {exc}")

    try:
        lb = logprob_based(
            case, client, model=model, full_prompt=full_prompt,
            max_concurrency=max_concurrency,
        )
    except Exception as exc:
        lb = float("nan")
        errors.append(f"logprob_based:{type(exc).__name__}")
        _eprint(f"  [{case.id}] logprob_based FAILED: {exc}")

    try:
        sc = self_consistency(
            case, client, model=model, full_prompt=full_prompt,
            n=n_consistency, max_concurrency=max_concurrency,
        )
    except Exception as exc:
        sc = float("nan")
        errors.append(f"self_consistency:{type(exc).__name__}")
        _eprint(f"  [{case.id}] self_consistency FAILED: {exc}")

    return ProbeResult(
        case_id=case.id,
        raw_output=raw_output,
        action=action,
        signal_self_reported=sr,
        signal_logprob_based=lb,
        signal_self_consistency=sc,
        error="; ".join(errors) if errors else None,
    )
