# TRACERS · The Agentic SDLC Standard

TRACERS is TrueHorizon’s software development lifecycle for teams working with AI coding agents. The risk of each change determines how much planning, verification and human review it needs.

## Get started

1. **Read the standard.** Download [index.html](./index.html) and open it in a browser. Explore the seven phases, risk tiers and delivery record. No build or server is needed.
2. **Load the skill.** Copy [tracers-sdlc](./skills/tracers-sdlc/) into your harness’s skills directory. For a plain-instructions setup, copy [SKILL.md](./skills/tracers-sdlc/SKILL.md) into your project and tell the agent to follow it.
3. **Give the agent a task.** Share the outcome, a ticket if available and what the agent may change, stage or commit.

> Follow TRACERS. Add date sorting to the invoice list using the existing UI pattern. Run the relevant checks and stage the change for review. Leave the commit to me.

<!-- Keep the principles, loop, version and tier table aligned with the standard and skill on each revision. -->
## Engineering principles

- **Focus human review** on decisions where judgement matters.
- **Separate responsibilities.** Tools verify, independent reviewers challenge and humans accept risk.
- **Plan by risk.** Resolve consequential choices early.
- **Respect team conventions** for code, tickets and collaboration.
- **Learn from failures.** Reassess failing assumptions and escalate decisions outside the agent’s authority.
- **Protect the architecture.** Prefer simple, cohesive solutions with one source of truth.
- **Preserve knowledge.** Leave enough context to continue without the chat. Link existing records instead of duplicating them.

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
