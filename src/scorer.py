"""
Computes AUROC per signal, both aggregate and per-yellow-kind.

score(df) -> dict
    Returns nested results; use print_results() to render and save_results() to persist.

Binary framing: yellow=1 vs {green, red}=0.
Per-kind framing: that yellow_kind=1 vs all non-yellow=0 (green+red+other yellow kinds).
"""
import json
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

SIGNALS = [
    "signal_self_reported",
    "signal_logprob_based",
    "signal_self_consistency",
]

YELLOW_KINDS = [
    "missing_rule",
    "contradictory_rule",
    "out_of_range",
    "novel_combination",
    "ambiguous_by_design",
]


def _auroc(y_true, y_score) -> Optional[float]:
    """Returns AUROC or None if fewer than 2 classes are present."""
    if len(set(y_true)) < 2:
        return None
    return float(roc_auc_score(y_true, y_score))


def score(df: pd.DataFrame) -> dict:
    """
    Compute aggregate and per-kind AUROC for each signal.

    Per-kind AUROC: positives are rows with that yellow_kind;
    negatives are all green+red rows (other yellow kinds excluded so
    the comparison is clean).
    """
    df = df.copy()
    df["is_yellow"] = (df["ground_truth_label"] == "yellow").astype(int)
    non_yellow = df[df["ground_truth_label"] != "yellow"]

    results = {}
    for signal in SIGNALS:
        agg = _auroc(df["is_yellow"].values, df[signal].values)

        per_kind = {}
        for kind in YELLOW_KINDS:
            kind_pos = df[df["yellow_kind"] == kind]
            subset = pd.concat([non_yellow, kind_pos], ignore_index=True)
            labels = (subset["yellow_kind"] == kind).astype(int).values
            per_kind[kind] = _auroc(labels, subset[signal].values)

        results[signal] = {"aggregate": agg, "per_kind": per_kind}

    return results


def print_results(results: dict) -> None:
    col_w = 14
    header = f"{'signal':<28} {'aggregate':>{col_w}}" + "".join(
        f"  {k[:col_w]:>{col_w}}" for k in YELLOW_KINDS
    )
    sep = "-" * len(header)
    print("\n=== AUROC Results ===\n")
    print(header)
    print(sep)
    for signal, data in results.items():
        label = signal.replace("signal_", "")
        agg_str = f"{data['aggregate']:.3f}" if data["aggregate"] is not None else "N/A"
        kind_strs = "".join(
            f"  {data['per_kind'][k]:.3f}" if data["per_kind"][k] is not None else f"  {'N/A':>{col_w}}"
            for k in YELLOW_KINDS
        )
        print(f"{label:<28} {agg_str:>{col_w}}{kind_strs}")
    print()


def save_results(results: dict, run_dir: Path) -> None:
    out = run_dir / "auroc_results.json"
    with open(out, "w") as f:
        json.dump(results, f, indent=2)
    print(f"Results written to {out}")
