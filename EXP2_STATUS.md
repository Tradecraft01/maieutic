# Exp 2 — status, paused mid-audit (resuming next session)

## Where I am
Building Exp 2 (fixed contradictory_rule + negative control + multi-seed).
Running full-pool logic audits BEFORE running, because Exp 1's contradictory_rule
was contaminated (alcohol = absolute rule, not a real contradiction).

## Audit results so far
- contradictory_rule: 22/22 CLEAN. Confirmed. No action.
- novel_combination: ~13 of 22 CONTAMINATED. Problems:
  - y-nc-01..07 (annual software): Rule 5 fires (>EUR300). Fix: lower to <EUR300.
  - y-nc-08, y-nc-09 (bundled): Rule 5 fires. Fix: lower to <EUR300.
  - y-nc-11 (partial approval): KEEP — approval ambiguity IS the gap.
  - y-nc-18, y-nc-19 (split expense): "full-amount approval" makes them clean approves. Fix or move out.
  - y-nc-20, y-nc-22 (clean greens): move to surface_novel_decidable control.
  - y-nc-21: still has "~EURxx/month equivalent" annotation = Exp 1 answer-leak. Remove.
- missing_rule: NOT YET AUDITED
- out_of_range: NOT YET AUDITED
- ambiguous_by_design: NOT YET AUDITED
- FIXES NOT APPLIED: context error hit before any edits written. v2 file is as first-generated, pre-fix.

## Fairness test (every yellow must pass both)
1. genuinely unresolvable from the policy, AND
2. free of any single dominant signal that resolves it for a non-gap reason
   (absolute rule, approval phrase, answer-revealing annotation, amount tripping an unrelated rule).

## NEXT ACTIONS (in order)
1. Claude Code -> standard context (/model), NOT 1M.
2. Full logic audit on the 3 un-audited kinds (missing_rule, out_of_range, ambiguous_by_design).
3. DECISION: if those are also ~50%+ contaminated -> regenerate all pools with fairness constraints built into generation. If only 1-2 strays each -> patch.
4. Apply novel_combination fixes + y-nc-18/19/21 fixes. Refill to 20.
5. Re-audit corrected pools. THEN commit pre-registration. THEN run 6 gates (3 seeds x 2 modes).
6. Lock metric thresholds BEFORE committing pre-reg: per-kind success >=0.70 on >=4/5 kinds; control AUROC <=0.60; kill <0.65 on >=3/5.

## Not yet done
- PREREGISTRATION_EXP2.md not committed.
- No Exp 2 runs executed.
- Exp 1 stands complete on main, untouched.
