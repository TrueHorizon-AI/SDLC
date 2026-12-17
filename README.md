# TRACERS · TrueHorizon’s Agentic SDLC Standard

TRACERS helps teams ship with AI coding agents while keeping human review focused on consequential decisions.

The [SDLC standard](./index.html) sets risk tiers and review requirements. The [coding skill](./skills/tracers-sdlc/SKILL.md) (v1.0.21) guides the agent to handle routine work independently and explain key trade-offs before committing.

## Set up your coding agent

Paste this prompt in the project where you want to use TRACERS. **Already using the SDLC?** Use the same prompt to add the scorecard. You can append “Scorecard only, private mode” to leave the coding skill untouched and select private tracking in one step.

```text
Set up TRACERS in this repository only. Inspect existing skills, project
instructions and measurement policy. Preserve customisations and stricter
rules. Resolve main at https://github.com/TrueHorizon-AI/SDLC to a commit
SHA and use that revision throughout.

Unless I requested scorecard only, install skills/tracers-sdlc if missing.
Leave any existing SDLC installation and its configuration untouched.

For each new skill, copy the whole folder into this harness’s project
skills directory. If native skills are unavailable, use docs/<skill-name>/
and reference its SKILL.md in the project instructions. For a new SDLC
install, add a short instruction to apply it to implementation and review
if needed. Avoid duplicates and flag conflicts.

With Python 3.9+, run scripts/scorecard.py status from the project root
using the installed or downloaded scorecard. Honour any existing choice,
including paused or disabled, unless I request a change. If I haven’t
chosen, mention any team store and ask once. Leave tracking off by default.
1. Private — keep my records on this machine outside Git.
2. Shared — keep team records in .tracers/scorecard/ in this repository.
3. Install only — make the scorecard available without tracking.
4. Skip — leave the scorecard untouched.

For options 1–3, install skills/tracers-scorecard if missing. Only enable
tracking with explicit consent. For private or shared tracking, follow its
SKILL.md, agree on missing settings and initialise or reuse the selected
store. Keep example data separate. Generate the local HTML scorecard and
Markdown summary with the report command. If Python is unavailable, flag
the limitation and continue setup without automated tracking.

For opted-in sessions, add a brief project instruction if needed to load
the scorecard, check local status, record eligible work when active and
refresh reports at handoff. Keep individual preferences and reports local.

Verify new files against the source. Report versions, SHA, changed paths,
tracking status, any report paths and how to invoke each skill. Leave
changes unstaged. Skip global settings, hooks, CI, commits and pushes.
```

Each engineer opts in separately, even with shared storage. The [coding skill](./skills/tracers-sdlc/) works without Python. The [scorecard](./skills/tracers-scorecard/) needs Python 3.9+ for automation and can provide a manual summary otherwise.

For manual setup, copy each selected folder into the project directory below. For a team rollout, replace `main` in either prompt with an approved commit SHA.

| Harness | Project skills directory | Coding skill | Scorecard |
| --- | --- | --- | --- |
| [Codex CLI or IDE](https://developers.openai.com/codex/skills/) | `.agents/skills/` | `$tracers-sdlc` | `$tracers-scorecard` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/` | `/tracers-sdlc` | `/tracers-scorecard` |

## Update installed skills

Paste this in the same project to update whichever skills are installed. To update just one, replace the first sentence with “Update only tracers-sdlc” or “Update only tracers-scorecard”.

```text
Update the installed TRACERS skills in this repository to the latest
version. Skip missing skills.

Resolve main at https://github.com/TrueHorizon-AI/SDLC to one commit SHA.
Locate the installed copies, including any project instruction references.
Compare each selected skill with its folder under skills/ at that SHA.
Skip identical copies. Where possible, compare against the previous source
revision to distinguish local edits from upstream changes. Keep local edits.
Ask before overwriting anything you cannot reconcile safely.

Update each selected skill in place, including scripts, references and
assets. Preserve project rules, local additions, scorecard preferences,
pause state, settings and historical records. Never reinitialise a store
or change tracking mode. If migration is required, pause that update
and explain the next step before touching any data.

Verify updated files and links. Report old and new versions, the source
SHA, changes and any unresolved differences. Leave changes unstaged.
Do not commit or push.
```

## Verify in a fresh session

> Show the local path and version of each installed TRACERS skill. For the SDLC, explain how you would handle a typo and a public API change. For the scorecard, check its status and report the storage mode and whether collection is paused. Make no changes.

Expect a T0 batch summary for a simple typo and at least T2 with independent review and live owner approval before committing a public API change. If a skill didn't load, invoke it explicitly or point the agent to its installed `SKILL.md`. Installing skills alone does not provision reviewers, enforce Git checks or start background tracking.

**Context retrieval.** The skill directs the agent to look up relevant decisions before coding and review. Teams with a custom harness can [connect the optional Git history helper](./skills/tracers-sdlc/references/context.md) to supply that context up front.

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
