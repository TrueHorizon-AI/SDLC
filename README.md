# TRACERS · TrueHorizon’s Agentic SDLC Standard

TRACERS helps teams ship with AI coding agents while keeping human review focused on consequential decisions.

The [SDLC standard](./index.html) sets risk tiers and review requirements. The [coding skill](./skills/tracers-sdlc/SKILL.md) (v1.0.21) guides the agent to handle routine work independently and explain key trade-offs before committing.

## Set up your coding agent

Open your project in your coding agent and paste this prompt.

```text
Guide me through TRACERS setup for this project, one question at a time.
Follow https://github.com/TrueHorizon-AI/SDLC/blob/main/SETUP.md
```

The agent checks what’s installed first. You can **install the SDLC now**, **measure your current workflow first**, **preview a review without installing**, or **add just the scorecard**. Tracking is opt-in for each engineer.

## Update installed skills

```text
Update the TRACERS skills already installed in this project.
Follow https://github.com/TrueHorizon-AI/SDLC/blob/main/SETUP.md
```

Name a single skill to update just that one. The [setup guide](./SETUP.md) also covers manual installation, pinned versions and checking activation in a fresh session.

The coding skill works without Python. Automated scorecards require Python 3.9+. Custom harnesses can [supply decision history up front](./skills/tracers-sdlc/references/context.md).

## Try it on one change

Give the agent the task, any ticket reference and the actions it may take. Open the [HTML standard](./index.html) locally for the full review rules.

> Follow TRACERS. Sort invoices by date. Run the checks and stage the change for review. Leave the commit to me.

A local fix becomes a design decision when the server sends one page at a time.

> **T1 → T2 · Input requested.** Only the visible page sorted correctly. I recommend sorting in the API before pagination. Existing clients keep their default order. Do you approve that approach?

## How the skill guides the coding loop

- **Target** — Find the goal and relevant backlog decisions. Automatically gather scoped history for T2 and T3 changes to existing behaviour.
- **Risk** — Scale planning and review to each change and the combined impact of related work.
- **Architect** — Separate established rules from assumptions. Resolve material uncertainty before coding. Protect drafts and user intent through retries, delays and competing edits.
- **Craft** — Stage one change at a time when authorised. Reassess stalled fixes and escalate scope changes.
- **Evaluate** — Independently derive the expected result and challenge both tests and code. Escalate unresolved technical doubt to a more capable reviewer. Block on critical or material findings.
- **Release** — Check authority and rollback readiness. Use approved recovery procedures and track deferred checks.
- **Steward** — Verify outcomes. Preserve decisions in tickets, commits or pull requests so others can resume without the chat.

## When to expect a review

| Tier | Example | Default review |
| --- | --- | --- |
| T0 · Mechanical | Fix a typo | Batch summary or sampling |
| T1 · Bounded | Add local sorting | Independent agent review and an optional human sanity check |
| T2 · Material | Change a public API | Independent agent review and live approval from the named owner before each commit |
| T3 · Critical | Change tenant isolation | The technical owner approves the design first. Two qualified humans approve each commit, one outside the authoring context. |

At a live checkpoint the agent explains the user impact, recommends a direction and asks one specific question. Keep detailed evidence in the review record. Surface the risks and gaps that matter to the decision. A clarification keeps the change paused.

> **T2 · Manual review required · Paused · A7.** Customers can still see their orders during a catalog timeout. I recommend omitting the optional label until the catalog recovers. Maya, do you approve that fallback for A7?

Review **Staged Changes** or the exact patch before commit. Changes to the base, diff or risk require fresh checks and approvals. Urgency never lowers the tier. See section 07 of the standard for exceptions.

The optional [Git compliance checker](./skills/tracers-sdlc/references/compliance.md) validates the plan, runs checks against the staged tree and matches review evidence to the resulting commit. The coding skill works without Python. The checker needs Git and Python 3.9+. Without a local checker, use the configured runner or disclose manual checks when automation is optional. A mandatory CI or harness gate still has to pass.

## Measure the impact

The optional [TRACERS Scorecard](./skills/tracers-scorecard/SKILL.md) (v1.2.0) works independently. Establish a baseline with your current workflow, then compare similar changes after adoption. Check whether each patch had the right tier, belonged in its review batch and matched the reviewed revision. See which reviews clarified a decision, changed direction or caught a defect. Compare avoidable interruptions and active review time with correctness, rework, missed reviews and time to stable delivery.

- **Explore** — Download the [offline interactive example](./skills/tracers-scorecard/examples/scorecard.html). Filter [128 fictional work items](./skills/tracers-scorecard/examples/records.json) by team, tier or complexity and inspect the evidence behind each result.
- **Use** — Add the scorecard at any time with the [setup prompt](#set-up-your-coding-agent). You can also choose an approved external folder, pause or opt out. [Update installed skills](#update-installed-skills) without resetting your records.
- **Share** — Contributors add separate records. Rebuild the HTML and Markdown summary after merging. The [methodology](./skills/tracers-scorecard/references/methodology.md) explains timing, cost, samples and gaps. Measurement adds no approval gates.

<!-- Keep the principles, loop, version and tier table aligned with the standard and skill on each revision. -->
## Engineering principles

- **Minimise the scope of human review while maximising its effectiveness.**

- **Apply the minimum sufficient process to achieve the required level of confidence.** Reuse valid evidence and spend additional effort where uncertainty remains.

- **Preserve user intent across delays, failures, retries and competing operations.** Protect work in progress and make the result of each action clear.

- **Automate what can be objectively verified.** Independently challenge what requires technical reasoning. Reserve human attention for decisions requiring judgement, understanding and accountability.

- **Increase the intelligence available to the agent before increasing the obligations placed on the human.**

- **Plan in proportion to risk.** Seek human direction while consequential decisions are still inexpensive to change. Preserve autonomy over routine engineering decisions.

- **Work within the team’s existing engineering context.** Keep plans, decisions and progress visible in the shared systems where the team manages its work.

- **Persist while evidence advances understanding.** Reassess when assumptions fail. Escalate when the decision exceeds the agent’s authority. Never compromise correctness, controls or acceptance criteria merely to achieve completion.

- **Leave the system easier to understand, change, test and operate wherever reasonably possible.** Prefer simplicity, cohesion and authoritative implementations. Treat unnecessary complexity as an engineering cost.

- **Preserve engineering knowledge beyond the lifetime of the conversation.** Discover and maintain authoritative context, use existing records wherever possible, and leave the smallest sufficient trail for others to continue confidently.

- **Restore safe operation promptly.** Preserve accountability under pressure. Make every exception explicit, bounded and temporary, and ensure that deferred obligations are resolved.

- **Measure engineering outcomes.** Evaluate speed, cost, quality, understanding and risk together. Use evidence to improve how the team works.

## Roadmap

**Optional context preloading.** Add ready-to-use harness integrations that automatically supply relevant engineering decisions before implementation and review. Test whether this helps smaller and open-weight models make more accurate decisions with fewer unnecessary questions, while tracking missed defects and unsafe approvals.
