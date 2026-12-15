# TRACERS · The Agentic SDLC Standard

TRACERS is TrueHorizon’s software development lifecycle for teams working with AI coding agents. The risk of each change determines how much planning, verification and human review it needs.

## Get started

1. **Read the standard.** Download [index.html](./index.html) and open it in a browser. Explore the seven phases, risk tiers and delivery record. No build or server is needed.
2. **Load the skill.** Copy [tracers-sdlc](./skills/tracers-sdlc/) into your harness’s skills directory. For a plain-instructions setup, copy [SKILL.md](./skills/tracers-sdlc/SKILL.md) into your project and tell the agent to follow it.
3. **Give the agent a task.** Share the outcome, a ticket if available and what the agent may change, stage or commit.

> Follow TRACERS. Add date sorting to the invoice list using the existing UI pattern. Run the relevant checks and stage the change for review. Leave the commit to me.

<!-- Keep the principles, loop, version and tier table aligned with the standard and skill on each revision. -->
## Engineering principles

- **Minimise the scope of human review while maximising its effectiveness.**

- **Automate what can be objectively verified.** Independently challenge what requires technical reasoning. Reserve human attention for decisions requiring judgement, understanding and accountability.

- **Plan in proportion to risk.** Seek human direction while consequential decisions are still inexpensive to change. Preserve autonomy over routine engineering decisions.

- **Work within the team’s existing engineering context.** Keep plans, decisions and progress visible in the shared systems where the team manages its work.

- **Persist while evidence advances understanding.** Reassess when assumptions fail. Escalate when the decision exceeds the agent’s authority. Never compromise correctness, controls or acceptance criteria merely to achieve completion.

- **Leave the system easier to understand, change, test and operate wherever reasonably possible.** Prefer simplicity, cohesion and authoritative implementations. Treat unnecessary complexity as an engineering cost.

- **Preserve engineering knowledge beyond the lifetime of the conversation.** Discover and maintain authoritative context, use existing records wherever possible, and leave the smallest sufficient trail for others to continue confidently.

## How the skill guides the coding loop

The skill (v1.0.14) turns the SDLC into instructions for each task. Your harness, repository and CI settings determine enforcement.

- **Target** — Check the goal, repository guidance and relevant backlog discussions. Ask once for a missing ticket.
- **Risk** — Assess related changes together and identify the highest applicable tier and review triggers.
- **Architect** — Check existing rules and past decisions. Agree on material trade-offs.
- **Craft** — Keep code, tests and affected docs together. Stage one logical change when authorised.
- **Evaluate** — Verify the exact change, obtain independent review where required and pause for sign-off when due.
- **Release** — Confirm release authority, the verified build and recovery steps.
- **Steward** — Validate outcomes and keep guidance current. Preserve rationale in tickets, commits or pull requests.

## When to expect a review

Review **Staged Changes** in your IDE or the supplied patch. Approve the exact revision, request edits or put it on hold.

| Tier | Example | Default review |
| --- | --- | --- |
| T0 · Mechanical | Fix a typo | Batch summary or sampling |
| T1 · Bounded | Add local sorting | Independent agent review and an optional human sanity check |
| T2 · Material | Change a public API | Independent agent review and live approval from the named owner before each commit |
| T3 · Critical | Change tenant isolation | The technical owner approves the design first. Two qualified humans approve each commit, one outside the authoring context. |

Mandatory review triggers and stricter project rules still apply. If the base, diff or risk changes, repeat verification and renew required approvals.
