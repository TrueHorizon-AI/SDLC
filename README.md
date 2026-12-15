# TRACERS · The Agentic SDLC Standard

TRACERS is TrueHorizon's software development lifecycle for teams working with AI coding agents. It uses the risk of each change to decide how much planning, verification and human review it needs. Routine work can move quickly, while consequential decisions reach the right people before a commit.

## Read the standard

Download [index.html](./index.html) or clone this repository, then open the file in a browser. No build or server is needed.

Start with **01 TRACERS** to explore the seven phases from defining the outcome to operating the software. Use **02 Risk route** to classify a change and **03 Delivery record** to see what belongs in the team's ticket or handoff.

## Use it with a coding agent

1. Copy the [tracers-sdlc folder](./skills/tracers-sdlc/) into your coding harness's skills directory. If your harness uses plain instructions, copy [SKILL.md](./skills/tracers-sdlc/SKILL.md) into your project and tell the agent to read and follow it.
2. Give the agent a task, the intended outcome and a ticket reference if available. Specify what it may change, stage or commit.
3. At a review checkpoint, open **Staged Changes** in your IDE or inspect the supplied patch. Review the highlighted decision and evidence, then approve that revision, request changes or put it on hold.

For example, try this first task.

> Follow the TRACERS skill. Add date sorting to the invoice list using the existing UI pattern. Run the relevant checks and stage the change for review. Leave the commit to me.

## How the skill guides the coding loop

<!-- Keep this summary, version and review table in sync with index.html and SKILL.md whenever the workflow changes. -->
[SKILL.md](./skills/tracers-sdlc/SKILL.md) (v1.0.13) turns the seven SDLC phases into instructions the agent follows on each task. Enforcement depends on your harness, repository and CI settings.

- **Target** — Check the goal, repository rules and linked ticket. Ask once if a ticket is missing.
- **Risk** — Assess related changes together. Choose the highest applicable tier and check for mandatory review.
- **Architect** — Reuse existing rules and simplify where practical. Flag costly coupling and ask before expanding scope.
- **Craft** — Group code, tests and docs by purpose. When authorised, stage one logical change at a time.
- **Evaluate** — Test the proposed change and obtain any required independent review. Summarise routine work by tier. Pause for required sign-off before committing.
- **Release** — Confirm release authority, the verified build and the rollback plan.
- **Steward** — Validate outcomes, track material debt and retire temporary code. Update tickets when authorised.

When assumptions fail, the agent revisits the earliest affected phase and keeps valid work.

## When to expect a review

| Tier | Example | Default review |
| --- | --- | --- |
| T0 · Mechanical | Fix a typo | Batch summary or sampling |
| T1 · Bounded | Add local sorting | Independent agent review and an optional human sanity check |
| T2 · Material | Change a public API | Independent agent review and live approval from the named owner before each commit |
| T3 · Critical | Change tenant isolation | The technical owner approves the design first. Two qualified humans approve each commit, one outside the authoring context. |

Mandatory review triggers and stricter project rules still apply. A change to the base, diff or risk requires fresh verification and any required approvals.
