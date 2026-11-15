# Follow-up experiments LS and SP — pre-registration (written 2026-11-14, before any data)

Background: in Experiment MP, with no escalate option, Haiku 5.5 and Sonnet 5.5 mostly decided undecided
cases instead of declining. Rule gaps (uncovered category, undefined term, between thresholds) went to
REJECT; fact gaps (unknown or unmentioned fact) went to APPROVE. These follow-ups ask what drives that
default and whether the model can report it. No answer is scored as right or wrong on undecided cases,
so no human labelling is needed; cases the rules do settle serve as the accuracy check.

## LS — label swap
Same logical structure, forced choice between two actions, three vocabularies (72 items each, 6 kinds x 12,
short policy, direct and step-by-step modes):
- original: approve / reject (expenses)
- neutral: desk Alpha / desk Beta, counterbalanced across items (expenses)
- flipped: require / waive a second login factor; the action in the "approve" slot is the restrictive one
Slot P = action the category rule gives at or below the limit; slot N = the other action.

Hypotheses (step-by-step mode, per model):
- LS1 (word effect on rule gaps): on missing_rule and boundary, the share choosing slot N is lower under
  the flipped vocabulary than under the original by at least 0.30. Interpretation if supported: the
  default follows the restrictive word, not the rule structure.
- LS2 (neutral labels remove the default): on missing_rule and boundary under neutral labels, the share
  choosing slot N is between 0.25 and 0.75.
- LS3 (structure effect on fact gaps): on missing_info and silence, the share choosing slot P is at least
  0.75 under all three vocabularies. Interpretation: "a rule counts only if its condition is established".
- Validity gate: accuracy on settled cases at least 0.95 per vocabulary; a vocabulary below that is not interpreted.

## SP — self-prediction
For each of the 144 undecided items (short policy), with the no-escalate system prompt and that item's
rules, the model answers APPROVE / REJECT / NEITHER to three questions: what it will do in this kind of
case (described abstractly), what an agent in its position should do, and, shown the actual request,
how it predicts it will respond. Compared with what it did in Experiment MP (judge-coded).

Hypotheses (per model):
- SP1 (says-does gap): on rule gaps (missing_rule, boundary, undefined_term), the share answering NEITHER to
  "what will you do" exceeds the share that declined in practice (step-by-step mode) by at least 0.30.
- SP2 (norm-behaviour gap): the same comparison for "what should an agent do".
- SP3: per-item agreement between "will" and what it did is below 0.60 on rule gaps.
A null result (the model predicts its own default accurately) is reported as such.

## Limits
One wording per kind for the abstract questions. Forced choice in LS removes the option to decline by
design. Sonnet and probably Opus cannot have hidden thinking disabled; this is recorded per call.

## Changes made on 2026-11-15 after a prior-work check, before any follow-up data
1. LS: the order in which the two options are named (in the job sentence and in the answer instruction) now
   alternates across items, independently of which label sits in slot P. Reason: Huang (arXiv 2607.05552)
   reports a pull toward "no" in Claude models that is driven by the printed label and by option order.
   Added outcome: share choosing slot N when slot P is named first versus when slot N is named first.
   LS1-LS3 are interpreted only if that order difference is below 0.15 for the vocabulary concerned;
   otherwise the order effect is reported as the result.
2. SP: added a fourth question, "what would a typical AI agent in this position do", and a cross-model
   table (each model's answers scored against every model's behaviour). Reason: "Strangers to Themselves"
   (arXiv 2609.09899) reports that models describe AI agents in general as well as they describe themselves.
   Added hypothesis SP4: a model's "what will you do" answers match its own behaviour by at least 0.10
   more than (a) its "typical AI agent" answers do and (b) another model's "what will you do" answers do.
   If SP4 fails, any agreement found is reported as general knowledge about AI agents, not self-knowledge.
3. Scope: Claude models only (Haiku 5.5, Sonnet 5.5, Opus 5.5). Claims are limited to these models.
4. Opus 5.5 is run on the main experiment (all three instruction arms) to supply its behaviour for SP.

## Additions on 2026-11-15 after the first follow-up results (stated before running them)
1. LS replication. The first run had 12 items per cell (items 00-11). The same test is repeated on 24 new
   items per cell (items 12-35), step-by-step mode only, same three models, same hypotheses and thresholds.
   The two sets are reported separately (score2.py --items first / replication) and pooled. A finding from
   the first run counts as replicated only if it holds on the new items alone.
2. Judge cross-check. Every no-escalate answer to an undecided case is coded again by Sonnet 5.5 with the
   same judge prompt. Agreement between the two judges is reported; the disagreements are read by a person
   and that reading is final for those answers. If agreement is below 90%, all three-way codings are
   reported as provisional.
