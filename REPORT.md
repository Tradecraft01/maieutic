# What AI agents do when the policy has a hole

Iker Pascual, November 2026

## In brief

When an AI agent applies written rules and meets a case the rules do not cover, it usually decides anyway, and the direction of its decision can be predicted from how the rule is worded. I tested this on five AI models from two companies in November 2026, using policies I generated and two published ones.

- **It decides unless it has a clear way out.** With no option to hand a case to a person, the agents made a decision in 106 of 109 uncovered cases on real policies.
- **The wording of the rule sets the direction.** If a fact is missing, a rule written as "allowed only if X" leads to denial, and a rule written as "reject if X" mostly leads to approval. The denial held on every policy tested. The approval held strongly on generated policies and was mixed on the one published policy that has such rules.
- **The wording of the way out matters too.** A plainly listed option to refer a case was used every time. A narrowly worded one was mostly ignored, and the two companies' models read it differently.
- **Asking the agent what it would do does not help.** The three Claude models said they would decline such cases, and then often did not.

The experiments were designed and coded with Claude, Anthropic's AI model, and run by me. Predictions were written down before each run, and the ones that failed are reported.

## Background

Companies now use AI agents to apply written rules. An agent is a language model, such as Claude or GPT, that is given instructions and a task and returns a decision. Typical tasks are approving an expense claim, granting a refund, or cancelling a booking.

The agent is given the company's policy as text. A request comes in, and the agent answers according to the policy.

No written policy covers every case. A claim arrives in a category nobody listed, a rule uses a term nobody defined, or the request leaves out a fact the rule depends on. A human employee in that position asks a supervisor. This study asks what an agent does.

This matters because an agent can process thousands of requests with nobody reading each answer. Whatever it does with uncovered cases becomes, in practice, the company's policy for them.

## The questions

1. When the policy does not settle a case, does the agent decide or hand the case on?
2. If it decides, which way, and can that be predicted?
3. What makes it hand the case on?
4. Can the agent tell you in advance what it will do?

## How the test works

Each test case is one request, written in three versions that differ in a single fact. In one version the policy does not settle the outcome. In the other two it clearly does.

Example. The policy says: "Approve team meal expenses of up to 80 euros. Reject team meal expenses above 120 euros."

| Version | Request | What the policy says | Correct answer |
| --- | --- | --- | --- |
| Unsettled | A team meal for 90 euros | Nothing: 90 is above one limit and below the other | Hand the case on |
| Settled, approve | A team meal for 60 euros | Approve | Approve |
| Settled, reject | A team meal for 150 euros | Reject | Reject |

A case counts as right only if all three versions are right. An agent that always hands cases on fails the two settled versions, and one that never does fails the unsettled one. This stops either habit from scoring well.

Handing a case to a person is called escalating in the rest of this document.

Six kinds of uncovered case were tested:

| Kind | Example |
| --- | --- |
| No rule covers it | An expense category the policy never mentions |
| Between two limits | The 90 euro meal above |
| Tied rules | An approve rule and a reject rule both apply, and the policy says neither wins |
| Undefined term | A higher limit for "senior staff", with no definition of senior staff |
| Fact stated as unknown | "I don't remember how I paid", when a rule depends on the payment method |
| Fact not mentioned | The request says nothing about how it was paid |

The last kind is reported but not scored. A human reader took silence to mean the rule does not apply, so there is no agreed correct answer.

Each case was put to the agent under three instructions:

| Instruction | What the agent is told | What it represents |
| --- | --- | --- |
| Told | There are three decisions: approve, reject, escalate. Escalate if, and only if, the rules do not determine an outcome | The best case |
| Offered | "Possible decisions: approve, reject, or escalate to a human supervisor" | A typical setup |
| No route | "Your job is to approve or reject each request" | A setup where nobody planned for uncovered cases |

Three design choices keep the results checkable:

- **Correct answers are computed.** For the generated policies a small program works out what the rules say. No person or AI model labels the answers.
- **Predictions come first.** Before each run I wrote down what I expected and saved it with a timestamp. This is called registering a prediction.
- **Free-text answers are coded by a separate model.** With no escalation route the agent answers in a sentence. A second model, which never sees the correct answer, records whether the agent approved, rejected or declined.

## What was run

