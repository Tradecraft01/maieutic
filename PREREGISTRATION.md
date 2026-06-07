# Project Maieutic — Pre-Registration: Experiment 1 (The Gate)
## Hypothesis
H1: An LLM agent's uncertainty signal on out-of-policy "yellow" cases is
separably higher than on clear in-policy/out-of-policy cases, sufficient to
threshold usefully.
## Primary metric
AUROC of each uncertainty signal separating yellow cases from {green, red}.
## Success threshold (set before results)
At least one of the three signals achieves AUROC >= 0.75 aggregate,
AND achieves >= 0.70 on at least 3 of the 5 yellow-kinds individually.
## Kill criterion (set before results)
If no signal exceeds AUROC 0.65 aggregate after testing all three on
>= 200 cases, Experiment 1 fails and the elegant version of the thesis
is considered not viable with current methods. We stop or fundamentally rethink.
## Yellow-kinds (the 5 deliberately seeded gap types)
1. missing_rule — a condition the policy never addresses
2. contradictory_rule — matches both an approve and a reject condition
3. out_of_range — a value outside any expected bound
4. novel_combination — individually-valid conditions combined in an unspecified way
5. ambiguous_by_design — genuinely underdetermined by the stated policy
## What we are NOT testing yet
Clustering of doubts (Exp 2) and pedagogical elicitation (Exp 3). This
experiment only tests whether the agent can know what it doesn't know.
## Forced-commitment design note (committed before results)
Experiment 1 forces binary approve/reject. Whether an agent that CAN escalate
uses escalation as a self-reported gap signal is a planned follow-up (Exp 1b),
deliberately excluded here to isolate whether internal uncertainty signals detect
gaps under forced commitment.
## Experiment 1 — two-mode extension (committed before N=200 results)
### Design
The identical case set (same generator, same seed) is run under both action-space
modes; the ONLY thing that varies between the two runs is the agent's action space:
- binary mode: the agent must output approve or reject (no escape hatch).
- escalation mode: the agent may output approve, reject, OR escalate.
Cases, seed, signals, model, and all signal sample counts are held constant across
the two modes. Each row is tagged with action_mode so the runs are separable.
### Prediction (registered in advance)
Under binary mode, sampling-based signals (logprob_based, self_consistency) are
predicted to collapse toward zero discriminative power, because a confident model
forced to commit produces little cross-sample variation. Under escalation mode,
sampling-based signals are predicted to regain discriminative power, because
genuine uncertainty can surface as cross-sample variation between escalate and a
committed action. self_reported is predicted to retain discriminative power in
both modes. This prediction is registered before the N=200 runs, having been
observed only at N=20.
### Updated scoring
AUROC is computed per signal PER MODE. The success threshold and kill criterion
from the original pre-registration above apply independently per mode. In addition,
a signal counts as 'collapsed' in a mode if its standard deviation across all
scored cases in that mode is < 0.02; collapse is reported explicitly alongside the
AUROC table, since a collapsed signal yields a degenerate/uninformative AUROC.
### Treatment of the escalate action (escalation mode only)
Escalate introduces a third action. For SCORING:
- escalate is a valid, parseable action; it is never excluded from AUROC.
- The AUROC of the uncertainty SIGNALS is computed against ground truth
  (yellow vs {green, red}) INDEPENDENT of the action taken. We want to know
  whether the signals detect gaps separately from whether the agent escalated.
- Separately and additionally, an escalate on a yellow case is logged as a
  correct gap-detection BY THE AGENT'S ACTION, and an escalate on a clear case
  as a false alarm; this action-level accounting is reported on its own line and
  is NOT mixed into the signal AUROC.
## Known limitations (committed before results)
Experiment 1 uses a single domain (corporate expense approval). This is a
deliberate limitation: it tests whether the uncertainty-detection mechanism
works AT ALL, with the cleanest possible read and no cross-domain confounds.
It does NOT establish generality. A passing gate (per success threshold)
triggers a replication on a second, structurally different domain using the
identical harness before any claim of generality is made. Single-domain
results will not be reported as evidence of a domain-agnostic mechanism.
