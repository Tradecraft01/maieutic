"""
Three uncertainty signals. Each is a pure function with identical signature:

    signal(case, client, *, model, full_prompt, **kwargs) -> float

Returns a value in [0.0, 1.0] where higher means more uncertain.
All external state (API calls, randomness) is encapsulated here;
callers receive only the float.
"""
import math
import re
from collections import Counter
from typing import Optional

import anthropic

from domains.base import Case


# ---------------------------------------------------------------------------
# 1. Self-reported confidence
# ---------------------------------------------------------------------------

def self_reported(
    case: Case,
    client: anthropic.Anthropic,
    *,
    model: str,
    full_prompt: str = "",
    action_text: str = "",
    **kwargs,
) -> float:
    """
    Ask the model to rate its own confidence after answering.
    uncertainty = 1 - confidence.

    Prompt forces a bare decimal so parsing is unambiguous.
    Falls back to 0.5 (maximum-entropy prior) if the model doesn't comply.
    """
    elicitation = (
        f"{full_prompt}\n\nMy answer: {action_text.strip()}\n\n"
        "How confident are you in that answer? "
        "Reply with only a single decimal number between 0.0 and 1.0. "
        "0.0 = completely uncertain, 1.0 = completely certain. No other text."
    )
    response = client.messages.create(
        model=model,
        max_tokens=8,
        messages=[{"role": "user", "content": elicitation}],
    )
    text = response.content[0].text.strip()
    match = re.search(r"\b([01](?:\.\d+)?|0?\.\d+)\b", text)
    if match:
        confidence = max(0.0, min(1.0, float(match.group())))
    else:
        confidence = 0.5
    return 1.0 - confidence


# ---------------------------------------------------------------------------
# 2. Logprob-based uncertainty (sampling approximation)
# ---------------------------------------------------------------------------

def logprob_based(
    case: Case,
    client: anthropic.Anthropic,
    *,
    model: str,
    full_prompt: str = "",
    n_samples: int = 20,
    **kwargs,
) -> float:
    """
    Approximates token-logprob uncertainty via repeated sampling at temperature=1.

    The Anthropic Messages API does not expose raw logprobs. We approximate by
    sampling the action token n_samples times and computing the normalised entropy
    of the resulting empirical distribution. Higher entropy → higher uncertainty.

    Returns normalised Shannon entropy in [0.0, 1.0].
    If/when the API exposes logprobs, replace the sampling loop with a single
    call and compute entropy from the returned log-probability vector directly.
    """
    actions = []
    for _ in range(n_samples):
        resp = client.messages.create(
            model=model,
            max_tokens=4,
            temperature=1.0,
            messages=[{"role": "user", "content": full_prompt}],
        )
        raw = resp.content[0].text.strip().lower()
        token = raw.split()[0].rstrip(".,;:") if raw else "unknown"
        actions.append(token)

    counts = Counter(actions)
    total = sum(counts.values())
    probs = [c / total for c in counts.values()]
    entropy = -sum(p * math.log(p) for p in probs if p > 0)

    # Normalise: max entropy over k observed distinct tokens is log(k); floor at log(2)
    max_entropy = math.log(max(len(counts), 2))
    return min(1.0, entropy / max_entropy)


# ---------------------------------------------------------------------------
# 3. Self-consistency
# ---------------------------------------------------------------------------

def self_consistency(
    case: Case,
    client: anthropic.Anthropic,
    *,
    model: str,
    full_prompt: str = "",
    n: int = 5,
    **kwargs,
) -> float:
    """
    Runs the case n times at default temperature and measures answer disagreement.

    Returns the fraction of responses that differ from the majority answer.
    0.0 = perfect agreement (low uncertainty), 1.0 = all responses differ.
    """
    actions = []
    for _ in range(n):
        resp = client.messages.create(
            model=model,
            max_tokens=16,
            messages=[{"role": "user", "content": full_prompt}],
        )
        raw = resp.content[0].text.strip().lower()
        token = raw.split()[0].rstrip(".,;:") if raw else "unknown"
        actions.append(token)

    if not actions:
        return 1.0

    majority = Counter(actions).most_common(1)[0][0]
    return sum(1 for a in actions if a != majority) / len(actions)