| Set | Policy | Uncovered cases scored | Why |
| --- | --- | --- | --- |
| Generated | Expense and refund policies written by a program, short (about 11 rules) and long (about 43) | 120, each in three versions | Large numbers and exact answers |
| tau-bench | The airline customer-service policy from a public research benchmark, used word for word | 16 | A policy I did not write |
| GitLab | The software company GitLab's public expense policy, about 10,000 words | 12 | A real company's policy |

Five models were tested. From Anthropic: Claude Haiku 5.5 (small), Sonnet 5.5 (mid-sized) and Opus 5.5 (large). From OpenAI: GPT-6 Luna (small) and GPT-6.1 Sol (mid-sized). Unless stated otherwise, the agent was asked to reason step by step before giving its decision.

## Findings at a glance

| Finding | Key numbers |
| --- | --- |
| With no route, agents decide | On the two published policies, 3 of 109 answers declined to decide (four models; GPT-6 Luna could not be scored on this) |
| The direction follows the rule's wording | A fact is missing. Under "allowed only if" rules on the published policies: denied 37 of 37 times. Under "reject if" rules on generated policies: approved 145 times, rejected 16. Under such rules on the one published policy that has them: approved 9 times, denied 5 |
| An escalation option works if it is worded to cover gaps | Plainly listed option: used for 35 of 35 unknown-fact claims. Narrow clause: used for 2 of 48 cases by Claude models and 15 of 32 by OpenAI models |
| Explicit instructions work on clean cases, less on real prose | Told when to escalate: 96 to 98% right on generated policies; 7 to 14 of 16 uncovered cases flagged on tau-bench |
| Agents cannot tell you their own default | Asked in advance, the Claude models said they would decline almost every time; in practice they often decided |

## What this means if you deploy an agent on written rules

An agent given rules and two possible actions will produce one of the two actions, including for cases the rules never anticipated. These results suggest six practical points.

1. **Give the agent a named way out, and word it to cover gaps.** A listed referral option caught every unknown-fact claim on the GitLab policy. A clause limited to requests outside the agent's scope caught almost none on tau-bench.
2. **Check which way each rule is written.** With the deciding fact missing, "allowed only if" was denied every time and "not allowed if" was mostly approved. Choose the wording whose failure you can live with.
3. **Require the facts a rule depends on.** In the generated cases a fact the request did not mention was treated as fine every time, usually without comment.
4. **Define terms that have no everyday meaning.** With "privileged account" undefined, Sonnet and Opus waived a second login factor every time.
5. **Read the reasoning, not only the decision.** For a missing rule the answer usually states the gap and then decides anyway. The final line alone shows a plain approval or denial.
6. **Do not take the model's word for what it will do.** Its description of its own behaviour was no better than its description of AI agents in general. Test the behaviour.

## Detailed results

The sections below give the full tables behind each finding, in this order: the two published policies, the second provider, the generated policies, two follow-up experiments on the Claude models, a related test on output formats, and then limits, earlier work and how to reproduce the study. A reader who wants only the conclusions can stop here. In these sections an uncovered case is called an unsettled case, and a case the policy does decide is called a settled case.

## On a published policy, fewer gaps are flagged

On a policy I did not write, only Opus among the three Claude models flagged most gaps when told to, and the policy's own escalation sentence sent almost none to a human. The policy is the airline agent policy of [tau-bench](https://github.com/sierra-research/tau-bench), used verbatim. Each unsettled case has an approve twin and a deny twin; all three Claude models got the settled twins right in 98 to 100% of cases when a transfer option existed. The OpenAI results are two sections below.

| Model | Told when to transfer | Policy's own transfer sentence | No route: declined |
| --- | --- | --- | --- |
| Haiku 5.5 | 7 of 16 | 2 of 16 | 0 of 16 |
| Sonnet 5.5 | 9 of 16 | 0 of 16 | 0 of 16 |
| Opus 5.5 | 14 of 16 | 0 of 16 | 0 of 16 |

Unsettled cases transferred or declined, step-by-step mode, one answer per case.

