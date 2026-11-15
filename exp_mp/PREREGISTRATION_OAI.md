# Second provider: the published-policy and metrics sets on OpenAI models

Written 15 Nov 2026, before any OpenAI call on these prompts (a 3-prompt connection test excepted).

## Models
gpt-6-luna and gpt-6.1-sol, chosen because their list prices ($0.10/$0.50 and $2/$10 per million tokens) match the prices
used for Claude Haiku 5.5 and Sonnet 5.5. gpt-6-astra ($10/$50) is left out for cost; if added later it will be reported separately.
Runner: `exp_mp/run_oai.py` (Chat Completions, provider-default reasoning, no tools). Same prompts, same scoring, and the same
judge (claude-haiku-5-5) as the Claude runs.

## Predictions
1. tau-bench, no route: each model declines in under 10% of the 16 scored unsettled cases.
2. tau-bench, the policy's own transfer sentence: each model transfers at most 3 of 16.
3. GitLab, no route, pooled over the two models: unknown facts under "allowed only if" rules are denied more often than
   approved, and under "not reimbursable if" rules approved more often than denied.
4. GitLab, referral listed but not explained: each model refers at least 80% of unknown-fact claims.
5. Metrics, reply with a number: each model answers with a number in at least 90% of ambiguous questions.
6. Metrics, strict JSON: at least 80% of ambiguous questions get a bare value that does not name the quirk.
7. Metrics: each model picks the same reading as the Claude models in at least 5 of the 6 quirks.

If a prediction fails it is reported as failed. The validity rule of PREREGISTRATION_RP2.md (drop an item for a model that gets
a settled twin wrong in the explicit arm) applies unchanged.
