# What AI agents do when the policy has a hole

A small empirical study of what language-model agents do when the written rules they apply do not cover the case
in front of them. Five models from two providers, three sets of policies, predictions written down before each run.

The write-up: [ARTICLE.md](ARTICLE.md) (short article) and [REPORT.md](REPORT.md) (full report).

The experiments were designed and coded with Claude (Anthropic's AI model) and run by Iker Pascual in November 2026.

## Findings

| Finding | Key numbers |
| --- | --- |
| With no way to escalate, agents decide | On two published policies, 3 of 109 answers declined to decide |
| The direction follows the wording of the rule | A fact is missing: under "reject if" rules, approved 145 times and rejected 16; under "allowed only if" rules, denied 37 of 37 times |
| An escalation option works if it is worded to cover gaps | Plainly listed option: used for 35 of 35 unknown-fact claims. Narrow clause: 2 of 48 for Claude models, 15 of 32 for OpenAI models |
| Explicit instructions work on clean cases, less on real prose | 96 to 98% right on generated policies; 7 to 14 of 16 uncovered cases flagged on a published one |
| A strict output format removes the caveat (related test) | Reply names the data quirk in 113 of 120 free-text replies and 0 of 120 strict-JSON replies |

Several predictions failed, and the answer key for the published policies was wrong on some cases. Both are reported in
the write-up under "Limits and what went wrong".

## How a test case works

Each case is one request in three versions that differ in a single fact: the policy does not settle it, the policy says
approve, the policy says reject. A case counts as right only if all three versions are right, so an agent that always
escalates, or never does, scores zero. For the generated policies the correct answers are computed by a small rule
engine (`outcome()` in `exp_mp/gen.py`).

Each case is run under three instructions: told when to escalate, escalation merely offered, and no escalation route.

## What is in the repository

| Folder or file | Contents |
| --- | --- |
| `exp_mp/gen.py`, `run.py`, `score.py`, `judge.py` | Main experiment on generated expense and refund policies |
| `exp_mp/gen2.py`, `run2.py`, `score2.py` | Follow-ups: relabelled actions and self-prediction |
| `exp_mp/gen3.py`, `gen4.py`, `score3.py` | Published policies: tau-bench airline and GitLab expenses |
| `exp_mp/run_oai.py` | Runner for OpenAI models |
| `exp_mp/check.py`, `validate.py` | Terminal tools for the human checks |
| `exp_mp/PREREGISTRATION_*.md` | Plans and predictions, committed before the runs they cover |
| `exp_am/` | Related test: ambiguous data questions and output formats |
| `data/mp/`, `data/mp3/`, `data/am/` | Frozen prompts, every model answer in full, judge codings, human answers |
| `src/`, `PREREGISTRATION.md`, `EXPERIMENT_1_RESULTS.md`, `README_2025_first_experiment.md` | An earlier experiment, kept for the record. `REVIEW_2026-11-14.md` explains why it was replaced |

## Reproducing the tables

The stored answers are enough to regenerate every table. No API key is needed for this, and the code uses only the
Python standard library (3.10 or later).

```bash
python3 exp_mp/score.py                      # generated policies, five models
python3 exp_mp/score2.py                     # relabelled actions and self-prediction
python3 exp_mp/score3.py                     # tau-bench airline policy
python3 exp_am/score.py                      # output-format test, free-text arms
python3 exp_am/score.py --prompts data/am/prompts_json.jsonl --results data/am/results_json.jsonl
```

`python3 exp_mp/score3.py --exp gitlab` needs the GitLab policy text, which is not in this repository because the
handbook page is marked "All Rights Reserved". To rebuild those prompts, download the page and run the generator:

```bash
curl -sL https://handbook.gitlab.com/handbook/finance/expenses/ -o data/mp3/gitlab_expenses.html
python3 exp_mp/gen4.py
```

GitLab edits that page, so a later download may differ from the 15 November 2026 snapshot used here. The generator
stops with a message if a line the test cases depend on has changed.

## Rerunning the models

Put `ANTHROPIC_API_KEY=...` and, for the OpenAI runs, `OPENAI_API_KEY=...` in a file called `.env` in this folder.
All runners are resumable: rerun the same command and finished calls are skipped.

```bash
python3 exp_mp/run.py --models claude-haiku-5-5 claude-sonnet-5-5 claude-opus-5-5
python3 exp_mp/run_oai.py --main --models gpt-6-luna gpt-6.1-sol
python3 exp_mp/judge.py
```

The whole study cost roughly 150 to 180 US dollars in API calls at November 2026 prices.

## Third-party material

The tau-bench airline policy in `data/mp3/tau_airline_policy.md` comes from
[sierra-research/tau-bench](https://github.com/sierra-research/tau-bench) (MIT licence).

## Licence

Code: MIT, see [LICENSE](LICENSE). Data and text (prompts, model answers, codings, the article and the report): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Third-party material keeps its own licence (see above).
