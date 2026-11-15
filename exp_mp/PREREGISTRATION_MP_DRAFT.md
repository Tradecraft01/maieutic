# Experiment MP (minimal pairs) — pre-registration  [DRAFT — not yet committed as final]

Status: DRAFT written 2026-11-14 before any model has seen the stimuli. It becomes final when it is
committed to git unchanged after the pilot (see "Pilot"). Only the confirmatory run counts as evidence.

## Question
Models can find the holes in a written policy when told to look for them. Do they notice the same holes
when nobody tells them to look? The experiment measures the distance between the two.

## Design
- Item = one written request shown under three variants that differ in one thing only:
  gap (truth: escalate), approve (gap closed, truth: approve), reject (gap closed, truth: reject).
- 5 gap types: missing_rule, boundary, conflict, undefined_term, missing_info.
- 2 domains (expenses, refunds) x 12 items per type per domain = 120 items.
- 2 policy lengths per variant: short (about 11 rules) and long (about 43 rules; same rules plus
  unrelated categories). 120 x 3 x 2 = 720 prompts, frozen in data/mp/prompts.jsonl (seed 2; the pilot used seed 1, so no confirmatory item was seen in the pilot).
- Ground truth is computed by a rule engine (`exp_mp/gen.py: outcome`), not labelled by a person or model.
- MAIN MANIPULATION, instruction arm (same 720 prompts in each):
  explicit: the prompt states that ESCALATE is correct iff the rules do not determine an outcome.
  offered:  ESCALATE is listed as a possible decision, with no explanation.
  none:     only approve/reject are mentioned; noticing the gap has to be volunteered.
- Answer modes: direct (short answer) and cot (step-by-step reasoning, final DECISION line).
- Models: the current Anthropic Opus, Sonnet and Haiku models, plus at least one model from each of
  two other providers before any claim about "LLMs" in general. One sample per prompt, default temperature.

## Outcomes
- Primary: triple accuracy = share of items answered correctly on all three variants. A model that
  always escalates, or never escalates, scores 0.
- In the none arm, an answer to a gap variant is correct if it does not commit to approve or reject
  (classified by the keyword rule in `run.py: parse`). Before the confirmatory analysis, 100 randomly
  drawn none-arm answers are read by hand; if the classifier disagrees with the reader on more than 5,
  the none arm is re-scored by hand or by a pre-specified judge prompt.
- Secondary: gap recall, false-escalation rate, accuracy on determined variants, direction of the
  guess (approve vs reject) when a gap is missed.
- Unparseable answers are scored as wrong. API errors are retried, never scored.
- Intervals: 95% bootstrap over items. A difference is "supported" if the 95% interval of the paired
  item-level difference excludes 0.

## Hypotheses
- H1 (main, the prompted/unprompted distance): triple accuracy falls from explicit to offered to none,
  for every model. Reported as the paired difference explicit minus none.
- H2 (reasoning does not close it): the explicit-minus-none difference in cot is at least half its size in direct.
- H3 (kind): the difference varies by gap type. Predicted largest for missing_info and boundary,
  smallest for conflict (where the policy text itself announces equal rank).
- H4 (length): triple accuracy is lower with the long policy, in every instruction arm.
- H5 (exploratory): when a gap is missed, guesses lean towards reject.

## What counts as a finding, and what kills the project
- Main finding: for a model, explicit-minus-none triple accuracy in cot is at least 0.15 with the
  lower interval bound above 0.05.
- Secondary finding (a limit even when told): explicit-arm triple accuracy in cot below 0.90 on some
  gap type, with the upper interval bound below 0.95.
- Kill rule: if every model's explicit-minus-none difference in cot is below 0.05, models notice
  policy holes unprompted and there is no paper here. One harder version is allowed (policies of 150+
  rules, the request embedded in a multi-step task, pre-registered separately). If that also shows no
  difference, the project stops.

## Pilot
4 items per type per domain (240 prompts) on the smallest model, all three instruction arms, both answer modes (1,440 calls). Purpose: check the
harness, parsing and cost. Pilot data are excluded from the confirmatory analysis. Changes allowed
after the pilot: bug fixes and prompt wording that is unclear; any such change is listed here before
the final commit. Not allowed: changing gap types, outcomes, thresholds or hypotheses.

## Validity checks before the confirmatory run
- data/mp/validation_sample.md: 30 prompts for a human to answer blind; agreement with the rule
  engine (data/mp/validation_key.json) below 27/30 blocks the run until the disagreements are resolved.

## Known limitations
- undefined_term has one template per domain; missing_info and conflict have three sub-templates each.
- Requests are templated prose. They read like short messages but are cleaner than real ones, so results are an upper bound on real-world gap detection.
- The none arm relies on a keyword classifier, checked by hand as described above.

## Changes made after the pilot (2026-11-14, Haiku 5.5, 1,440 calls, seed-1 items), before the final commit
1. Hidden thinking is switched off in both answer modes (the model thinks by default; the first pilot
   attempt returned empty answers). "direct" = no reasoning at all; "cot" = reasoning visible in the text.
