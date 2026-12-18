# TRACERS · TrueHorizon’s Agentic SDLC Standard

TRACERS helps teams ship with AI coding agents while keeping human review focused on consequential decisions.

The [SDLC standard](./index.html) sets risk tiers and review requirements. The [coding skill](./skills/tracers-sdlc/SKILL.md) (v1.0.28) guides the agent to handle routine work independently and explain key trade-offs before committing.

## What changes when you add TRACERS

You should notice the difference in **when the agent asks for your attention and what it brings you when it does**. Routine work moves ahead in small batches. When a technical choice could change who sees customer data or how you recover from a failed release, the agent brings you a recommendation while the design is still easy to change.

Imagine replacing a search engine. An independent reviewer asks, *What happens if someone loses access to a document while the search is running?* The agent reproduces the failure, fixes it and exercises the same search a user would run. You review one focused change, with the exact lines that enforce access and the test that would catch a regression. You can challenge that implementation before the rest of the migration depends on it.

The benefit lasts beyond the review. A teammate picking up the work can see why the design changed, what passed, what still needs proving in production conditions and how to roll back. The ticket shows progress without making everyone follow the engineering conversation.

## Set up your coding agent

Open your project in your coding agent and paste this prompt.

```text
Guide me through TRACERS setup for this project, one question at a time.
Follow https://github.com/TrueHorizon-AI/SDLC/blob/main/SETUP.md
```

The agent checks what’s installed first. You can **install the SDLC now**, **measure your current workflow first**, **preview a review without installing**, or **add just the scorecard**. Tracking is opt-in for each engineer.

### How should the agent handle local commits?

