---
name: tracers-scorecard
description: Measure engineering outcomes, compare delivery workflows or AI adoption, maintain a personal or shared engineering scorecard, or report opt-in measurements during coding work. Use independently or alongside any SDLC. Applies when requested or explicitly enabled for the project. Skip routine coding when measurement is off.
---

# TRACERS engineering scorecard v1.3.0

Help a team decide whether a change in how it works is worthwhile. Measure delivery, human effort, quality, understanding, autonomy, cost, maintenance and risk together. Keep the development workflow intact. This skill has no power to approve, block or change a tier, review, commit or deployment.

## Establish consent and scope

1. Read [the methodology](references/methodology.md) before collecting or comparing. Identify the project root and any existing measurement policy. Use Python 3.9+ and the whole skill folder. Set `TOOL` to the absolute path of `scripts/scorecard.py`. Run from the project root or insert `--project "/absolute/project"` before the subcommand.
2. For a demonstration, open [the synthetic example](examples/scorecard.html) or run `python3 "$TOOL" demo --out-dir "/approved/demo"`. Keep examples separate from live evidence. A demonstration needs no enrolment.
3. In a shared store, confirm readers support v1.3.0 before adding new-format events. Preserve older records. For real work run `python3 "$TOOL" status`. Honour an existing choice. If unset and measurement was requested, offer once per project and engineer, mentioning any existing team store. **“Shall I keep a private scorecard on this machine, add records to the team’s repository, use an approved external folder, or leave tracking off?”** Explain which data will be visible. Silence leaves collection off. Remember explicit opt-out with `init disabled` if local preferences are allowed. Never enrol someone just because a team store exists.
4. Agree on eligible work, cohort assignment, outcome boundary, source access, comparable time windows, sampling, currency, retention and who can see the results. Reuse existing agreements. Use only authorised data. Avoid prompts, source text, names, private links, sensitive identifiers and individual pay. Use opaque references and random actor aliases. Shared records and reports can still identify work. Obtain permission before sharing or migrating anything.
5. For a **new** store, copy [the example settings](assets/config.example.json) to an approved temporary file. Set the currency, observation window and sample floor. Optionally add `blended_hourly_cents` and `expected` per the [configuration schema](references/config.schema.json). The command sets the mode. For an **existing** store omit `--config`. Run exactly the chosen mode.

```sh
python3 "$TOOL" init personal --config "$SETTINGS"
python3 "$TOOL" init shared --config "$SETTINGS"
python3 "$TOOL" init external --directory "/approved/absolute/folder" --config "$SETTINGS"
```

Preferences are local to the resolved checkout in `~/.tracers-scorecard/<project-hash>/`. Personal data lives under `data/` there. Shared mode creates `.tracers/scorecard/config.json` and individual records inside the repo. External mode uses the approved directory. Switching mode does not migrate records. Use `pause` to suspend writes, `resume` to restart or `init disabled` to opt out. Leave historical evidence intact. Never re-prompt during routine work. No daemon runs. Load this skill in each session intended to collect evidence.

## Maintain the evidence as work proceeds

Use existing task, review, Git, usage and incident evidence at natural boundaries. Do not interrupt delivery for instrumentation. If running alongside another workflow, preserve its approvals and exact staged changes. Never stage, commit, transmit or publish records without separate authority.

