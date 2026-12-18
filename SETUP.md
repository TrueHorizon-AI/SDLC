# TRACERS setup guide

For removal, follow the [removal guide](./REMOVE.md) and wait for confirmation before changing anything.

Use this guide in the engineer’s target project for installation or updates. **Ask one short question at a time.** Offer only relevant choices, wait for the answer and skip decisions already made. Never present the whole guide as a questionnaire. If the engineer has already specified the action and scope, proceed directly.

## 1. Inspect before changing anything

- Read the target project’s instructions and measurement policy. Identify the active harness and check for installed skills, version numbers, local edits, project references and any team scorecard. Only ask which harness to use if the destination is unclear.
- Resolve `main` at [TrueHorizon-AI/SDLC](https://github.com/TrueHorizon-AI/SDLC) or the engineer’s approved revision to one commit SHA. Use that revision for this guide and all source files. If the source is unavailable, use a verified local copy or request the missing source. Never guess the installation contents.
- Keep stricter controls and local customisations. Limit changes to the chosen project and authorised scorecard storage. Leave changes unstaged. Skip global harness settings, hooks, CI, commits and pushes.
- **Update request?** Go straight to [Update installed skills](#update-installed-skills). Skip installation and enrolment questions.

## 2. Choose the starting point

When neither skill is installed, ask the following question.

> How would you like to start?
>
> 1. Install the SDLC now.
> 2. Measure my current workflow first so I can compare results later.
> 3. Preview a review without installing anything.
> 4. Set up the scorecard only.

If a skill is already installed, start with what you found instead. Never reinstall it just because setup was rerun.

- **SDLC only** — “The coding skill is installed. Would you like to add a scorecard, check for updates or leave things as they are?”
- **Scorecard only** — “Would you like to keep measuring your current workflow, preview the SDLC or install it now?” If tracking is off, offer to configure it instead of continuing it.
- **Both installed** — Offer verification, updates or a change to measurement settings. Preserve the current mode unless asked to change it.

| Choice | Next step |
| --- | --- |
| Install now | [Install the coding skill](#install-the-selected-skills). If measurement is undecided, offer the optional scorecard below. |
| Measure first | Set up only the scorecard. Leave the coding workflow unchanged and follow [Measure before adoption](#measure-before-adoption). |
| Preview | Read the coding skill from the source. Walk through a typo and a shared API change, showing the message the owner would receive. Use hypothetical examples only. Make no changes, collect no data and stop after the preview unless asked to continue. |
| Scorecard only | Leave the coding skill and its configuration untouched. Offer the relevant storage choices. |
| Skip or cancel | Stop the requested setup. Preserve existing settings and data. |

## 3. Offer measurement only when relevant

Use [the scorecard instructions](./skills/tracers-scorecard/SKILL.md) and [methodology](./skills/tracers-scorecard/references/methodology.md). With Python 3.9+ available, run `python3 "$TOOL" status` from the project root, where `TOOL` is the absolute path to the installed or selected source copy of `scripts/scorecard.py`. Respect the engineer’s existing preference, including paused or disabled, unless they explicitly request a change. A shared store never enrols someone automatically.

Without Python 3.9+, skip the storage question and use the fallback below. If the engineer chose to measure first, ask only “Should I keep the records private on this machine or use the team store in this repository?” Skip this if the location is known.

For scorecard-only setup or when offering the optional scorecard alongside the SDLC, mention any team store and ask once if the preference is unknown.

> How would you like to handle the scorecard?
>
> 1. Private — keep my records on this machine outside Git.
> 2. Shared — keep team records in this repository.
> 3. Install only — make the skill available with tracking off.
> 4. Skip — leave the scorecard untouched.

- **Skip or no answer.** Leave the scorecard untouched. Silence never authorises collection.
- **Install only.** Copy the skill without initialising a store, collecting data or generating reports.
- **Private or shared.** Install the scorecard if missing. Explain visibility and use only authorised data. Reuse agreed measurement settings. For a new store, propose the scope, currency, observation window, minimum sample and retention together for confirmation. Follow the skill’s `init personal` or `init shared` instructions. Omit `--config` for an existing store. Support an approved external directory if requested. Never seed live records with example data.
- **No Python 3.9+.** Explain that automatic recording and reporting are unavailable. Offer installation only or a manual summary. A manual summary cannot start automated baseline tracking. The coding skill works independently. Never install dependencies without permission.

When tracking is enabled, run `report` to generate local `scorecard.html` and `summary.md`. Use a short conditional project instruction where needed to load the scorecard in opted-in sessions, check local status, record eligible work and refresh reports at handoff. No background service runs. Keep individual preferences and reports local. Shared mode stores configuration and individual records in `.tracers/scorecard/`. Sharing or committing data needs separate authority.

### Measure before adoption

Agree which tasks to observe and when to compare them. Record eligible work started under the original workflow as `baseline`. Leave the SDLC skill uninstalled and keep existing project rules in force. If the SDLC is already active, explain that a pre-adoption baseline requires credible earlier evidence or a comparable independent workflow. Never disable controls or relabel current work to manufacture one.

At the agreed checkpoint, summarise the evidence and ask “Would you like to install the SDLC now and compare the next similar tasks?” Wait for an explicit decision. If the engineer returns later with the setup prompt, check the existing scorecard for baseline work before offering installation. Keep its history and settings. Record comparable new work after adoption as `current`. Preserve the original cohort of work already underway.

## Install the selected skills

Copy each complete folder from [skills/](./skills/) into the project directory below, preserving its name. Use the same paths for manual installation. For a pinned rollout, name the approved commit SHA in the prompt.

| Harness | Project skills directory | Coding skill | Scorecard |
| --- | --- | --- | --- |
| [Codex CLI or IDE](https://developers.openai.com/codex/skills/) | `.agents/skills/` | `$tracers-sdlc` | `$tracers-scorecard` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/` | `/tracers-sdlc` | `/tracers-scorecard` |

For other harnesses, use the project’s native skills directory if supported. Otherwise copy each folder to `docs/<skill-name>/` and reference its `SKILL.md` from the project instructions. Keep scorecard activation conditional. Avoid duplicate copies or instructions.

When installing the [coding skill](./skills/tracers-sdlc/), check how existing rules handle planning, staging and approvals. Where needed, add a short project instruction with the local skill path. Preserve stricter requirements. Flag incompatible instructions for resolution before changing them.

> Apply TRACERS to implementation and review alongside project rules. Keep its per-commit planning, verification and approval requirements and any stricter local controls. A final technical review cannot replace a required live decision. If rules conflict, flag both and pause the affected step.

## Update installed skills

Update only the requested project skills, defaulting to all installed TRACERS skills. Skip missing or identical skills. Compare each installed folder with its source at the resolved SHA, including scripts, references and assets. Use the previous source revision where available to distinguish upstream changes from local edits.

Apply compatible changes in place. Preserve local additions, project rules and any customisations. Ask before overwriting anything you cannot reconcile safely. Preserve scorecard settings, pause state and historical records. Never reinitialise storage, enrol users or change tracking mode during an update. If migration is required, pause that update and explain the next step before touching data.

## Verify and finish

Check selected files and links against the pinned source. Report the installed versions, previous versions for upgrades, source SHA, paths changed and any unresolved differences. Include tracking state and local report paths only when relevant. Explain how to invoke installed skills. Distinguish files verified on disk from activation verified in a new session.

The engineer can verify activation in a fresh session with this prompt.

> Show the local path and version of each installed TRACERS skill. For the SDLC, explain how you would handle a typo and a public API change. For the scorecard, report storage mode and pause state. Make no changes.

Expect a T0 summary for a simple typo and at least T2 with independent review and live owner approval before committing a public API change. Installing skills alone does not provision reviewers or enforce Git checks.
