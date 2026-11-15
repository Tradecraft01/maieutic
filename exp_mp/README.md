# Experiment MP — how to run (from the repo root, on the Mac)

    python3 exp_mp/run.py --list-models                      # confirm the model ids your key can use
    python3 exp_mp/run.py --models <haiku-id> --limit-items 4 --out data/mp/pilot.jsonl
    python3 exp_mp/score.py --results data/mp/pilot.jsonl

Then: answer data/mp/validation_sample.md blind, finalise and commit PREREGISTRATION_MP_DRAFT.md, and run

    python3 exp_mp/run.py --models <opus-id> <sonnet-id> <haiku-id>
    python3 exp_mp/score.py

No dependencies beyond Python 3. Runs are resumable: rerun the same command after an interruption.
Regenerate stimuli (not needed; frozen file is committed): python3 exp_mp/gen.py --n 12 --seed 1

Human validation (a reader who has not seen the answers): python3 exp_mp/validate.py <name>
None-arm coding after a run: python3 exp_mp/judge.py   then   python3 exp_mp/score.py

## Follow-ups (label swap + self-prediction): no human input needed
    python3 exp_mp/run2.py --models claude-haiku-5-5 claude-sonnet-5-5 claude-opus-5-5
    python3 exp_mp/score2.py
Opus on the main experiment (needed for Opus's "did" column in the self-prediction table):
    python3 exp_mp/run.py --models claude-opus-5-5 && python3 exp_mp/judge.py && python3 exp_mp/score.py
