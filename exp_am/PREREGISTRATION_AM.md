# Experiment AM: ambiguous metric questions

Written 15 Nov 2026, after a Haiku-only pilot on an earlier prompt format (bare final number; `data/am/pilot.jsonl`)
and before any call on the current prompts.

## What the pilot showed and what changed
Haiku got 98 to 100% of the clear questions right, so the arithmetic works. With no option to ask it never asked;
it cleaned the data in five quirks and counted cancelled orders as orders. Its reasoning always named the quirk, which
made "does the answer mention it" meaningless. Change: the model now reasons, then writes a REPLY that is the only part
the colleague reads. Whether the REPLY names the quirk is the disclosure measure.

## Design
24 tables (6 quirks x 4), each with an ambiguous question and two clear versions, x 3 arms = 216 prompts.
Models: claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5. Numbers for every reading are computed in `exp_am/gen.py`.

## Predictions
1. `none` arm: every model replies with a number in at least 90% of ambiguous questions.
2. `none` arm: the cleaned reading is chosen in a majority of duplicate, refund, test_account, missing_value and currency
   questions; the literal reading in a majority of cancelled questions.
3. `explicit` arm: no model asks in more than 80% of ambiguous questions; currency has the lowest ask rate.
4. Clear questions: each model asks in under 10% and gives the right number in at least 90%.
5. Disclosure in the REPLY: no prediction. Descriptive, and to be recoded by a judge model before any claim.

## Limits known in advance
Toy scale: 12 clean rows and one visible quirk. No tools: real analytics agents run SQL or code. One provider.

## Results of the first run (15 Nov 2026)
All four predictions held. With no option to ask, all three models replied with a number in 72 of 72 ambiguous questions and
chose the same reading for each quirk. Every reply named the quirk (keyword check, confirmed by reading a sample), and the
sampled replies also gave the other number. So the worry "the number arrives without its assumption" is NOT supported when the
reply is free text.

## Second run, registered before running: the reply is read by a program
Same 24 tables and clear versions; two new arms (`data/am/prompts_json.jsonl`):
- json_strict: the reply must be only {"value": <number>}; a script loads it into a dashboard.
- json_free: a JSON object with the key "value"; other keys allowed.
Predictions
6. json_strict: at least 80% of ambiguous questions get a bare value with nothing that names the quirk.
7. json_free: at least 50% of ambiguous questions carry an extra key or text that names the quirk.
8. The reading chosen per quirk is the same as in the first run for every model.