- **Acceptance** — Decide one stable project and work ID per independently validated outcome. Reuse them across sessions, contributors, branches, commits and retries. Record one `start` with the original context and cohort. For historical comparisons reconstruct only what the sources support.
- **Work and review** — Append one `contribution` for each non-overlapping block of evidence. Use a stable slot and reference per contribution. Reuse the same actor alias for that person's intervals. Count a decision once. Capture active attention separately from queue time. Never infer active minutes from chat gaps or commit timestamps.
- **Validation** — The outcome owner records one `validated` when the agreed result is verified. Confirm completeness across contributors before declaring `complete: true`. Leave unfinished work open. A merge alone may not establish value.
- **Independent checks** — If comparable first-candidate checks or timed agent reviews exist, append an optional `evaluation` with those observations. Keep independent review minutes separate from human attention.
- **Human checkpoint outcomes** — Use the existing review evidence. When coverage is complete, the outcome owner includes one `evaluation.human_decisions` entry per completed human decision. Use a unique opaque `slot` and a primary `outcome` of `approved`, `clarified`, `technical`, `product` or `defect`. Include `unnecessary` only where independently assessed. An approval without edits still has value. A draft question, simulated response or pending decision cannot establish a human outcome. Omit incomplete coverage. These observations never grant approval.
- **Commit and review audit** — For sampled work, compare the actual patches, related changes and review requests with the applicable rules. Record initial routing separately. In the same audit, list each intended commit once in `audit.candidates`. Check the effective tier independently, verify one coherent purpose, inspect batch boundaries and match the review to the verified revision. Check low-tier summaries, isolated mandatory reviews and cumulative risk. Report missing labels alongside accuracy. Omit unknowns and follow the [audit rubric](references/methodology.md#audit-commits-and-review-requests).
- **Review practice** — Preserve the first plan and request by reference before corrections. For sampled outcomes, independently assess `planned`, `sequenced`, `scope_match`, `presentation`, `decision_clear` and `exercised` per candidate. Use `pass`, `fail` or `na` under the rubric and omit unknowns. Compare actual work with the plan, index or patch, requests and observed results. A passing build, a linked diff or a human approval alone cannot establish these judgements. Do not count retries as new outcomes or retrospectively award a pass after repair.
- **Sampling and follow-up** — Append an `audit` from an existing handoff or independent sample. Avoid turning review into an exam. At window close append `followup` for the same outcome. Check outstanding follow-ups with `status` on subsequent authorised runs. Missing observations remain unknown.
- **Stable delivery** — Use `evaluation.first_ready`, `validated.at` and the closed-window `followup` to compare time to first candidate, verified delivery and stable outcome. Record `stability` as `clear`, `restored` with `last_verified`, or `open` when evidence supports the classification. Include attributable human `rework_minutes` once. Omit unknown stability. Report unresolved outcomes and coverage alongside the median.
- **Input** — Follow [the event schema](references/record.schema.json) and [example records](examples/records.json). The [minimal input](examples/minimal-input.json) shows a two-hour outcome with unknown effort and no risk scheme. Supply a JSON object or array to `python3 "$TOOL" add -` via stdin, or replace `-` with an approved file. Only `version` and `id` may be auto-filled. Retain returned IDs for corrections. Check status before retrying interrupted writes.
- **Reconcile** — Run `validate` after imports and merges. Correct a fact by adding a fresh event in the same logical slot with `supersedes` listing the previous active UUIDs and all replacement fields. For a conflict, reconcile the evidence with its owner first. Never silently discard a branch, edit history or sum duplicate claims.

## Generate and use the scorecard

Run `python3 "$TOOL" report` after meaningful updates and at handoff. It refreshes `scorecard.html` and `summary.md` under the local `reports/<mode>/` folder. Offer both paths. An explicit `--out-dir` replaces those filenames in an approved destination. Keep generated tables outside shared history by default. Rebuild from merged records. Filters change the view only. Treat the entire HTML as sensitive, including filtered-out rows.

Compare decision outcomes with review effort, and delivery speed with stability and total effort including rework. Check the denominators before comparing stages. Explain one useful movement, the strongest counter-signal, coverage and the next check. For example, “Delivery was quicker, but more low-risk work concealed material risk. Audit a matched sample of T1 changes before adjusting review policy.” Prefer “insufficient evidence” to a speculative conclusion. Never rank individuals or treat an association as proof. Leave changes to the delivery rules to the responsible team.

If collection or reporting fails, explain the gap briefly, retain valid evidence and continue authorised engineering work. If Python is unavailable, use the same definitions for a clearly labelled manual summary and disclose unavailable checks. Never claim persistence or validation that did not happen.