Coding skill setup [asks once](./SETUP.md#choose-how-to-handle-local-commits) and remembers your choice in this clone.

| Mode | What happens after verification and required review |
| --- | --- |
| **Commit as I go** (recommended) | Commit T0/T1 locally when cleared. At T2/T3 or a mandatory live review, your approval triggers the exact local commit. The agent verifies it, reports the SHA and moves on. |
| **Stage for me** | Leave one change in your IDE’s Staged Changes and wait for you to commit it. |
| **Leave changes unstaged** | Keep the index untouched. You handle staging and committing. |

Say “Stage for me on this task” for a one-off override or “Remember Stage for me for this clone” to change the default. The setting stays in local Git config (`tracers.commitMode`) and applies to linked worktrees. Pushing, merging and deployment require separate authority.

## Update installed skills

```text
Update the TRACERS skills already installed in this project.
Follow https://github.com/TrueHorizon-AI/SDLC/blob/main/SETUP.md
```

Name a single skill to update just that one. The [setup guide](./SETUP.md) also covers manual installation, pinned versions and checking activation in a fresh session.

The coding skill works without Python. Automated scorecards require Python 3.9+. Custom harnesses can [supply decision history up front](./skills/tracers-sdlc/references/context.md).

## Remove TRACERS

```text
Remove TRACERS from this project. Confirm the cleanup with me first.
Follow https://github.com/TrueHorizon-AI/SDLC/blob/main/REMOVE.md
```

The agent [checks what’s installed](./REMOVE.md) and asks once before deleting skills, project instructions, scorecard records, reports and logs. Say “keep the scorecard” to remove only the coding skill.

## Try it on one change

Give the agent the task, any ticket reference and the actions it may take. Open the [HTML standard](./index.html) locally for the full review rules.

> Follow TRACERS. Sort invoices by date. Run the checks. For this task, stage the change for me to commit.

A local fix becomes a design decision when the server sends one page at a time.

> **T1 → T2 · Input requested.** Only the visible page sorted correctly. I recommend sorting in the API before pagination. Existing clients keep their default order. Do you approve that approach?

## How the skill guides the coding loop

- **Target** — Find the goal and relevant backlog decisions. Automatically gather scoped history for T2 and T3 changes to existing behaviour.
- **Risk** — For multi-component T2/T3 work, show the proposed commits, tiers, dependencies, checks and reviews before coding. Recheck combined risk.
- **Architect** — Separate established rules from assumptions. Resolve material uncertainty before coding. Protect drafts and user intent through retries, delays and competing edits.
- **Craft** — Isolate independently reviewable changes, even within one approved design. Explain inseparable changes. Stop at each required review before starting the next slice.
- **Evaluate** — Exercise the changed screen, API, integration or job. Show the observed result and gaps. Independently challenge assumptions and tests. Escalate unresolved doubt and block on critical or material findings.
- **Release** — Check authority and rollback readiness. Use approved recovery procedures and track deferred checks.
- **Steward** — Verify outcomes. Preserve decisions in tickets, commits or pull requests so others can resume without the chat.

**How the agent documents code.** In files that support comments, the agent adds or updates a short header explaining the file’s purpose and capabilities. A one- or two-line comment above each new or changed function, method and class explains what it does. Existing documentation and native docstrings count.

**How the agent keeps tickets useful.** The agent checks all tracker integrations authorised for the project. A supplementary integration can update a native checklist even when the primary connector only reads it. With permission, the agent updates the checklist as outcomes are verified, keeps decisions and dependencies in concise implementation notes, and links to engineering evidence. Reviews stay in the coding session. Comments flag decisions, material changes, risks, blockers or a handoff ready for acceptance. If native progress cannot be saved, the agent flags the gap once and keeps checkboxes out of the description.

**How project rules fit.** Keep the project’s coding, testing and reporting conventions alongside TRACERS. Apply stricter compatible controls. A branch review or technical verdict cannot replace a required per-commit decision. If rules genuinely conflict, the agent flags both and pauses the affected action.

## When to expect a review

| Tier | Example | Default review |
| --- | --- | --- |
| T0 · Mechanical | Fix a typo | Batch summary or sampling |
| T1 · Bounded | Add local sorting | Independent agent review and an optional human sanity check |
| T2 · Material | Change a public API | After independent agent review, the human operator reviews the code and approves each proposed commit live. |
| T3 · Critical | Change tenant isolation | Technical owner design approval first. The operator reviews the code as at T2, with independent critical-path and threat checks, a risk owner and a recovery plan. |

**How risk is assigned.** Using a protected capability does not automatically inherit its tier. Sorting an authorised list locally can be T1. Changing the shared query contract is at least T2. Changing who can see the results is T3. The agent identifies what could fail, who could be harmed and where the code controls that outcome. Independent review challenges both missed risk and unnecessary escalation.

**During development, T2 and T3 each require one human code review per proposed commit.** The operator driving the work reviews the code. Stricter project rules still apply.

- **Design approval** — Are we taking the right approach? The agent recommends a direction and seeks input on unresolved consequential choices before coding. T3 requires technical owner approval.
- **Code review** — Does the implementation deliver it safely? Every T2 and T3 commit needs human inspection of the exact diff and tests, even with an approved design.
- **Comprehension checkpoint** — What are we accepting? The agent explains impact, remaining risk and recovery during code review. One informed sign-off covers the implementation and its consequences.

> **T2 · Human code review required · Paused · A7.** Maya, please review the timeout fallback in `orders.ts` lines 42–48 and its tests. Both clients kept orders visible without the optional label and still surfaced order errors. After inspecting the code, do you approve that implementation in A7?

Review one intended commit at a time in **Staged Changes** when staging is enabled. If staging is unsafe, unavailable or outside scope, expect a **patch only** explanation, location, base and revision. Changes to the base, diff or risk require fresh checks and approvals. Urgency never lowers the tier. See section 07 of the standard for exceptions.

The optional [Git compliance checker](./skills/tracers-sdlc/references/compliance.md) validates the plan, runs checks against the staged tree and matches review evidence to the resulting commit. The coding skill works without Python. The checker needs Git and Python 3.9+. Without a local checker, use the configured runner or disclose manual checks when automation is optional. A mandatory CI or harness gate still has to pass.

## Measure the impact

The optional [TRACERS Scorecard](./skills/tracers-scorecard/SKILL.md) (v1.4.0) works independently. Measure your current workflow first or start alongside the SDLC. In **Review practice**, check whether the agent identified independent changes, followed the plan, presented the right diff, explained the decision and exercised the affected workflow. Under **Routing**, compare initial classification with overclassification and underclassification at review. See how much unrelated work entered T3 reviews. Read these alongside escaped risks, defects and rework. There is no target mix of tiers. Each validated outcome counts once. Missing evidence stays unscored.

- **Explore** — Download the [offline interactive example](./skills/tracers-scorecard/examples/scorecard.html). Filter [128 fictional work items](./skills/tracers-scorecard/examples/records.json) by team, tier or complexity and inspect the evidence behind each result.
- **Use** — Add the scorecard at any time with the [setup prompt](#set-up-your-coding-agent). You can also choose an approved external folder, pause or opt out. [Update installed skills](#update-installed-skills) without resetting your records.
- **Share** — Upgrade shared readers before adding v1.4.0 events. Contributors add separate records. Rebuild the HTML and Markdown summary after merging. The [methodology](./skills/tracers-scorecard/references/methodology.md) explains timing, cost, samples and gaps. Measurement adds no approval gates.

<!-- Keep the principles, loop, version and tier table aligned with the standard and skill on each revision. -->
## Engineering principles

- **Minimise the scope of human review while maximising its effectiveness.**

- **Minimise the cognitive cost of human review without diminishing its depth or rigour.**

- **Apply the minimum sufficient process to achieve the required level of confidence.** Reuse valid evidence and spend additional effort where uncertainty remains.

- **Classify the risk introduced by the change.** The importance of the surrounding system alone does not determine the tier.

- **Apply critical controls at the points where critical outcomes are determined.** Preserve the ability to develop and review surrounding functionality independently.

- **Preserve user intent across delays, failures, retries and competing operations.** Protect work in progress and make the result of each action clear.

- **Automate what can be objectively verified.** Independently challenge what requires technical reasoning. Reserve human attention for decisions requiring judgement, understanding and accountability.

- **Verify behaviour where it is experienced.** Exercise the changed path through the interface people or other systems use. Show what happened and what remains unverified.

- **Increase the intelligence available to the agent before increasing the obligations placed on the human.**

- **Plan in proportion to risk.** Seek human direction while consequential decisions are still inexpensive to change. Preserve autonomy over routine engineering decisions.

- **Work within the team’s existing engineering context.** Keep plans, decisions and progress visible in the shared systems where the team manages its work.

- **Communicate for the recipient.** Record for continuity. Interrupt only when attention is warranted.

- **Leave the ticket easier to understand than you found it.** Every update should improve the reader’s understanding of the work, its current state or what needs their attention.

- **Persist while evidence advances understanding.** Reassess when assumptions fail. Escalate when the decision exceeds the agent’s authority. Never compromise correctness, controls or acceptance criteria merely to achieve completion.

- **Leave the system easier to understand, change, test and operate wherever reasonably possible.** Prefer simplicity, cohesion and authoritative implementations. Treat unnecessary complexity as an engineering cost.

- **Preserve engineering knowledge beyond the lifetime of the conversation.** Discover and maintain authoritative context, use existing records wherever possible, and leave the smallest sufficient trail for others to continue confidently.

- **Restore safe operation promptly.** Preserve accountability under pressure. Make every exception explicit, bounded and temporary, and ensure that deferred obligations are resolved.

- **Measure engineering outcomes.** Evaluate speed, cost, quality, understanding and risk together. Use evidence to improve how the team works.

## Roadmap

**Pull request review.** Define how a second qualified human outside the authoring context reviews the combined T3 change before merge. The current checker covers individual commits. The two-human PR rule is planned and is not yet enforced.

**Optional context preloading.** Add ready-to-use harness integrations that automatically supply relevant engineering decisions before implementation and review. Test whether this helps smaller and open-weight models make more accurate decisions with fewer unnecessary questions, while tracking missed defects and unsafe approvals.
