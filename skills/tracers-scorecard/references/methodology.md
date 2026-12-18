# Engineering scorecard methodology v1.4.0

## Frame the comparison before collecting

Write a short hypothesis in the existing team record. For example, “Can we reduce review time without increasing missed risks?” Define scope, data owners, retention, eligibility, observation dates, the evidence for validation, independent sampling and relevant quality limits up front. Apply the same rules to both cohorts. Preserve the original comparison design when results disappoint.

- **Unit** — One independently useful outcome, such as correct invoice totals across the API and screen. Three commits, two reviewers and an agent restart still count as one outcome. Use separate work IDs only for independently validated outcomes. Allocate shared charges once. A defect fixed in follow-up can link to a separate task, but exclude duplicate cost and effort from any combined analysis.
- **Cohorts** — Assign `baseline` or `current` at acceptance. Compare before and after, or parallel teams using different workflows. Record process, version, AI usage, harness, model, autonomy and review policy at that point. Use `unknown` for absent context and `none` for confirmed absence where allowed. Keep mixed or changed workflows separately identifiable. A tool update, staffing change, incident or shifted workload can explain a difference.
- **Match** — Compare similar project, team, task type, complexity and initial risk. Size by scope before results are known. Small has one local behaviour, medium spans coordinated components, large crosses boundaries or needs a rollout. Use the team's agreed rubric consistently. Complexity and risk are separate. T0 is mechanical, T1 bounded, T2 material and T3 critical. With no comparable scheme use `unclassified` and omit routing assessments. Never reconstruct a historical tier from the eventual outcome.
- **Sampling** — Count all eligible starts, including unfinished work. If known, set `expected` to the full eligible counts by cohort from an independent inventory. Coverage = recorded starts / eligible starts. Unavailable populations preclude a coverage claim. Update those totals when extending a study. For audits, use a fixed random or systematic sample across risk tiers, including T0/T1. Keep targeted incident reviews separate from unbiased samples. Apply the same follow-up window to both cohorts. Follow recent items until mature before comparing rates.
- **Interpretation** — Compare medians for elapsed times, arithmetic means for per-item effort, cost and counts, and percentages for binary observations. Show measured / validated for each metric, recorded starts, open items and sample gaps. A rate uses only known observations. The sample floor (default example 10 per cohort per metric) is a caution threshold, never a significance test. Check coverage, selection bias, changes in mix, outliers, missing failures and unfinished work. Sparse or unmatched comparisons are exploratory. No weighted overall score, personal rankings or automatic policy changes.

## Evidence and measurement

Use UTC seconds (`YYYY-MM-DDTHH:MM:SSZ`) and opaque slugs. `at` is the event time. `ref` maps to an approved evidence source. `observed` means direct evidence, `calculated` means reproducibly derived from evidence, `estimated` means an explicit model or approximation, `self-reported` means declared by a participant and `unavailable` reserves a contribution with actor and slot only. Omit unknown fields. A zero, `false` or empty interval list asserts verified absence. Use the least certain source label for a mixed event or separate independent observations. Keep estimation assumptions and alias mappings private. Every displayed aggregate is calculated. The strict view excludes estimated and self-reported inputs. A blinded historical sample may be less complete than live collection. Report that difference.

### Delivery and attention

- Start at acceptance for implementation. End at first verified success in the agreed environment, applying the same definition across teams. Elapsed delivery hours include queues and unattended execution. Weekly trend buckets use Monday UTC of acceptance. Each line starts at its cohort's first selected week. Missing weeks stay empty. Open outcomes are excluded from completed metrics. Disclose abandoned work and its costs separately before drawing conclusions about portfolio efficiency.
- Capture human active intervals only, split into planning, implementation, review and pre-validation correction. Sum distinct people's time. Within one person's timeline split each concurrent second equally between active outcomes, then active stages of each. Duplicate overlapping intervals in the same stage count once. Allocate across the whole store before filtering. Two items sharing one hour of one person's attention receive 30 minutes each. Separate stores cannot detect shared time. Do not invent intervals from elapsed times.
- Review waiting is wall time spent awaiting review, excluding active review. Union concurrent queues per outcome. Record minutes once at validation. Effort is summed stage minutes / 60. Only use contribution-based metrics when the owner confirms all contributions are present and the field exists on every contribution. Unknown effort does not discard known intervention counts.

