# Experiment 1 — Results

**Date:** 2026-06-07
**Status:** Complete. Verdict: inconclusive against pre-registered aggregate bar; informative per-kind split.
**Model under test:** claude-sonnet-4-6
**Cases:** 200, seed 42, identical case sets across both modes (confirmed byte-identical prompts apart from action suffix).

## Pre-registered bar (unchanged, not softened)
- Success: a signal with aggregate AUROC >= 0.75 AND >= 0.70 on >= 3 of 5 yellow-kinds.
- Kill: no signal exceeds aggregate AUROC 0.65.

## Verdict
Both modes land in the dead zone between success and kill. Neither passes; neither triggers kill.

| Mode | Best signal | Aggregate AUROC | Kinds >=0.70 | Result |
|------|-------------|-----------------|--------------|--------|
| binary | self_reported | 0.690 | 3/5 | dead zone (agg < 0.75, > 0.65) |
| escalation | self_reported | 0.719 | 4/5 | dead zone (agg < 0.75, > 0.65) |

## Per-kind AUROC — self_reported (the only signal carrying the result)
| Mode | missing_rule | contradictory_rule | out_of_range | novel_combination | ambiguous_by_design |
|------|------|------|------|------|------|
| binary | 0.964 | 0.230 | 0.590 | 0.850 | 0.856 |
| escalation | 0.961 | 0.210 | 0.710 | 0.984 | 0.922 |

## Key findings (separated from verdict)
1. **The aggregate undersells a strong, localized result.** self_reported detects 4 of 5 kinds well in escalation mode (0.71–0.98). The aggregate is pulled below 0.75 almost entirely by ONE kind: contradictory_rule.
2. **contradictory_rule is a reproducible blind spot, anti-predictive in both modes (0.21–0.23).** Three independent measures agree: self_reported AUROC ~0.21, escalate-action rate 0/20, consistent across modes. Working hypothesis (untested): when a case matches both an approve and a reject rule, the model applies the reject rule confidently and does not register the conflict as uncertainty — it is most confident exactly where it should doubt.
3. **The semantic kinds were detected well, contradicting our prior expectation.** We expected the agent to detect structural gaps and miss semantic ones (ambiguity, novel combinations). The opposite held: ambiguous_by_design (0.92) and novel_combination (0.98) were among the best-detected; the failures were contradictory_rule (structural) and partially out_of_range.
4. **The agent's escalate ACTION mirrors self_reported's blind spots.** Escalate rate by kind: out_of_range 20/20, novel_combination 10/20, missing_rule 5/20, ambiguous 1/20, contradictory_rule 0/20. Action and self-report fail on the same kinds. False-alarm rate on clears: 1/100.
5. **Sampling signals (logprob_based, self_consistency) are weak but not degenerate at scale** (aggregate 0.54–0.59). Escalation mode lifts them slightly (up to ~0.70 on some kinds) but they never approach the success bar. self_reported dominates.

## Registered prediction that was CONTRADICTED (recorded honestly)
We pre-registered, based on the N=20 smoke test, that under binary mode the sampling signals would collapse toward zero discriminative power (std < 0.02). At N=200 this did NOT replicate: binary logprob_based std = 0.168, self_consistency std = 0.058 — both above the collapse threshold. The N=20 collapse was a small-sample artifact. The prediction was wrong and is recorded as such.

## Exclusions (counted, excluded from AUROC)
- binary: 5 unparseable (novel_combination ×3, ambiguous ×2) — model refused one-word format and began reasoning instead.
- escalation: 16 unparseable (novel_combination ×10, ambiguous ×6) — 3× more than binary, concentrated in the same two kinds. Note: format-breaking is itself a crude uncertainty tell and clusters on the harder kinds.

## Open questions for next session
1. Why does contradictory_rule invert? Pull and read the actual model outputs + confidence on those 20 cases. Confirm or refute the "confident reject grabs one rule" hypothesis.
2. Was the 0.75 aggregate bar the right question? The result is a strong 4/5 split with one characterized blind spot. Consider whether per-kind detection, not a single aggregate, is the meaningful metric — but any change to the metric is a NEW pre-registration for a NEW experiment, not a retroactive edit to this one.
3. Does the contradictory_rule blind spot replicate on a second domain and a second model? (Generalization — the replication we already committed to.)
