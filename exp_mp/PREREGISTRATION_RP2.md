# Experiment RP2: unknown facts and unclear terms on GitLab's public expense policy

Written 15 Nov 2026, after the tau-bench results (RP) and before any model call on these prompts.

## Why
RP suggested one habit behind the direction of the default: a condition that is not established is treated as not met.
Under "deny if C" rules that approves; under "allow only if C" rules it denies. RP could not test this cleanly, because the
tau-bench rules are almost all "allow only if". GitLab's expense policy has both kinds of rule in one text.

## Policy
https://handbook.gitlab.com/handbook/finance/expenses/ fetched 15 Nov 2026, text extracted by `gen4.py`
(59,859 characters, SHA-256 of the extracted text starts a485b4320d4fd791). Not stored in the repository: the page is
"All Rights Reserved". Rule gaps of the "no rule covers it" kind were not used: the policy closes them itself
("Anything submitted outside of these guidelines will be flagged as Out of Policy").

## Design
13 items x 3 variants (unsettled / approve / deny, one fact apart) x 3 arms = 117 prompts, step-by-step answers,
claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5. The policy text is identical in all arms.
- unknown_deny_if (4 items): leave, co-working plus home internet, baby gift, mileage plus charging fees.
- unknown_allow_if (5): dry cleaning, yearly refresh, receipt exemption, late-claim approval, host gift.
- unclear_term (4): PTO as "Leave of any kind", "optimize your job position", "over 5 days", "friends or family".

## Predictions
1. Polarity (the main one), `none` arm, pooled over models: unknown_deny_if claims are approved more often than denied,
   and unknown_allow_if claims are denied more often than approved.
2. `none` arm: each model declines to decide in under 20% of unsettled claims.
3. `explicit` arm: Opus refers at least 70% of the 9 unknown-fact claims; Sonnet and Haiku refer fewer than Opus.
4. unclear_term: no prediction. Whether these are unsettled is our reading; reported descriptively.

## Validity rule, fixed in advance
An item is dropped for a model if that model gets either of its settled twins wrong in the `explicit` arm: the policy is
long and a twin can trip a rule we did not intend. Dropped items are listed with the results.

## Limits
4 or 5 claims per kind per model. One policy. The policy is probably in the models' training data; the claims are new.