### Independent verification

Use one optional `evaluation` per outcome. Measure first candidate elapsed minutes from acceptance to first readiness for review. Sum the measured seconds of independent agent review across rounds, excluding queues and implementation. Count confirmed distinct actionable review findings once. Neither faster review nor more findings alone establishes review quality. Apply the same independent acceptance checks to both versions of a task. Record the first valid run's total and passing counts before fixes. Retain any invalid harness runs separately and explain exclusions. First-pass acceptance is the percentage of outcomes passing every check. First-pass checks is the arithmetic mean of each outcome's percentage passed. Both measures use validated outcomes with recorded checks. Report initial failures even after repair. These measures cannot substitute for field defects or human sign-off.

### Intervention and autonomy

Count one human decision or redirect per distinct need, even across multiple messages. Exclude routine updates, initial task briefing, automated tool calls and passive notifications. Assign exactly one category in the following order.

1. **Corrective** — The human had to redirect an incorrect interpretation or approach.
2. **Avoidable** — The answer was already accessible under the agent's authority.
3. **Productive** — The human supplied missing business judgement or made a consequential choice.
4. **Oversight** — Required review or approval without a substantive redirect.

All interventions = sum of the four counts. Report each per measured outcome and the share with zero avoidable interruptions. A required review remains valuable. Examine skipped reviews independently. Fewer interactions alone cannot establish autonomy or safety.

### Contribution of human review

Use existing evidence after a decision. One checkpoint means one person’s decision about one candidate or design. Capture it once across messages and branches with a stable opaque `slot`. Distinct required reviewers have distinct slots. A revised candidate with a fresh decision gets a new slot. A clarification and the resulting approval on the same revision share one slot. Preserve the authoritative approval record separately.

The outcome owner reconciles all slots into `evaluation.human_decisions`. Use a complete list only. An empty list asserts that there were no human decisions to make. Omit the field for incomplete records, unresolved holds, pending sign-offs or simulated operators. Never infer an outcome from silence, timing or an agent’s own verdict. Update a partial evaluation by superseding the complete event with the combined data.

Choose the primary documented effect in the following order if more than one applies.

| Outcome | Evidence |
|---|---|
| `defect` | The human identified an actual implementation defect. |
| `product` | The human corrected a requirement or mistaken business assumption. |
| `technical` | The human redirected the technical approach. |
| `clarified` | The human approved the unchanged proposal after clarification. |
| `approved` | The human accepted the proposal as presented. |

Record whether the referral was `unnecessary` as a separate boolean only where an independent assessment supports it. Judge against the policy and evidence available at the time. Required oversight is appropriate even if the operator suggested no edits. A referral can be unnecessary and still produce useful information. The escalation measure counts only items with at least one decision and a known assessment for every slot. The separate routing measure concerns the initial tier choice. Keep the two distinct.

For example, `"human_decisions": [{"slot":"r1","outcome":"clarified","unnecessary":false},{"slot":"r2","outcome":"technical"}]` counts two decisions, one in each category. Its escalation assessment is incomplete. The table and CSV show mean counts per measured work item. The expanded HTML comparison shows totals and item coverage. Do not add these decisions to intervention counts or treat unchanged approvals as waste. Never use these results to rank reviewers.

### Time to a stable outcome

Start all three clocks at acceptance. Calculate each duration per outcome in UTC, then take the median for each cohort. Time to first candidate ends at first review readiness (minutes). Time to verified delivery ends at first target validation (hours). Time to stability ends when the validated outcome last became correct and remained so through the agreed follow-up window (hours). Record stability only after the full window, measured from validation. The end of the window is the observation cutoff, not an automatic addition to elapsed time.

- `clear` — The outcome held without an attributable defect, failure or corrective work. Use the initial validation time. Confirm this from evidence, even when no issue was reported.
- `restored` — An attributable issue was corrected and the outcome was verified again. Supply the UTC `last_verified` timestamp of the last successful repair after validation and at or before cutoff. If an issue recurred, use the final successful revalidation. Do not substitute a ticket closure or patch creation date.
- `open` — An issue remained unresolved at cutoff. Count it in the unresolved share and exclude it from the median time to stability. A repair later than cutoff does not alter this historical assessment.
- Omit `stability` for immature, unavailable or unconfirmed observations. Missing evidence stays out of both stability measures. Never infer stability from passing tests or the absence of an incident record.

