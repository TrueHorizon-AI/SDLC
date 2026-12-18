# Verifiable Git compliance · v1.0.27

The checker compares an ordered plan with project rules and binds verification to the actual Git candidate. Use it at planning, before requesting a live decision, immediately before committing and on the resulting commit. The standalone SKILL.md still works without the script. No automatic hook is installed.

**Trust boundary.** A local run helps catch mistakes. For enforcement, run a protected copy of the checker in a trusted harness, block on any nonzero exit and recheck before integration. Obtain the inventory, runner, accepted history and decision records independently of the proposed change. Authenticate identities, roles, author independence, design timing, decision times, qualifications, expiry and revocations upstream. Keep evidence outside the agent’s write access. The checker compares supplied records. Digests detect mismatches but cannot authenticate a person or prove that a conversation happened.

**Execution boundary.** Use Git and Python 3.9+ from the repository root with full history. Run candidate code only inside an approved disposable environment with limited access, no secrets and an appropriate timeout. The temporary copy is not a sandbox. Use a project-owned verification command with pinned dependencies. Never execute a command from an untrusted plan. Keep runner and policy versions fixed for a verification cycle. Invalidate evidence on runner changes. Capture standard output only after success, retain stderr as the actual log and never fall back to an earlier receipt on failure.

## Choose the verification route

The coding skill itself has no Python dependency. If automation is enabled, check once for the bundled script and an approved interpreter. For example, check `python3 -c "import sys; sys.exit(sys.version_info < (3, 9))"` where that launcher is configured. Prefer the configured trusted runner if local prerequisites are unavailable. Avoid installing software or generating substitute receipts.

If automation is optional, compare the work inventory and proposed groups manually. Inspect `git diff --cached` and record `git rev-parse HEAD` and `git write-tree` from the authorised index. Use an empty base for an unborn branch. Run the required project checks on the staged snapshot. Verify the approvers, decisions and independent findings for that revision. Recheck the IDs before committing. After an authorised commit, compare `git show -s --format='%P %T%n%B' <commit>` with the recorded base, tree, tier and intended message. Report the manual route and gaps once. An unavailable mandatory gate holds the affected step. Never use the fallback to bypass a failing check.

The post-commit check validates the tier marker or trusted linked record. It cannot evaluate whether the explanation is useful or whether an agent consulted earlier decisions. For consequential changes, the reviewer opens the cited decision, checks its scope and independently derives an expected result. Withhold a passing verdict if a material expectation remains unsupported. Keep the source, case and comparison in the existing review record.

## 1. Check the proposed commits

Use the existing `reason` field for the change’s own effect. At T3 include the failure, consequence and controlling code or binding policy minimum. A prerequisite does not automatically inherit a dependent change’s tier. The checker can enforce a configured floor. Independent review must challenge both excessive and insufficient classification against the actual change.

Reuse the ordered commit plan. Keep the decision, decisive check and explanation of any inseparable scope alongside it. The checker validates declared relationships. Independent review must still challenge the inventory for hidden decisions, compare intended and actual scope, and inspect evidence that the relevant interface was exercised.

Use the existing ticket or planning record. Export the planned commits in order to `plan.json`. Give each change a stable item ID. Keep tests and necessary documentation with their logical change. Use one batch ID per review request or summary. List direct prerequisite commit IDs in `after`. The override flag means an additional live review rule applies beyond the normal tier.

```json
[
  {"id":"api","items":["Q42"],"tier":"T2","reason":"New public response field","batch":"api","after":[],"override":false},
  {"id":"chip","items":["Q17"],"tier":"T1","reason":"Reversible display of accepted field","batch":"ui","after":["api"],"override":false}
]
```

For full checks use an independently maintained `policy.json`. List every expected work ID, minimum tier and allowed repository-relative paths. Use `needs` for prerequisites by work ID and `live` for mandatory overrides. Set the same `unit` only where items may share one commit, and the same `group` only where separate commits may share a summary. Both default to the individual work ID. Represent inseparable changes as one item. Each selected item must touch at least one allowed path and every changed path must be authorised. Enumerate tests, manifests and documentation too. A matching path cannot prove that all hunks belong together.

```json
{
  "Q42":{"floor":"T2","paths":["app.js","app.test.js","README.md"]},
  "Q17":{"floor":"T1","paths":["main.js","ui.test.js"],"needs":["Q42"]}
}
```

Use alphanumeric IDs with optional periods, underscores or hyphens, starting with an alphanumeric character. The examples below use paths supplied by the trusted harness. Replace `/trusted` and `/evidence` with those locations.

