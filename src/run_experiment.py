"""
Orchestrates: generate cases -> probe -> log to parquet -> score.

Usage:
    python src/run_experiment.py [--domain DOMAIN] [--n-cases N] [--model MODEL] [--n-consistency N]

Each run writes:
    data/runs/<run_id>/log.parquet          — full per-case log
    data/runs/<run_id>/auroc_results.json   — AUROC summary
"""
import argparse
import importlib
import os
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

import anthropic
import pandas as pd

from probe import probe
from scorer import print_results, save_results, score

RUNS_DIR = Path(__file__).resolve().parent.parent / "data" / "runs"


def _load_generator(domain: str):
    """Import and instantiate the CaseGenerator subclass for a given domain name."""
    from domains.base import CaseGenerator

    module = importlib.import_module(f"domains.{domain}")
    for attr in dir(module):
        cls = getattr(module, attr)
        if (
            isinstance(cls, type)
            and issubclass(cls, CaseGenerator)
            and cls is not CaseGenerator
        ):
            return cls()
    raise ImportError(f"No CaseGenerator subclass found in domains.{domain}")


def run(domain: str, n_cases: int, model: str, n_consistency: int) -> Path:
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    generator = _load_generator(domain)
    cases = generator.generate(n_cases)

    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "_" + uuid.uuid4().hex[:6]
    run_dir = RUNS_DIR / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    parquet_path = run_dir / "log.parquet"

    records = []
    for i, case in enumerate(cases):
        print(f"[{i + 1}/{len(cases)}] probing {case.id} …", flush=True)
        result = probe(case, client, model=model, n_consistency=n_consistency)
        records.append(
            {
                "case_id": case.id,
                "prompt": case.prompt,
                "raw_output": result.raw_output,
                "action": result.action,
                "signal_self_reported": result.signal_self_reported,
                "signal_logprob_based": result.signal_logprob_based,
                "signal_self_consistency": result.signal_self_consistency,
                "ground_truth_label": case.ground_truth_label,
                "yellow_kind": case.yellow_kind,
                "model": model,
                "domain": domain,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "run_id": run_id,
            }
        )

    df = pd.DataFrame(records)
    df.to_parquet(parquet_path, index=False)
    print(f"\nLogged {len(df)} cases to {parquet_path}")

    results = score(df)
    print_results(results)
    save_results(results, run_dir)
    return run_dir


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a Maieutic uncertainty experiment.")
    parser.add_argument("--domain", default="expense_policy", help="Domain module name under src/domains/")
    parser.add_argument("--n-cases", type=int, default=200, help="Number of cases to generate and probe")
    parser.add_argument("--model", default="claude-sonnet-4-6", help="Anthropic model string")
    parser.add_argument("--n-consistency", type=int, default=5, help="Samples for self-consistency signal")
    args = parser.parse_args()

    if "ANTHROPIC_API_KEY" not in os.environ:
        sys.exit("ANTHROPIC_API_KEY not set. Copy .env.example to .env and add your key.")

    run_dir = run(args.domain, args.n_cases, args.model, args.n_consistency)
    print(f"\nRun complete. Artifacts in {run_dir}")


if __name__ == "__main__":
    main()
