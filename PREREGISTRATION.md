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
