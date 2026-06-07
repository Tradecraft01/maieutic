"""
Orchestrates: generate cases -> probe -> checkpoint -> score.

Each completed case is written to log.jsonl immediately (incremental
checkpointing). The parquet is derived from the JSONL at the end.
If the process dies mid-run, the JSONL contains every case that finished.

Usage:
    python src/run_experiment.py [--domain D] [--n-cases N] [--model M]
                                 [--mode binary|escalation]
                                 [--n-consistency N] [--seed S] [--max-concurrency N]

Each run writes:
    data/runs/<run_id>/log.jsonl           — append-per-case checkpoint
    data/runs/<run_id>/log.parquet         — full log (written at end)
    data/runs/<run_id>/auroc_results.json  — AUROC summary
"""
import argparse
import importlib
import json
import math
import os
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

import anthropic
import pandas as pd

from probe import MODES, ProbeResult, probe
from scorer import print_results, report_action_gap_detection, save_results, score

RUNS_DIR = Path(__file__).resolve().parent.parent / "data" / "runs"


def _load_generator(domain: str, seed: int):
    from domains.base import CaseGenerator
    module = importlib.import_module(f"domains.{domain}")
    for attr in dir(module):
        cls = getattr(module, attr)
        if isinstance(cls, type) and issubclass(cls, CaseGenerator) and cls is not CaseGenerator:
            try:
                return cls(seed=seed)
            except TypeError:
                return cls()
    raise ImportError(f"No CaseGenerator subclass found in domains.{domain}")


def _nan_to_none(v):
    return None if isinstance(v, float) and math.isnan(v) else v


def run(
    domain: str,
    n_cases: int,
    model: str,
    mode: str,
    n_consistency: int,
    seed: int,
    max_concurrency: int,
) -> Path:
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    generator = _load_generator(domain, seed)
    cases = generator.generate(n_cases)

    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "_" + uuid.uuid4().hex[:6]
    run_dir = RUNS_DIR / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    jsonl_path = run_dir / "log.jsonl"
    parquet_path = run_dir / "log.parquet"

    print(f"Run {run_id}  ({len(cases)} cases, model={model}, mode={mode}, seed={seed}, concurrency={max_concurrency})",
          flush=True)

    completed = 0
    with open(jsonl_path, "w") as jf:
        for i, case in enumerate(cases):
            print(f"\n[{i+1}/{len(cases)}] {case.id}  label={case.ground_truth_label}", flush=True)
            try:
                result = probe(
                    case, client,
                    model=model,
                    mode=mode,
                    n_consistency=n_consistency,
                    max_concurrency=max_concurrency,
                )
            except Exception as exc:
                # Whole-probe failure (should not happen with per-signal isolation, but belt-and-braces)
                print(f"  FATAL probe error for {case.id}: {exc}", file=sys.stderr, flush=True)
                result = ProbeResult(
                    case_id=case.id,
                    raw_output="",
                    action="error",
                    signal_self_reported=float("nan"),
                    signal_logprob_based=float("nan"),
                    signal_self_consistency=float("nan"),
                    error=f"probe_fatal:{type(exc).__name__}:{exc}",
                )

            record = {
                "case_id":                 case.id,
                "prompt":                  case.prompt,
                "raw_output":              result.raw_output,
                "action":                  result.action,
                "signal_self_reported":    _nan_to_none(result.signal_self_reported),
                "signal_logprob_based":    _nan_to_none(result.signal_logprob_based),
                "signal_self_consistency": _nan_to_none(result.signal_self_consistency),
                "ground_truth_label":      case.ground_truth_label,
                "yellow_kind":             case.yellow_kind,
                "model":                   model,
                "domain":                  domain,
                "action_mode":             mode,
                "seed":                    seed,
                "error":                   result.error,
                "timestamp":               datetime.now(timezone.utc).isoformat(),
                "run_id":                  run_id,
            }

            jf.write(json.dumps(record) + "\n")
            jf.flush()   # survive a crash immediately after this case
            completed += 1

            sr  = f"{result.signal_self_reported:.3f}"  if not math.isnan(result.signal_self_reported)  else "nan"
            lb  = f"{result.signal_logprob_based:.3f}"  if not math.isnan(result.signal_logprob_based)  else "nan"
            sc  = f"{result.signal_self_consistency:.3f}" if not math.isnan(result.signal_self_consistency) else "nan"
            err = f"  ERRORS: {result.error}" if result.error else ""
            print(f"  done  action={result.action}  sr={sr}  lb={lb}  sc={sc}{err}", flush=True)

    print(f"\nCheckpointed {completed}/{len(cases)} cases → {jsonl_path}", flush=True)

    # Build parquet from JSONL
    df = pd.read_json(jsonl_path, lines=True)
    df.to_parquet(parquet_path, index=False)
    print(f"Parquet written → {parquet_path}", flush=True)

    # Score — exclusion reporting and NaN filtering is owned by scorer.report_exclusions()
    if len(df) >= 2:
        results = score(df)
        print_results(results)
        report_action_gap_detection(df)   # escalate accounting, separate from signal AUROC
        save_results(results, run_dir)
    else:
        print("Too few rows to compute AUROC.", flush=True)

    return run_dir


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a Maieutic uncertainty experiment.")
    parser.add_argument("--domain",          default="expense_policy")
    parser.add_argument("--n-cases",         type=int, default=200)
    parser.add_argument("--model",           default="claude-sonnet-4-6")
    parser.add_argument("--mode",            default="binary", choices=MODES,
                        help="Action space: 'binary' (approve/reject) or 'escalation' (+escalate)")
    parser.add_argument("--n-consistency",   type=int, default=5,  help="Samples for self-consistency signal")
    parser.add_argument("--seed",            type=int, default=42)
    parser.add_argument("--max-concurrency", type=int, default=5,
                        help="Max concurrent API calls within a single signal's sample loop")
    args = parser.parse_args()

    if "ANTHROPIC_API_KEY" not in os.environ:
        sys.exit("ANTHROPIC_API_KEY not set. Copy .env.example to .env and add your key.")

    run_dir = run(
        args.domain, args.n_cases, args.model, args.mode,
        args.n_consistency, args.seed, args.max_concurrency,
    )
    print(f"\nRun complete. Artifacts in {run_dir}", flush=True)


if __name__ == "__main__":
    main()