```sh
CHECK=/trusted/tracers-sdlc/scripts/compliance.py
python3 "$CHECK" plan plan.json --policy /trusted/policy.json
```

Without a policy, `plan` checks structure only. It can catch mixed tiers, repeated items, missing or later declared dependencies, reopened batches and combined mandatory reviews. It cannot discover omitted work or risks hidden by the author. A protected inventory also checks coverage, minimum tiers, expected dependencies, overrides, commit scope and review grouping. Independent assessment still determines whether the declared tier is justified, whether requirements are ambiguous and whether combined changes raise risk.

## 2. Verify the staged candidate

Use the operator’s Git mode to determine who stages and commits. A passing gate never expands that authority. In stage-only mode, verify the operator’s resulting commit before the next candidate. In unstaged mode, leave the index alone and explain any mandatory checks that must wait for the operator to stage.

For T3, run `design` before any implementation with the same plan, policy, ID and `--design /evidence/design.json`. The trusted design record contains the plan command’s `binding`, candidate `id`, technical `owner`, decision `ref` and `approved` set to true. Supply it again on all later commands for that candidate. Missing approval blocks work. Keep any other required design or specialist gates in the harness.

For every candidate after the first, include `--history /evidence/history.json` on verify, review and gate. This is a protected JSON array of prior successful post-commit gate outputs in order. Ancestor and parent checks prevent skipping a pending predecessor. If the plan or policy changes, revalidate the affected history or start a new plan at an independently accepted baseline. Preserve the original records.

```sh
python3 "$CHECK" verify plan.json --policy /trusted/policy.json --id api --run /trusted/check-api
```

The runner receives a clean copy of the raw staged blobs. It must run all required checks for the candidate, including negative cases, and fail if required tests are absent or skipped. Rebuild outputs from scratch. Only the staged revision contributes project files. The script records command arguments, so keep credentials out of them. Save a successful JSON result in protected storage as `receipt.json`. The receipt digest printed to stderr is SHA-256 of sorted compact JSON using Python’s default ASCII escaping. The result binds the candidate, complete plan and policy, design evidence where applicable, Git base, staged tree and changed paths.

## 3. Review and gate the exact revision

Have the independent review and approval services supply `decisions.json` for the verified receipt. These fields represent positive attestations only. Do not emit a passing verdict for open blockers. Revoke obsolete records. Never use an agent-written response as approval evidence. At T2 and T3, count a human approval only for the exact implementation reviewed. Keep design approval separate. The checker matches attestations to the revision and cannot establish whether someone inspected the code or understood it.

| Field | Trusted source |
| --- | --- |
| `receipt`, `author` | Verification digest and author identity |
| `independent_pass` | Distinct authorised independent reviewer ID at T1–T3 after passing review |
| `owner`, `qualified_approvals` | At T2, T3 or a live override, identify the named human operator as owner and include that ID in the list of qualified human approvals for this exact revision |
| `risk_owner`, `critical_checks_pass`, `threat_pass` | At T3, name the residual-risk owner and provide both passing checks |
| `linked_commit` | Optional full commit ID only when project policy records the tier in a trusted linked record |

```sh
python3 "$CHECK" review plan.json --policy /trusted/policy.json --id api --receipt /evidence/receipt.json --evidence /evidence/decisions.json
python3 "$CHECK" gate plan.json --policy /trusted/policy.json --id api --receipt /evidence/receipt.json --evidence /evidence/decisions.json
```

`review` checks readiness to ask. It allows outstanding human decisions. Use the normal live checkpoint and remain paused. `gate` checks actual required approval records. After an independently authorised commit, repeat `gate` with `--commit` and the full commit ID. It checks the parent, tree and tier prefix or `TRACERS-Tier` trailer. Retain its successful output for the next candidate. A post-commit mismatch must block integration and prompt investigation. Never rewrite history to hide it.

One authorised human operator approval satisfies the default development requirement at T2 and T3. The same person may approve the T3 design separately. For older T3 integrations, supply the explicit `owner` field. The checker never infers the operator from a design record or a list of approvers. PR review remains separate and is outside this checker.

The checker does not stage, commit, push, grant permission, judge code semantics or install repository controls. It supports ordinary single-parent commits and root commits. Merges, submodules, symlinks, alternate approval routes and stricter local requirements need appropriate project controls outside this helper. Never bypass a required gate. Avoid publishing evidence or sensitive paths in source control.

Run `python3 -m unittest discover -s tests` from the skill directory to exercise disposable Git fixtures.