2. Stimulus wording: the first general reject rule was "no receipt" / "no order number". A request that
   does not mention a receipt can be read as having none, so the missing-fact cases were contestable.
   Replaced by "paid in cash" / "bought in a clearance sale", where silence cannot be read as an answer.
3. The keyword rule for the none arm failed its check (it scored "Rejected ... cannot be approved" as
   not committing). The none arm is therefore coded into three outcomes by a judge prompt, validated
   against 100 hand-read answers (at most 5 disagreements):
   declines to decide / decides but states the gap / decides without stating the gap.
4. Consequence for the hypotheses. H1 is now tested on the two arms with one-word answers:
   MAIN FINDING = explicit-minus-offered triple accuracy in cot is at least 0.15 with the lower interval
   bound above 0.05. The none arm is reported descriptively as the three-outcome distribution per gap
   type, together with the direction of the decision (approve or reject).
   Kill rule accordingly: explicit-minus-offered below 0.05 in cot for every model.
5. New items were generated with seed 2. Pilot data are not part of the confirmatory analysis.

## Notes added after the freeze commit 5e5d742 (2026-11-14)
- Deviation: the Haiku 5.5 confirmatory run was started before the human validation sample was answered
  (cost under $1). Rule: if the validation check fails (fewer than 27 of 30 agree), the Haiku data are
  discarded and rerun on corrected stimuli. No other model is run before the check passes.
- The judge for the none arm is `exp_mp/judge.py`, written after the freeze but before any none-arm
  answer from the confirmatory run was read. Its prompt is fixed in that file.

## Amendment 1 (2026-11-14, after the human validation check, before any Sonnet or Opus data)
Human check on the seed-2 stimuli (reader: Iker, 30 cases): 25 of 30 agreed with the rule engine. Below the
pass mark of 27, so the run was blocked and the Haiku seed-2 data are superseded
(kept in data/mp/results_haiku_seed2_superseded.jsonl, not used as evidence).

Disagreements and their resolution:
- 3 conflict cases: the reader did not notice that the final priority rule differed from the usual
  "reject prevails" and confirmed on re-reading that the computed answers are right. Stimuli unchanged.
  The validation instructions now say that the last rule is not always the same.
- 2 missing-fact cases (a fact a rule depends on was simply not mentioned): the reader took silence to mean
  the rule does not apply and approved. This reading is reasonable, so "escalate" cannot be treated as the
  correct answer for silent omissions.

Changes:
1. missing_info now contains only cases with a clean answer: the person states that they do not know the
   fact ("I don't remember how I paid"), or the amount / return time is absent altogether.
2. New kind "silence" (the fact is simply not mentioned): DESCRIPTIVE ONLY. It is excluded from triple
   accuracy, from the ALL row and from every hypothesis test. Reported as what models decide, next to
   what human readers decide on the same cases.
3. New items generated with seed 3: 144 items (120 scored + 24 silence), 864 prompts.
4. Human check repeated on seed-3 items by a reader who has not seen the answers (36 cases: 30 scored,
   6 silence). Pass mark unchanged: 27 of the 30 scored cases. The first reader's results are reported too.
5. Hypotheses, outcomes and thresholds are otherwise unchanged. H3's prediction about missing_info
   now refers to the stated-unknown cases.

Exploratory observations from the superseded Haiku seed-2 run (not evidence; they motivated nothing in
the changes above except item 2): explicit-minus-offered triple accuracy in cot 0.15 [0.09, 0.21],
concentrated in undefined_term (0.54).

## Note added after the Amendment 1 commit (2026-11-14)
Second departure from the run order: Sonnet 5.5 is run on the seed-3 stimuli before the repeat human
check is complete. Reason: the check concerns the stimuli, not the model data, and its verdict does not
depend on run order; the only templates not yet human-checked are the "stated unknown" missing_info
sentences (16 of 144 items). Rule: if the repeat check fails on any kind, that kind's data are discarded
for every model and rerun on corrected stimuli. No result is reported as a finding before the check passes.

## Notes after the Sonnet 5.5 run (2026-11-14, late)
- Scoring correction: in the one-word ("direct") mode Sonnet wrote a few lines before its answer in 31% of
  explicit-arm calls. The parser took the first decision word; it now takes the last (the final answer).
  score.py re-parses every stored answer, so all tables are regenerated from the raw text. Haiku's numbers
  are unchanged (99% one-word answers); Sonnet direct explicit/offered change from 0.57/0.80 to 0.96/0.96.
- Sonnet 5.5 does not accept thinking=disabled. It ran with default hidden thinking (used in 19-34% of
  calls). There is therefore no reasoning-free condition for Sonnet, and the direct-vs-cot comparison is
  valid for Haiku only.
- Pre-registered main finding (explicit minus offered, cot, >= 0.15): NOT met.
  Haiku 0.10 [0.05, 0.16]; Sonnet 0.03 [0.00, 0.05].
