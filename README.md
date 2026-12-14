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

## When to expect a review

| Tier | Example | Default review |
| --- | --- | --- |
| T0 · Mechanical | Fix a typo | Batch summary or sampling |
| T1 · Bounded | Add local sorting | Independent agent review and an optional human sanity check |
| T2 · Material | Change a public API | Independent agent review and live approval from the named owner before each commit |
| T3 · Critical | Change tenant isolation | Technical owner approval before implementation, then two qualified human approvals per commit, one outside the authoring context |

Mandatory review triggers and stricter project rules still apply. The skill guides agent behaviour. Permissions and automated enforcement depend on your harness, repository and CI configuration.
