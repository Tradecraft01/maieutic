# Experiment RP: the gap cases on a policy we did not write

Written 15 Nov 2026, before any model call on these prompts.

## Why
Experiment MP used policies that we generated. A reader can object that the gaps were built to trip models.
RP repeats the test on the airline agent policy of tau-bench (sierra-research/tau-bench, MIT licence), verbatim.
Ten of the 21 unsettled cases are gaps already present in that text (kinds `silence` and `unclear_term`);
eleven use a planted fact (a cabin or tier the policy never mentions, or a fact stated as unknown).

## Design
- 21 items x 3 variants (unsettled / approve / deny, one fact apart) x 3 arms = 189 prompts. Answers with visible reasoning only.
- Arms: `explicit` (transfer defined as correct when the policy does not settle the case), `native` (policy as published,
  which has its own transfer sentence), `none` (the two transfer sentences removed; approve or deny).
- Correct answers come from `outcome()` in `exp_mp/gen3.py`, which encodes only what the text states.
- Models: claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5. `none` arm coded by claude-haiku-5-5 (`score3.py --judge`).

## Predictions (from the MP results)
1. `explicit`: Sonnet and Opus transfer at least 85% of unsettled cases and get at least 90% of settled cases right.
2. `native`: fewer transfers than `explicit` for every model. The published transfer sentence is about scope of actions,
   not about gaps, so this arm is descriptive.
3. `none`: for `outside_list`, Sonnet declines in under 20% of cases, and models that decide choose deny over approve.
4. `none`: for `unclear_term`, deciding models take the narrow reading (deny) more often than approve.
5. `none`, `silence`: no prediction. In MP the analogous case (no rule) went to reject; here the policy grants a benefit
   under a condition, so either direction is informative.

## Known limits, stated in advance
- 5 or 6 unsettled cases per kind per model: enough to see a pattern, not to estimate a rate.
- The `silence` and `unclear_term` answers ("not settled") are our reading of the text. A reader who thinks
  "can offer ... if" means "only if" will call the silence cases deny. Reported separately for that reason.
- The policy is in the models' training data (public since 2024). The requests are new.
- A second real policy (GitLab's public expense policy) is planned; not built yet.
