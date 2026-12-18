# Remove TRACERS from a project

Use this guide in the project where TRACERS was installed. A full removal covers the coding skill, the optional scorecard and their project-specific artifacts. Honour any narrower request, such as keeping the scorecard running independently.

## Ask once before deleting anything

Inspect silently and read-only. Make your first response a short, project-specific summary and one confirmation question. Wait for an explicit yes. The initial removal prompt alone gives no permission to delete. If nothing is installed and no artifacts remain, say so and stop.

> In `orders-app`, I’ll remove both TRACERS skills, their entries in `AGENTS.md`, the local Git commit preference, scorecard preferences, reports and logs, and 24 shared team records in `.tracers/scorecard/`. Uncommitted records may be unrecoverable. Your code, other rules and Git history will stay intact. Proceed?

Adapt the example to the actual inventory. Name the project, identify any shared or external locations, and use real counts where available. Mention anything that must remain. Keep it brief. A refusal or silence leaves everything untouched. A narrower answer limits the cleanup.

## Find what belongs to this installation

- **Skills and instructions.** Check the project’s active harnesses for `tracers-sdlc` and `tracers-scorecard` under `.agents/skills/`, `.claude/skills/`, `docs/` or the configured project skills directory. Identify their activation and measurement instructions in files such as `AGENTS.md` or `CLAUDE.md`, plus dedicated ignore entries and setup files. Distinguish installed copies from local additions. Never treat the upstream SDLC source repository as a project installation.
- **Git preference.** When removing the coding skill, check `git config --local --no-includes --get-all tracers.commitMode`. If present, include it in the confirmation and mention linked worktrees share it. After approval, remove only that key with `git config --local --unset-all tracers.commitMode` and verify it is absent. Preserve it when only removing the scorecard.
- **Scorecard.** Check `.tracers/scorecard/` for shared configuration and records. Check this checkout’s `~/.tracers-scorecard/<project-hash>/` for `preference.json`, personal `data/` and `reports/<mode>/`, even when paused, disabled or using a different mode now. Inspect tracked, untracked and ignored files. Respect team ownership and retention rules. Only include deletions the operator can authorise. When a team store is retained, remove the approved local activation and preferences without changing team data.
- **Other outputs.** Check known report destinations and installation or session records for generated HTML, Markdown, exports, demos, logs, caches and temporary TRACERS files. Only include items attributable to this installation. For an external store or custom output directory, include only verified project-owned artifacts. Name their paths in the confirmation and obtain explicit permission to delete them. Preserve data used by other projects. Never infer ownership from a generic filename like `summary.md`.

To locate the private directory without writing anything, run this from the same project root used for measurement. It mirrors the [scorecard CLI](./skills/tracers-scorecard/scripts/scorecard.py).

```sh
python3 -B -c 'import hashlib, os, pathlib as p; root=p.Path.cwd().resolve(); print(p.Path.home()/".tracers-scorecard"/hashlib.sha256(os.fsencode(root)).hexdigest()[:24])'
```

Without Python, use an equivalent local SHA-256 calculation or an already verified path. If the checkout moved or a location cannot be verified, leave uncertain files in place and report the gap.

## Clean up and verify

1. Recheck the approved inventory against the working tree and staged diff. Skip files that changed since confirmation. Preserve the index, unrelated edits, local customisations, other skills and shared parent directories. Never follow symlinks into another location. Leave newly discovered or ambiguous items alone.
2. Remove only the approved TRACERS instructions, installed files and artifacts. Use exact paths. Never wipe the entire skills directory, `.tracers/` or `~/.tracers-scorecard/`. Preserve unrelated content in mixed files. Remove empty directories created solely for TRACERS. Leave application work, review patches, required audit evidence, tickets, global settings, other checkouts and Git history intact. Never disable independent project controls. If a required hook or CI job depends on a skill, flag the dependency before removing it.
3. Check the diff and filesystem, including ignored and local paths. Verify the index is unchanged and no active instructions point to removed skills. Preserve any retained skill’s configuration and data. Do not run commands that recreate the reports or log the removal as scorecard work.
4. Briefly report what was removed, retained or inaccessible. Leave repository changes unstaged. Do not commit or push. Explain that a fresh session picks up the removal and other clones and prior Git revisions keep their copies.