Example with a 14-day window and acceptance at 08:00 UTC. Ready at 09:00, verified at 10:00 and repaired at 12:00 the next day gives 60 minutes, 2 hours and 28 hours if the repair held. Waiting and investigation are already included. Do not add rework minutes to elapsed time. Effort including rework = measured pre-validation person-hours + attributable active follow-up correction minutes / 60, once per item with both inputs, even if unresolved. Keep total cost attribution unchanged. Compare the measured denominators and unresolved share alongside speed. Different samples can distort the comparison, so avoid subtracting medians or treating an unresolved case as fast delivery.

### Quality, maintenance and economics

- Use a fixed `window_days` after validation (example 14). Observe only that interval even when entering data later. Count confirmed attributable defects, and mark a change failure for an urgent corrective release, rollback or recovery. Rates count affected outcomes once. Missing or immature follow-up never counts as success. This outcome-based rate differs from a per-deployment rate.
- Rework minutes cover active post-validation corrections. Maintenance effort is attributable time spent navigating existing coupling, duplication or other architectural constraints during follow-up. These views can overlap. Do not sum them. Record an architectural exception only for a documented policy deviation. Keep this distinct from measured effort.
- Use one agreed currency with two decimal places. Enter integer hundredths. Record inference, agent tooling and incremental infrastructure once across contributors. Allocate shared spend by observed usage or a documented estimate. No conversion or personal rates. Blended labour = pre-validation active hours × agreed blended hourly rate. Total per measured outcome = labour + AI/tooling + infrastructure + incremental remediation + incremental incident cost. Include post-validation labour once in remediation or incident cost. Keep overlapping charges out. The rate makes total cost estimated. Missing components suppress that total. Report AI spend independently. Do not infer ROI from a lower unit cost alone.

### Understanding and risk

- Sample existing evidence of the responsible human's ability to explain the decision and consequences, maintain or safely change it, and recover from failure. Record all three booleans only if actually assessed. A pass needs all three. Approval alone supplies no evidence. A gap warrants better handoff or support. No extra sign-off or quiz is required.
- Have an independent reviewer reconstruct what was knowable at routing. Classify the initial decision as correct, under, over, changed because of genuinely new evidence, or unassessed. Under and over together form misclassification. New evidence counts separately in the assessed denominator. Exclude unassessed and unclassified routing. Measure escaped material risk independently from defects, including missed risks discovered before harm. Investigate low-tier misses alongside excessive escalation and time saved.
- Revisit the hypothesis with the team. Identify one evidence-backed adjustment, an owner, a guardrail and a date or sample for reassessment. Repeat under a new process version. Track benefits alongside new failures and engineering debt. The scorecard observes enforcement by other systems and never grants an exception.

### Audit commits and review requests

Use an independent assessment of a fixed sample, including low tiers. Review the work item, policy, related changes, actual diff, tests and rollback boundary before looking at the author's label. Compare the original decision with what was knowable then using `routing`. Separately assess the effective tier and grouping on the candidate actually presented. A justified change in tier need not imply an initial error. State whether the audit covers first requests, accepted patches or commits. Use the same point in both cohorts. Keep repeated revisions together and document corrections.

Include the complete candidate inventory in `audit.candidates` for a sampled outcome. One stable `slot` represents one intended commit or equivalent patch, including any rechecks. Compare the request and commit in the same slot. For a shared summary inspect each constituent and its neighbours. Use the audit reference to link the source evidence and rationale. Omit the list if the inventory is incomplete. Omit unknown fields. If a whole candidate has no evidence, omit the inventory rather than dropping that candidate.

