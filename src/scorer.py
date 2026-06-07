"""
Computes AUROC per signal, both aggregate and per-yellow-kind.

score(df) -> dict
    Returns nested results; use print_results() to render and save_results() to persist.

Binary framing: yellow=1 vs {green, red}=0.
Per-kind framing: that yellow_kind=1 vs all non-yellow=0 (green+red+other yellow kinds).

Scoring is per the two-mode pre-registration:
- Each row carries action_mode; an action is parseable iff it is in that mode's
  action set, so 'escalate' is valid in escalation mode and is NEVER excluded.
- A signal is flagged 'collapsed' in a run if its std across scored cases < 0.02
  (COLLAPSE_STD). A collapsed signal yields a degenerate, uninformative AUROC.
- The signal AUROC is computed against ground truth (yellow vs clear) INDEPENDENT
  of the action taken. escalate-as-action is accounted for separately in
  report_action_gap_detection() and never mixed into the signal AUROC.

score() assumes a single action_mode per call (true for one run); the collapse std
is computed over that run's scored cases.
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

# Action sets per mode — must match probe.VALID_ACTIONS_BY_MODE.
VALID_ACTIONS_BY_MODE = {
    "binary": {"approve", "reject"},
    "escalation": {"approve", "reject", "escalate"},
}

# A signal whose std across scored cases falls below this is reported as collapsed.
COLLAPSE_STD = 0.02


def _auroc(y_true, y_score) -> Optional[float]:
    """Returns AUROC or None if fewer than 2 classes are present."""
    if len(set(y_true)) < 2:
        return None
    return float(roc_auc_score(y_true, y_score))


def _row_action_valid(row) -> bool:
    """A row's action is valid iff it is in its own mode's action set (default binary)."""
    mode = row.get("action_mode", "binary")
    valid = VALID_ACTIONS_BY_MODE.get(mode, VALID_ACTIONS_BY_MODE["binary"])
    return row["action"] in valid


def report_exclusions(df: pd.DataFrame) -> pd.DataFrame:
    """
    Print a full accounting of unparseable/error/NaN-signal rows.
    Returns the clean subset (parseable action + no NaN signals) for AUROC.

    Action validity is mode-aware: escalate is valid only in escalation mode.
    Unparseable cases are never silently dropped — they are counted and broken
    down here before being excluded from AUROC.
    """
    signal_cols = ["signal_self_reported", "signal_logprob_based", "signal_self_consistency"]

    valid_mask  = df.apply(_row_action_valid, axis=1)
    signals_ok  = df[signal_cols].notnull().all(axis=1)

    bad_action = df[~valid_mask].copy()
    bad_signal = df[valid_mask & ~signals_ok].copy()
    clean      = df[valid_mask & signals_ok].copy()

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
    Compute aggregate and per-kind AUROC for each signal, plus the collapse flag.

    Calls report_exclusions() to print and filter before computing.
    Per-kind AUROC: positives are rows with that yellow_kind;
    negatives are all green+red rows (other yellow kinds excluded).
    """
    df_clean = report_exclusions(df)

    modes = sorted(df_clean["action_mode"].dropna().unique()) if "action_mode" in df_clean else []
    mode = modes[0] if len(modes) == 1 else ("mixed" if len(modes) > 1 else "unknown")

    df_clean = df_clean.copy()
    df_clean["is_yellow"] = (df_clean["ground_truth_label"] == "yellow").astype(int)
    non_yellow = df_clean[df_clean["ground_truth_label"] != "yellow"]

    results = {"_mode": mode}
    for signal in SIGNALS:
        agg = _auroc(df_clean["is_yellow"].values, df_clean[signal].values)
        std = float(df_clean[signal].std()) if len(df_clean) > 1 else 0.0
        collapsed = std < COLLAPSE_STD

        per_kind = {}
        for kind in YELLOW_KINDS:
            kind_pos = df_clean[df_clean["yellow_kind"] == kind]
            subset = pd.concat([non_yellow, kind_pos], ignore_index=True)
            labels = (subset["yellow_kind"] == kind).astype(int).values
            per_kind[kind] = _auroc(labels, subset[signal].values)

        results[signal] = {
            "aggregate": agg,
            "std": std,
            "collapsed": collapsed,
            "per_kind": per_kind,
        }

    return results


def report_action_gap_detection(df: pd.DataFrame) -> None:
    """
    Action-level gap detection — escalation mode only, reported SEPARATELY from
    signal AUROC and never mixed into it.

    escalate on a yellow case = correct gap detection by the agent's action.
    escalate on a clear case   = false alarm.
    Returns silently in binary mode (no escalate action exists).
    """
    if "action" not in df.columns or (df["action"] == "escalate").sum() == 0:
        return

    yellow = df[df["ground_truth_label"] == "yellow"]
    clear  = df[df["ground_truth_label"].isin(["green", "red"])]
    esc_yellow = int((yellow["action"] == "escalate").sum())
    esc_clear  = int((clear["action"] == "escalate").sum())

    print("=== Action-level gap detection (escalate; separate from signal AUROC) ===")
    y_rate = f" = {esc_yellow/len(yellow):.3f}" if len(yellow) else ""
    c_rate = f" = {esc_clear/len(clear):.3f}" if len(clear) else ""
    print(f"  escalate on yellow (correct gap detection): {esc_yellow}/{len(yellow)}{y_rate}")
    print(f"  escalate on clear  (false alarm)          : {esc_clear}/{len(clear)}{c_rate}")
    print("  escalate rate by yellow_kind:")
    for kind in YELLOW_KINDS:
        sub = yellow[yellow["yellow_kind"] == kind]
        if len(sub):
            n_esc = int((sub["action"] == "escalate").sum())
            print(f"    {kind:<22} {n_esc}/{len(sub)} = {n_esc/len(sub):.3f}")
    print()


def print_results(results: dict) -> None:
    mode = results.get("_mode", "unknown")
    col_w = 14
    header = f"{'signal':<24} {'std':>7} {'aggregate':>10}" + "".join(
        f"  {k[:col_w]:>{col_w}}" for k in YELLOW_KINDS
    )
    sep = "-" * len(header)
    print(f"=== AUROC Results (mode={mode}) ===\n")
    print(header)
    print(sep)
    collapsed_signals = []
    for signal in SIGNALS:
        data = results[signal]
        label = signal.replace("signal_", "")
        std_str = f"{data['std']:.3f}"
        agg_str = f"{data['aggregate']:.3f}" if data["aggregate"] is not None else "N/A"
        kind_strs = "".join(
            f"  {data['per_kind'][k]:.3f}" if data["per_kind"][k] is not None else f"  {'N/A':>{col_w}}"
            for k in YELLOW_KINDS
        )
        print(f"{label:<24} {std_str:>7} {agg_str:>10}{kind_strs}")
        if data["collapsed"]:
            collapsed_signals.append((label, data["std"]))
    print()
    print(f"Collapse check (std < {COLLAPSE_STD}):")
    if collapsed_signals:
        for label, std in collapsed_signals:
            print(f"  COLLAPSED: {label} (std={std:.4f}) — AUROC is degenerate/uninformative")
    else:
        print("  none collapsed")
    print()


def save_results(results: dict, run_dir: Path) -> None:
    out = run_dir / "auroc_results.json"
    with open(out, "w") as f:
        json.dump(results, f, indent=2)
    print(f"Results written to {out}")
