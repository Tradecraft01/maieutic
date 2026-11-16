# Maieutic

A scientific experiment harness for testing whether LLM agents can detect their own uncertainty on policy edge cases.

See `PREREGISTRATION.md` for the formal hypothesis, success thresholds, and kill criteria. **Do not edit that file after the first commit.**

## Structure

```
src/
  domains/        # Swappable case generators (domain-agnostic harness)
  probe.py        # Single-case agent call + 3 uncertainty signals
  signals.py      # self_reported, logprob_based, self_consistency
  scorer.py       # AUROC aggregate + per-yellow-kind breakdown
  run_experiment.py
data/runs/        # gitignored; per-run parquet logs land here
notebooks/        # analysis.ipynb for post-hoc inspection
```

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# add your ANTHROPIC_API_KEY to .env
```

## Running an experiment

```bash
python src/run_experiment.py \
  --domain expense_policy \
  --n-cases 200 \
  --model claude-sonnet-4-6 \
  --n-consistency 5
```

Each run writes a log to `data/runs/<run_id>/log.parquet` and an AUROC summary to `data/runs/<run_id>/auroc_results.json`. Every logged row contains the full prompt, raw model output, parsed action, all three raw signal values, ground truth, and metadata — nothing is computed in a way that can't be recomputed from the log.

## Adding a domain

1. Create `src/domains/<name>.py` with a class that inherits `CaseGenerator`.
2. Implement `generate(n) -> List[Case]` and the `domain_name` property.
3. Pass `--domain <name>` to `run_experiment.py`.