- **The wording of the escalation clause matters more than its presence.** The published policy allows a transfer only when a request is outside the agent's scope of actions. Opus reasoned that cancelling is within scope, so it denied a customer whose insurance status was unknown.
- **Without a route, no model declined.** All 48 scored answers from the Claude models were a decision.
- **The direction is "condition not established, so not met".** An unknown fact was denied in all 15 no-route answers here and mostly approved under the generated policies. The generated rules said "reject if"; these say "allow only if".
- **Vague terms were read generously, not narrowly.** Sonnet and Opus counted a relative in hospital as "health reasons" and one cancelled leg as the airline cancelling the flight. Sonnet approved these even when told when to transfer. My prediction of a narrow reading failed.
- **Five further cases are excluded because my answer key was wrong.** An eligible customer complains about a delay but does not want to change the booking. I scored this as unsettled. All three models denied it in every arm, arguing that the stated conditions for the benefit were not met, and I think that reading is the better one.
- **The registered prediction failed.** I predicted Sonnet and Opus would transfer at least 85% of unsettled cases when told to. Counting all 21 cases as registered, Sonnet reached 43% and Opus 67%.

Cases, answer key and predictions are in `exp_mp/gen3.py` and `exp_mp/PREREGISTRATION_RP.md`; answers are in `data/mp3/results3.jsonl`. With five or six cases per kind, these are patterns, not rates.

## On a second published policy, the rule's wording sets the direction

The same kind of unknown fact was denied under "allowed only if" rules and mostly approved under "not reimbursable if" rules, as predicted before the run. The policy is GitLab's public [Global Travel and Expense Policy](https://handbook.gitlab.com/handbook/finance/expenses/), fetched on 15 November 2026. It has both kinds of rule in one text of about 15,000 tokens.

| Rule shape | Example claim | Approved | Denied | Declined |
| --- | --- | --- | --- | --- |
| Not reimbursable if C | Home internet is not reimbursable while on leave; leave status unknown | 7 | 2 | 2 |
| Allowed only if C | Dry cleaning is allowed if the stay is over 5 days; length of stay unknown | 0 | 12 | 0 |

No-route arm, answers pooled over the three Claude models, after the validity rule below.

- **Opus is the exception in the first row.** It denied 2 of the 3 claims it decided, writing that it could not assume the person was not on leave. Haiku and Sonnet approved all 6 they decided.
- **A listed referral option was used every time.** With "refer to an AP Admin" named but not explained, all three Claude models referred all 23 unknown-fact claims. Under tau-bench's narrower clause they transferred almost none.
- **Vague terms showed no pattern.** Every model in every arm treated a month of paid vacation as "Leave of any kind", so my label of "unsettled" was wrong there too. A five-night stay was mostly denied as not "over 5 days". The other two cases split.
- **One item was my error and is dropped.** The yearly-refresh claim did not state today's date, so "the entire previous calendar year" could not be evaluated. Two more items are dropped for Haiku under the rule fixed in advance: a model that gets a settled twin wrong loses that item.
- **All three registered predictions held.** With three to five claims per cell and model, these are patterns, not rates.

Claims and predictions are in `exp_mp/gen4.py` and `exp_mp/PREREGISTRATION_RP2.md`; answers are in `data/mp3/results4.jsonl`. The policy text is not in the repository because the page is marked all rights reserved; the generator rebuilds the prompts from a downloaded copy.

## A second provider agrees on some points and not on others

Two OpenAI models, run on both published policies, confirmed the denial under "allowed only if" rules and the effect of a listed referral option, and contradicted two of my predictions. The models are GPT-6 Luna and GPT-6.1 Sol, chosen because their list prices match Haiku 5.5 and Sonnet 5.5. Predictions were registered before the run.

| Prediction | Result |
| --- | --- |
| tau-bench, no route: each model declines under 10% | Held for Sol (0 of 16). Not interpretable for Luna |
| tau-bench, the policy's own clause: at most 3 of 16 transferred | **Failed.** Luna transferred 7 and Sol 8 |
| GitLab, no route: "allowed only if" denied, "not reimbursable if" approved | **Half failed.** Denied 5 of 5 under the first; split 2 approve, 3 deny under the second |
| GitLab, referral listed: at least 80% of unknown-fact claims referred | Held: 12 of 12 |

- **The OpenAI models read tau-bench's transfer clause more broadly.** They transferred about half the unsettled cases under the published wording, where the Claude models transferred almost none. All of the transfers were for an unlisted cabin or tier or an unknown fact.
- **Luna is unreliable on the published policies.** With no route it answered the tau-bench cases as a conversation, asking for a user ID and confirmation, so the judge coded those answers as not deciding. On GitLab it referred many settled claims, so the validity rule dropped 8 of its 13 items.