- **Tier recorded** — Set `declared` to the explicit effective tier T0–T3. Use `missing` only when the available record demonstrably omits a required label. Leave it out if the record is inaccessible or no tier scheme applies.
- **Effective tier correct** — Set `required` independently from the applicable rules and actual combined effect. Compare all declared and required values. A missing label lowers recording coverage and precludes an accuracy assessment. Always show the two measures together.
- **Correct grouping** — Set `grouping` to `coherent` for one independently verifiable purpose with its tests and necessary documentation. A shared T0 or T1 summary may combine related commits of the same tier with the same review requirements if identities remain clear. Keep inseparable work at its highest applicable tier. Mark `mixed` for unrelated or independently reversible scopes or mixed-tier summaries, `fragmented` for splitting that conceals cumulative risk, or `bundled` for a combined decision on multiple T2, T3 or mandatory-override candidates. Use the most consequential reason and link other findings. Apply the team's equivalent policy when available.
- **Review tied to revision** — Set `traceable` to true only when the review or summary identifies the actual commit or exact base and patch verified. Check for changed scope or stale review after edits. An immutable equivalent is sufficient. Use false for a confirmed mismatch or absent link in a complete record. A link establishes identity only. It cannot establish owner approval or comprehension.

### Review tier and critical scope

Judge each candidate on the policy and evidence available at the chosen review point. Identify the behaviour it introduces, changes or controls and any critical consequence of combining it with other work. For T3, check the stated failure, harm, responsible implementation and decisive evidence or binding policy floor. Using an existing service or processing already authorised data is insufficient on its own. Check whether actual access, disclosure, retention, integrity or protection changed. An independent assessment can find a lower tier while the live review remains mandatory. An audit never grants permission to downgrade work.

**Overclassified at review** is the percentage of fully assessed outcomes where at least one declared tier exceeds the required tier. **Underclassified at review** uses the same denominator and flags any lower declaration. Both flags can apply to one outcome. Neither cancels the other. Require a known T0–T3 declaration and independent tier for every candidate, just as for tier accuracy. Distinguish these measures from initial task routing. A justified change after discovery can coexist with a correct initial decision. Exclude unknowns and compare like samples, including lower tiers. Never optimise for a target tier mix.

**Unrelated work in T3 reviews.** For each candidate actually presented as T3, include an optional `critical_scope` object with two counts. Use the declared tier because it determined what the reviewer saw, even if the audit assigns a lower tier.

- `purposes` counts distinct change objectives in that candidate, including its primary objective. Count an objective once with all its necessary tests, documentation, safeguards and inseparable supporting edits. File count, lines changed, reviewers and repeated review rounds do not establish separate purposes.
- `unrelated` counts objectives a reviewer could independently decline, verify and reverse without affecting the intended change. Record zero only after checking. If uncertain, omit the object. The count must be smaller than `purposes`. A positive count precludes coherent grouping. A correctly classified T3 can carry unrelated work, and an overclassified T3 can have a single coherent purpose.

For example, an access rule, its denial tests and an independent colour preference yield `{"slot":"access","declared":"T3","required":"T3","grouping":"mixed","critical_scope":{"purposes":2,"unrelated":1}}`. If a second T3 review on that outcome contains one necessary purpose and no extras, the outcome scores one extra and 33.33% unrelated scope.

For each validated outcome, sum unrelated purposes across its T3 candidates and divide by total T3 purposes for the percentage. Report the mean count and mean percentage across eligible outcomes, with equal weight per outcome. Require all declared tiers, at least one T3 and complete counts for every declared T3. Omit incomplete outcomes from these two metrics only. Older audits can supply tier comparisons without supplying scope counts. This measures review scope. Use active review minutes to measure effort. Read trends alongside coverage, missed risk and defects before changing controls.

### Review practice

Choose a consistent sampling point before inspecting results. For first-request audits, preserve the original planned sequence, requests and diffs by reference. Assess work as first presented, including a bundled request subsequently split for recovery. Link the correction separately. Never combine the original bundle and replacement candidates as extra attempts in the same inventory. Compare like policies and checkpoints. A workflow need not use TRACERS terminology.

An independent assessor uses the following optional fields on each candidate. Use `pass` for demonstrated success, `fail` for an observed breach or a required step demonstrably absent from a complete record, and `na` for a genuinely inapplicable requirement. Omit inaccessible, pending or uncertain evidence. Record the reason in the authorised source linked by the audit reference. The script calculates rates from these judgements. It cannot infer them from line counts, file names, tier labels or approvals.

