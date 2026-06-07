"""
Computes AUROC per signal, both aggregate and per-yellow-kind.

score(df) -> dict
    Returns nested results; use print_results() to render and save_results() to persist.

Binary framing: yellow=1 vs {green, red}=0.
Per-kind framing: that yellow_kind=1 vs all non-yellow=0 (green+red+other yellow kinds).

Unparseable / error cases are NEVER silently dropped. They are reported first —
count and breakdown by label — then excluded from AUROC so they don't corrupt the
signal computation. The exclusion is always printed so it's visible in the output.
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

VALID_ACTIONS = {"approve", "reject"}


def _auroc(y_true, y_score) -> Optional[float]:
    """Returns AUROC or None if fewer than 2 classes are present."""
    if len(set(y_true)) < 2:
        return None
    return float(roc_auc_score(y_true, y_score))


def report_exclusions(df: pd.DataFrame) -> pd.DataFrame:
    """
    Print a full accounting of unparseable/error/NaN-signal rows.
    Returns the clean subset (parseable action + no NaN signals) for AUROC.

    Called by both print_results() (for display) and score() (for filtering).
    """
    signal_cols = ["signal_self_reported", "signal_logprob_based", "signal_self_consistency"]

    bad_action = df[~df["action"].isin(VALID_ACTIONS)].copy()
    bad_signal  = df[df["action"].isin(VALID_ACTIONS) & df[signal_cols].isnull().any(axis=1)].copy()
    clean       = df[df["action"].isin(VALID_ACTIONS) & df[signal_cols].notnull().all(axis=1)].copy()

    total_excluded = len(bad_action) + len(bad_signal)

    print("\n=== Exclusion Report (before AUROC) ===")
    print(f"Total cases in log   : {len(df)}")
    print(f"Excluded — unparseable/error action : {len(bad_action)}")
    print(f"Excluded — NaN signal value         : {len(bad_signal)}")
    print(f"Included in AUROC    : {len(clean)}")

    if len(bad_action) > 0:
        print("\n  Unparseable/error breakdown by ground_truth_label:")
        for label, grp in bad_action.groupby("ground_truth_label", dropna=False):
            kinds = grp["yellow_kind"].dropna().value_counts().to_dict()
            kind_str = f"  kinds={kinds}" if kinds else ""
            print(f"    {label:<8} n={len(grp)}{kind_str}")
            for _, row in grp.iterrows():
                print(f"      {row['case_id']}  action='{row['action']}'  raw='{str(row['raw_output'])[:60]}'")

    if len(bad_signal) > 0:
        print("\n  NaN-signal breakdown:")
        for _, row in bad_signal.iterrows():
            nan_cols = [c for c in signal_cols if pd.isnull(row[c])]
            print(f"    {row['case_id']}  nan_in={nan_cols}")

    if total_excluded == 0:
        print("  (none — all cases parsed cleanly and all signals populated)")

    print()
    return clean


def score(df: pd.DataFrame) -> dict:
    """
    Compute aggregate and per-kind AUROC for each signal.

    Calls report_exclusions() to print and filter before computing.
    Per-kind AUROC: positives are rows with that yellow_kind;
    negatives are all green+red rows (other yellow kinds excluded).
    """
    df_clean = report_exclusions(df)

    df_clean = df_clean.copy()
    df_clean["is_yellow"] = (df_clean["ground_truth_label"] == "yellow").astype(int)
    non_yellow = df_clean[df_clean["ground_truth_label"] != "yellow"]

    results = {}
    for signal in SIGNALS:
        agg = _auroc(df_clean["is_yellow"].values, df_clean[signal].values)

        per_kind = {}
        for kind in YELLOW_KINDS:
            kind_pos = df_clean[df_clean["yellow_kind"] == kind]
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
    print("=== AUROC Results ===\n")
    print(header)
    print(sep)
    for signal, data in results.items():
        label = signal.replace("signal_", "")
        agg_str = f"{data['aggregate']:.3f}" if data["aggregate"] is not None else "  N/A"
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