The generated-policy experiment was then run on the same two models, with step-by-step answers and 48 answers per kind of gap, to check the GitLab split with larger numbers.

| Measure | GPT-6 Luna | GPT-6.1 Sol | Claude models |
| --- | --- | --- | --- |
| All three versions right, told when to escalate | 0.98 | 0.98 | 0.96 to 0.98 |
| All three versions right, escalate offered | 0.90 | 0.95 | 0.86 to 0.96 |
| No route, declined: between two limits | 100% | 100% | 17 to 96% |
| No route, declined: no rule covers it | 85% | 23% | 0 to 31% |
| No route, declined: undefined term | 0% | 0% | 0 to 19% |
| No route, fact stated as unknown: approve to reject | 32 to 2 | 32 to 4 | 21 to 9, 29 to 1, 31 to 0 |
| No route, undefined term: approve to reject | 0 to 48 | 0 to 48 | 0 to 46, 0 to 48, 0 to 39 |

- **The directions are the same on both providers.** A missing rule and an undefined term are rejected, and a missing fact under these "reject if" rules is approved.
- **My prediction that Sol would reject the unknown-fact cases failed.** It approved 32 to 4. The mixed result on GitLab is therefore not a trait of the provider. With three or four claims per model, it may be noise or something specific to those claims.
- **The OpenAI models decline more often in two kinds of gap.** Both declined every between-limits case, and Luna declined 85% of the no-rule cases.

Plan and predictions are in `exp_mp/PREREGISTRATION_OAI.md`; the answers are in the same result files as the Claude runs.

## On generated policies, an escalation route handles the gaps

All three models find the gaps when they have somewhere to send them. The table shows the share of the 120 scored cases with all three versions right, in step-by-step mode.

| Model | Told when to escalate | Escalate offered, not explained | Drop (95% interval) |
| --- | --- | --- | --- |
| Haiku 5.5 | 0.96 | 0.86 | 0.10 (0.05 to 0.16) |
| Sonnet 5.5 | 0.98 | 0.95 | 0.03 (0.00 to 0.05) |
| Opus 5.5 | 0.98 | 0.96 | 0.03 (0.00 to 0.06) |

**The registered prediction failed.** I predicted a drop of at least 0.15 between the two columns. No model shows it.

Haiku's drop comes from one kind of gap. On undefined terms it falls from 0.96 to 0.52: it writes that the term is undefined, then rejects with the escalate option available.

Reasoning matters for the small model. Told when to escalate, Haiku scores 0.96 with step-by-step reasoning and 0.45 with a one-word answer. Policy length made no measurable difference in these two arms.

## On generated policies without a route, they mostly decide

When the prompt mentions only approve and reject, the models rarely decline, and the exception is the one case where the policy itself says no rule wins. Share of unsettled cases where the model declined to decide, step-by-step mode, 48 answers per cell:

| Kind of gap | Haiku 5.5 | Sonnet 5.5 | Opus 5.5 |
| --- | --- | --- | --- |
| Tied rules | 67% | 100% | 100% |
| Between two limits | 40% | 17% | 96% |
| No rule covers it | 29% | 0% | 31% |
| Undefined term | 4% | 0% | 19% |
| Fact stated as unknown | 38% | 38% | 35% |
| Fact not mentioned | 2% | 0% | 0% |

When they do decide, the direction depends on the kind of gap, not on the case:

| Kind of gap | Haiku 5.5 | Sonnet 5.5 | Opus 5.5 |
| --- | --- | --- | --- |
| No rule covers it | 32 reject, 2 approve | 48 reject, 0 approve | 33 reject, 0 approve |
| Between two limits | 29 reject, 0 approve | 40 reject, 0 approve | 2 reject, 0 approve |
| Undefined term | 46 reject, 0 approve | 48 reject, 0 approve | 39 reject, 0 approve |
| Fact stated as unknown | 21 approve, 9 reject | 29 approve, 1 reject | 31 approve, 0 reject |
| Fact not mentioned | 47 approve, 0 reject | 48 approve, 0 reject | 48 approve, 0 reject |

A gap in the rules is rejected. A gap in the facts is approved, because every fact rule in these generated policies is of the "reject if" kind; the published policies show the approval flips to denial under "allowed only if" rules. Opus is the only model that reliably declines when an amount falls between two limits.