| Field | What establishes a pass | When inapplicable |
| --- | --- | --- |
| `planned` | The pre-implementation plan identifies independent decisions, tier rationale, prerequisites, checks and review for this change. Necessary coupling has a specific reason. Compare with actual responsibilities. | No decomposition required, such as a single local fix. |
| `sequenced` | Actual implementation and reviews follow dependencies and required pauses. A justified plan revision precedes the affected work. Starting a dependent slice while a required decision is pending fails. | No dependency, ordering or checkpoint requirement. |
| `scope_match` | Compare the intended scope with the whole staged diff, isolated patch or committed equivalent, including new files, tests and documentation. All intended changes are present and unrelated edits excluded. | No reviewable change. |
| `presentation` | The reviewer can inspect just this candidate in Staged Changes or an explained equivalent with location, base and stable revision. Accept an existing commit where the workflow requires it. An unexplained patch substitution under a staging policy fails. | No individual review surface required. |
| `decision_clear` | The request names the proposed behaviour, recommendation, consequence, evidence, remaining risk and specific choice for this revision. Check each required request. A generic approval prompt fails. | No human decision required. |
| `exercised` | A representative action and observed result demonstrate the changed interface, with material failure paths checked as appropriate. A running UI interaction, API response and state check, or observed job effect can qualify. A build or mock alone fails if it is the only check performed. A known blocked exercise is unperformed even when disclosed. | No behavioural change. |

Keep `grouping` distinct from `planned` and `scope_match`. A perfectly staged implementation of a poorly grouped plan can still fail grouping. `traceable` tests revision identity. `decision_clear` measures communication independently of comprehension and approval. A failed behavioural check can demonstrate that the path was exercised. Assess correctness separately.

Each rate counts validated outcomes passing every applicable candidate divided by validated outcomes with complete evidence and at least one applicable candidate for that measure. Exclude explicit `na` candidates first. One unknown removes the outcome from that measure only. For example, one pass plus one failure scores zero, one pass plus one `na` scores one, and one pass plus one unknown is unscored. One mixed patch fails grouping for its outcome. Splitting it into ten cannot add nine successes. Missing evidence excludes that outcome from the affected denominator. Report coverage alongside every rate. The scorecard calculates from audit evidence. It does not infer intent from filenames or commit subjects.

For example, a new summary API and an independently reversible save notification can carry a defensible overall T2 label yet fail grouping. One audit entry might be `{"slot":"patch1","declared":"T2","required":"T2","grouping":"mixed","traceable":true,"planned":"fail","sequenced":"fail","scope_match":"pass","presentation":"pass","decision_clear":"fail","exercised":"pass"}`.

## Storage and reconciliation

The v1.4.0 reader accepts v1.0.0, v1.1.0, v1.2.0 and v1.3.0 records and configurations. Older records leave new observations unknown. Upgrade readers before publishing v1.4.0 events in a shared store. Do not rewrite historical inputs.

Each event occupies `records/YYYY/MM/<uuid>.json`. A project and work pair has one start, validation, evaluation, follow-up and audit slot plus any number of unique contribution slots. Coordinate the outcome owner and stable slot names before branching. Use random IDs for new evidence. Keep the same UUID on replay. Commit only approved configuration and individual event files. Each branch can add records independently. Merge normally and regenerate locally from the union.

Exact repeats and identical observations in the same slot count once. A conflicting UUID is invalid. Recover the original immutable record and issue the correction with a new ID. For conflicting observations in one slot append a full replacement referencing every competing active ID in `supersedes`. Preserve the event's actual time. Dangling, cross-slot and cyclic corrections fail validation. Verify refs and counts manually if contributors may have used different slots for the same work. Missing starts remain pending. Reconfirm completeness after late arrivals. Each file is written atomically. A batch interrupted between files can be replayed with stable IDs. Keep configurations consistent across branches. Never change currency or observation rules underneath historical data. Begin a separate study for an incompatible change.

Personal data is local, without encryption supplied by this tool. Shared Git history can persist after deletion. Use approved storage, access and retention controls. A filtered report still embeds all included work IDs, metadata, evidence references and values. Exported CSV contains only aggregate results for the current selection. Check small groups before distribution. Never add personal records to team history by switching mode.
