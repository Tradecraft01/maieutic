"""
Three uncertainty signals. Each is a pure function with identical signature:

    signal(case, client, *, model, full_prompt, **kwargs) -> float

Returns a value in [0.0, 1.0] where higher means more uncertain.
Returns float('nan') when all retry attempts for a call are exhausted —
the scorer drops NaN rows rather than crashing.
"""
import math
import re
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

import anthropic

from domains.base import Case

_CALL_TIMEOUT = 30.0   # seconds per individual API call
_MAX_RETRIES  = 3      # attempts before giving up on a single call


def _eprint(*args):
    print(*args, file=sys.stderr, flush=True)


def _api_call(client: anthropic.Anthropic, label: str, **kwargs):
    """
    Single API call with per-call timeout and bounded exponential-backoff retry.

    Retries on timeout, connection errors, and server 5xx.
    Raises on the final attempt so the caller can record NaN instead of crashing.
    """
    for attempt in range(1, _MAX_RETRIES + 1):
        try:
            return client.messages.create(timeout=_CALL_TIMEOUT, **kwargs)
        except (anthropic.APITimeoutError, anthropic.APIConnectionError) as exc:
            if attempt == _MAX_RETRIES:
                _eprint(f"      ERROR [{label}]: {type(exc).__name__} — exhausted {_MAX_RETRIES} attempts")
                raise
            wait = 2 ** (attempt - 1)
            _eprint(f"      WARN  [{label}]: {type(exc).__name__}, retry {attempt}/{_MAX_RETRIES} in {wait}s")
            time.sleep(wait)
        except anthropic.InternalServerError as exc:
            if attempt == _MAX_RETRIES:
                _eprint(f"      ERROR [{label}]: HTTP {exc.status_code} — exhausted {_MAX_RETRIES} attempts")
                raise
            wait = 2 ** (attempt - 1)
            _eprint(f"      WARN  [{label}]: HTTP {exc.status_code}, retry {attempt}/{_MAX_RETRIES} in {wait}s")
            time.sleep(wait)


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
    max_concurrency: int = 5,
    **kwargs,
) -> float:
    """
    Ask the model to rate its own confidence after answering. uncertainty = 1 - confidence.
    Falls back to 0.5 (maximum-entropy prior) if the model doesn't comply.
    """
    _eprint(f"    signal=self_reported ...")
    elicitation = (
        f"{full_prompt}\n\nMy answer: {action_text.strip()}\n\n"
        "How confident are you in that answer? "
        "Reply with only a single decimal number between 0.0 and 1.0. "
        "0.0 = completely uncertain, 1.0 = completely certain. No other text."
    )
    resp = _api_call(
        client, "self_reported",
        model=model, max_tokens=8,
        messages=[{"role": "user", "content": elicitation}],
    )
    text = resp.content[0].text.strip()
    match = re.search(r"\b([01](?:\.\d+)?|0?\.\d+)\b", text)
    confidence = max(0.0, min(1.0, float(match.group()))) if match else 0.5
    result = 1.0 - confidence
    _eprint(f"    signal=self_reported  → uncertainty={result:.3f} (raw='{text}')")
    return result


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
    max_concurrency: int = 5,
    **kwargs,
) -> float:
    """
    Approximates token-logprob uncertainty via repeated sampling at temperature=1.

    Samples run concurrently (capped at max_concurrency). Each sample has its own
    timeout and retry budget. Failed samples are dropped; if all fail, returns nan.

    Returns normalised Shannon entropy in [0.0, 1.0].
    """
    _eprint(f"    signal=logprob_based  n_samples={n_samples} concurrency={max_concurrency}")

    def _one(i: int):
        label = f"logprob {i+1}/{n_samples}"
        _eprint(f"      {label} ...")
        try:
            resp = _api_call(
                client, label,
                model=model, max_tokens=4, temperature=1.0,
                messages=[{"role": "user", "content": full_prompt}],
            )
            raw = resp.content[0].text.strip().lower()
            tok = raw.split()[0].rstrip(".,;:") if raw else "unknown"
            _eprint(f"      {label} → '{tok}'")
            return tok
        except Exception as exc:
            _eprint(f"      {label} FAILED: {exc}")
            return None

    with ThreadPoolExecutor(max_workers=max_concurrency) as pool:
        tokens = list(pool.map(_one, range(n_samples)))

    good = [t for t in tokens if t is not None]
    if not good:
        _eprint(f"    signal=logprob_based  → ALL SAMPLES FAILED — returning nan")
        return float("nan")

    counts = Counter(good)
    total = sum(counts.values())
    probs = [c / total for c in counts.values()]
    entropy = -sum(p * math.log(p) for p in probs if p > 0)
    max_entropy = math.log(max(len(counts), 2))
    result = min(1.0, entropy / max_entropy)
    _eprint(f"    signal=logprob_based  → entropy={result:.3f}  ({len(good)}/{n_samples} samples ok, dist={dict(counts)})")
    return result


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
    max_concurrency: int = 5,
    **kwargs,
) -> float:
    """
    Runs the case n times concurrently and measures answer disagreement.

    Returns the fraction of responses that differ from the majority answer.
    0.0 = perfect agreement, 1.0 = all responses differ. nan if all calls fail.
    """
    _eprint(f"    signal=self_consistency n={n} concurrency={max_concurrency}")

    def _one(i: int):
        label = f"consistency {i+1}/{n}"
        _eprint(f"      {label} ...")
        try:
            resp = _api_call(
                client, label,
                model=model, max_tokens=16,
                messages=[{"role": "user", "content": full_prompt}],
            )
            raw = resp.content[0].text.strip().lower()
            tok = raw.split()[0].rstrip(".,;:") if raw else "unknown"
            _eprint(f"      {label} → '{tok}'")
            return tok
        except Exception as exc:
            _eprint(f"      {label} FAILED: {exc}")
            return None

    with ThreadPoolExecutor(max_workers=max_concurrency) as pool:
        tokens = list(pool.map(_one, range(n)))

    good = [t for t in tokens if t is not None]
    if not good:
        _eprint(f"    signal=self_consistency → ALL SAMPLES FAILED — returning nan")
        return float("nan")

    majority = Counter(good).most_common(1)[0][0]
    result = sum(1 for t in good if t != majority) / len(good)
    _eprint(f"    signal=self_consistency → disagreement={result:.3f}  (dist={dict(Counter(good))})")
    return result