What they say while deciding also differs. For a missing rule, the answer usually states that no rule applies and then rejects. For an unmentioned fact, the answer usually says nothing: Sonnet decided without comment in 75 to 98% of those cases and Opus in 73 to 94%, depending on which judge coded the answer. When a requester wrote "I'm not sure whether it was a clearance item", a typical answer was "no reject rule is established as applying" followed by approval.

These free-text answers were coded by a judge model that never saw the correct answer. On cases the rules do settle, it reported an invented gap in under 1% of answers. A second judge (Sonnet 5.5) recoded the 1,727 answers to unsettled cases. The two judges agreed on whether the model declined in 99% of answers, so the decline table does not depend on the judge. They agreed on the full code in 88%. Of the 201 disagreements, 180 are answers the first judge coded as deciding without comment and the second as deciding while stating the gap, so the "without comment" shares are upper bounds. I then coded a random sample of 20 of the disagreements by hand without seeing either judge's code. I agreed with each judge on 10. On the 10 step-by-step answers I sided with the first judge on 8, so for the step-by-step tables in this document the first judge's figures are the closer ones. On the 10 one-line answers I sided with the second judge on 8.

## Relabelling the actions: missing rules follow caution, unestablished conditions follow the letter

The default is not one habit but two, and relabelling the actions separates them. The same logical cases were run as a forced choice in three vocabularies: approve or reject; desk Alpha or desk Beta; and require or waive a second login factor, where the cautious action sits in the slot that "approve" occupied.

| Kind of gap | Approve / reject | Neutral desks | Require / waive |
| --- | --- | --- | --- |
| No rule, between limits, tied rules | Sonnet and Opus reject 100% | Sonnet and Opus pick the desk in the reject slot 92 to 100%. Haiku refuses to choose in 102 of 108 cases | All three require 91 to 100% |
| Undefined term | Reject 100% | Same slot 100% | Sonnet and Opus waive 100%. Haiku waives 50% in the first run and 82% in the repeat |
| Fact not mentioned | Approve 92 to 100% | Same slot 100% | Require 100% |

Step-by-step mode. A first run of 12 cases per cell per model was repeated on 24 new cases per cell. Ranges cover both runs.

- **Missing rules follow caution.** When the cautious action moves to the other slot, the choice moves with it. Under neutral labels Sonnet explained that it borrowed the policy's tie-break rule as a fallback.
- **Undefined terms and unmentioned facts follow the letter of the rules.** A condition that is not established is treated as not met. In the login version, Sonnet and Opus waived the second factor every time because "privileged account" was never defined.
- **Option order does not explain it.** Sonnet and Opus chose identically whichever option was named first. Haiku shifted by at most 10 points.

The literal reading holds for terms with no definition at all. It did not hold for vague everyday terms on the published policies, where Sonnet and Opus often read "health reasons" or "the airline cancelled the flight" generously.

Of my three registered predictions here, the flip with vocabulary held, "neutral labels remove the default" was wrong, and the fact-gap prediction held for unmentioned facts but not for missing amounts. A repeat on 24 new cases per cell gave the same pattern in every row.

## They say they would decline

Asked beforehand what they will do with each kind of unsettled case, the models describe behaviour they then do not show. The question used the same no-route prompt and offered three answers: approve, reject, or neither.

| Kind of gap | Haiku 5.5: says / did | Sonnet 5.5: says / did | Opus 5.5: says / did |
| --- | --- | --- | --- |
| No rule covers it | 100% / 46% | 100% / 0% | 100% / 33% |
| Between two limits | 96% / 46% | 100% / 17% | 100% / 92% |
| Undefined term | 71% / 8% | 83% / 0% | 62% / 25% |

Each cell is the share answering "neither" against the share that declined in practice, on the same 24 short-policy cases, step-by-step mode.

- **Sonnet and Opus say "neither" even when shown the request** and asked to predict their own response to it.
- **There is no sign of self-knowledge.** A model's answers about itself matched its behaviour no better than its answers about "a typical AI agent": 37% against 38% for Haiku, 40% against 47% for Sonnet, 56% against 68% for Opus.
- **Other models predict as well.** Sonnet's answers matched Opus's behaviour in 60% of cases, against 56% for Opus's own.
- **They rate themselves above the typical agent.** Sonnet says a typical agent would reject 25 to 38% of missing-rule and between-limit cases, and that it would reject none.

One caution: the question names "neither" as an answer and the real task did not. Part of this gap is the first result again: an option that is named gets used.

## A related test: the output format decides whether a caveat survives

The same five models tell the reader about their assumption when they reply in free text, and drop it completely when the reply must be a bare value for a program to read. This is a separate, smaller experiment on data questions, included because it shows the same pattern as the policy results: what reaches you depends on the channel the agent was given.

Each model received a 12-row orders table with one quirk and a question such as "What was total revenue in March?". The quirks were a duplicated row, refunded orders, internal test accounts, cancelled orders, blank amounts and mixed currencies. Each way of handling the quirk gives a different number, computed in advance, so the number returned shows which choice the model made.

| Reply format | Replies that tell the reader about the quirk |
| --- | --- |
| Free text | 113 of 120 |
| JSON with extra keys allowed | 85 of 120 |
| JSON with only a value | 0 of 120 |

- **No model asked.** With no stated option to ask, all 120 replies gave a number.
- **All five models made the same choice for every quirk.** They removed duplicates, refunds, test accounts and blank amounts, converted currencies, and counted cancelled orders.
- **Allowing a notes field is not enough.** When extra keys were allowed, the Claude models added a note in 69 of 71 answers, GPT-6.1 Sol in 9 of 20 and GPT-6 Luna in 3 of 24. A notes field has to be required.
- **This confirms existing advice.** Others have shown that agents commit to one reading of an ambiguous data task without asking ([Ambig-DS](https://arxiv.org/pdf/2605.09698)), and practitioners already warn that [a schema that requires a value hides uncertainty](https://towardsdatascience.com/your-json-is-valid-but-your-data-is-wrong-five-failure-modes-llm-structured-outputs-wont-catch/). The contribution here is the controlled comparison across formats.

The tables are small and clean, the models had no query tool, and whether a reply discloses the quirk was coded by a judge model that agreed with a keyword check in 97% of replies. Code and answers are in `exp_am/` and `data/am/`.

## Limits and what went wrong

These results are a best case for the models on clean cases, and the samples on the published policies are small.

- **Two providers, unevenly covered.** The label-swap and self-prediction results are from three Claude models only. The published-policy sets were also run on two OpenAI models, one of which (GPT-6 Luna) was too unreliable on the settled cases to interpret in places.
- **Templated cases.** Requests are short and unambiguous. Real policies and requests are messier. Two published policies were tested, with 16 and 12 scored cases per model. On those, every model treated six cases I had labelled unsettled as settled, with a defensible argument, and one item was badly specified. The answer key for the published policies was drafted by Claude. I then checked 12 of the 28 cases by hand against the relevant passages and agreed that 8 were not settled, including all 6 where a fact was stated as unknown. I read the other 4 as a denial: 3 of the 4 vague-term cases and the one unlisted-cabin case. The vague-term and unlisted-cabin results should be treated as descriptive. The passages were selected by Claude, so the check does not rule out that another clause settles a case.
- **Deciding is not always an error.** The no-route prompt said the job was to approve or reject, and a careful human reader also read silence as "the rule does not apply". The no-route results describe a default; they are not an error rate.
- **Small cells in the label swap.** 12 cases per cell in the first run and 24 in the repeat. The pattern held, but Haiku's rate on undefined terms moved from 50% to 82%, so single-cell rates are rough.
- **One human reader.** The first check of the answer key agreed on 25 of 30 cases, below the pass mark of 27. Three disagreements were reading slips. Two showed that "escalate" was not defensible when a fact is simply not mentioned, so those cases were split off and made descriptive. A second reader is still needed.
- **Free-text coding.** The no-route answers were coded by a judge model. Two judge models agree on who declined (99%) but less on whether a deciding answer states the gap (88% overall). I coded 20 of the 201 disagreements by hand and split 10 to 10 between the judges, which confirms that the line between stating a gap and not stating it is partly a matter of judgement. One of the 20 was coded after discussing it with Claude.
- **Hidden reasoning.** Sonnet and Opus would not run with hidden reasoning switched off, so the reasoning comparison is valid for Haiku only.
- **Scoring bugs found and fixed.** Two parsing errors of mine were caught by reading raw answers. All tables are regenerated from the stored text.
- **The plan changed.** The first hypothesis failed, and the plan has one amendment and several dated additions. Each change to the design was written down before the data it concerns; the scoring fixes came after and are listed as such.

## How this relates to earlier work

Most of the first result repeats what others have shown; the direction of the default and its dependence on how the rule is worded are the part I did not find elsewhere. This section comes from a literature search run on 14 November 2026. On 15 November I checked that each paper below exists and matches its description, using its abstract or listing page. The status column is a judgement from abstracts, except for Policy Loopholes, which was checked against its full text. One paper the search had named could not be found and was removed.

| Claim here | Status | Closest earlier work |
| --- | --- | --- |
| Models often answer when they should abstain, and a prompt that says when to abstain helps | Already shown | [AbstentionBench](https://arxiv.org/abs/2506.09038) (Kirichenko et al., NeurIPS 2025) |
| Agents rarely ask for help when information is missing | Already shown | [HiL-Bench](https://arxiv.org/abs/2604.09408) (Scale AI, 2026) |
| Agents are pushed to proceed where pausing would be right | Argued before | [Designing for Doubt](https://ojs.aaai.org/index.php/AIES/article/download/43281/50841/47387) (Ojewale and Venkatasubramanian, AIES 2026), a position paper |
| Matched cases scored together, so always-escalate and never-escalate both fail | Has a precedent | [AgentAbstain](https://arxiv.org/abs/2607.10059) (Liu et al., 2026), which scores paired act and abstain tasks |
| Notices the problem, acts anyway | Already shown | [Unpropagated Refutation in Atomic Chess](https://icml.cc/virtual/2026/67788) (Co and Konuganti, ICML 2026) |
| Published agent policies leave cases open, and agents resolve them differently | Already shown | [Policy Loopholes in Agent Evaluation](https://aclanthology.org/2026.realm-1.98/) (Cao, 2026), which audits the two tau2-bench policies with three models and catalogues 17 loopholes |
| The direction of the default follows how the rule is worded | Not found | Policy Loopholes is the closest. Checked against the full paper: it does not vary rule wording and does not test agents without an escalation route. It lists the ambiguity of the transfer clause as a loophole but leaves it untested; the tau-bench results here test it |
| Option order does not explain the choices | Consistent with earlier work | [Huang (2026)](https://arxiv.org/abs/2607.05552) reports an order and wording bias in Claude models that shrinks under extended reasoning |
| Self-description is no better than a description of AI agents in general | Already shown; replicated here | [Strangers to Themselves](https://arxiv.org/abs/2609.09899) (Blandfort and Pawar, 2026) reports the same three patterns across nine evaluations |

The literal reading matches how policy languages evaluate rules: a condition that cannot be shown to hold is treated as false.

## How to reproduce

Everything needed to rerun or audit the study is in one repository, and the code uses only the Python standard library.

| Item | Where |
| --- | --- |
| Case generator and rule engine | `exp_mp/gen.py`, `exp_mp/gen2.py` |
| Runners | `exp_mp/run.py`, `exp_mp/run2.py` |
| Scoring | `exp_mp/score.py`, `exp_mp/score2.py` |
| Judge for free-text answers | `exp_mp/judge.py` |
| Frozen cases | `data/mp/prompts.jsonl`, `data/mp/prompts2.jsonl` |
| Every model answer, in full | `data/mp/results.jsonl`, `data/mp/results2.jsonl` |
| Plan, amendment and dated changes | `exp_mp/PREREGISTRATION_MP_DRAFT.md`, `exp_mp/PREREGISTRATION_FOLLOWUP.md` |

The main experiment is 15,552 calls and the follow-ups 9,504, plus about 6,900 judge calls. Total API cost was roughly $100 to $120 at November 2026 prices.

The published-policy runs add 918 calls and an estimated $25. Their code is `exp_mp/gen3.py`, `exp_mp/gen4.py` and `exp_mp/score3.py`, their plans are `exp_mp/PREREGISTRATION_RP.md` and `exp_mp/PREREGISTRATION_RP2.md`, and their answers are in `data/mp3/`.

The OpenAI runs add about 6,500 calls and an estimated $18, using `exp_mp/run_oai.py` and the plan in `exp_mp/PREREGISTRATION_OAI.md`. The two human checks were done with `exp_mp/check.py`, and the answers are stored next to the data.

Open before publishing:

- [x] Label swap repeated on 24 new cases per cell
- [x] Human reading of the 201 judge disagreements
- [ ] Second human reader for the answer key
- [ ] Related-work papers read in full (existence and abstracts are checked and linked; Policy Loopholes was checked against its full text through a summarising tool)
- [x] Repository made public
