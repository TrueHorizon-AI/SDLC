# Agent setup · ClickUp and native checklists

Install the connector for the current project. Do the work using the active harness. Keep the existing ClickUp integration and other settings intact. The only normal user actions are OAuth, OS permission prompts and private token entry when required.

## 1. Resolve the source and identity

1. Use the revision of this guide supplied by the engineer. For a branch URL, resolve it once to a commit SHA. Fetch `connectors/clickup-checklists/` from that same revision of [TrueHorizon-AI/SDLC](https://github.com/TrueHorizon-AI/SDLC) into a temporary directory, or use the matching extracted source ZIP. Inspect the files before running them. Do not execute remote shell pipelines or install unrelated project skills.
2. Check existing MCP connections. Reuse the official ClickUp connector. If missing, register `https://mcp.clickup.com/mcp` using the harness's supported remote MCP settings and have the user authorise the intended workspace through [ClickUp OAuth](https://developer.clickup.com/docs/connect-an-ai-assistant-to-clickups-mcp-server).
3. Get the numeric user ID via `clickup_get_user` and workspace ID via `clickup_get_workspace_hierarchy` (root ID) or the user's workspace URL. If ambiguous, ask which workspace. Never infer IDs from another engineer's configuration.

## 2. Check the local desktop

Find a stable Python 3.11+ interpreter with Tk on the machine running the harness. Use its absolute path for PYTHON in the examples. Use the platform's normal package manager or [Python installer](https://www.python.org/downloads/) if authorised and needed. See [platform prerequisites](./README.md#platforms). A headless runner or remote shell without the user's GUI and credential store cannot complete local setup.

From the downloaded connector directory, run the commands below with the actual numeric IDs. On Windows PowerShell, invoke a quoted executable with the call operator `&`. These checks do not change ClickUp data.

```text
PYTHON -I -B test_checklists.py --desktop
PYTHON -I -B install.py --workspace WORKSPACE_ID --account USER_ID
```

The test uses a unique disposable vault entry. The installer stages a versioned copy in the user's local application data, tries the existing credential and prints configuration after verifying the account, workspace and seven MCP tools. For JSON-based harnesses, add `--format json`. Stop on failed tests. Resolve missing OS dependencies, a locked vault, wrong IDs or connectivity problems before replacing credentials.

## 3. Authenticate only when needed

If there is no saved token, or the user wants to replace a rejected token, rerun the installer with `--setup`. Do this on the user's desktop with the same Python and IDs. Let the user enter their personal token from [ClickUp Settings → Apps](https://app.clickup.com/settings/apps) **only in the local masked dialog**. Pause any screen capture and UI inspection. Never request, read, print or store the token in chat, files, arguments, command history, logs or environment variables. Do not regenerate a token automatically. If the harness cannot display a private window, provide the exact local command for the user to run and then resume verification.

## 4. Register and verify

Merge only the generated `clickup_checklists` entry into the harness's supported local settings. In Codex, use the trusted project's `.codex/config.toml`. If settings are shared or tracked, use an appropriate local override or ask before editing them. Avoid duplicate entries, guard against unrelated name collisions and preserve custom settings. Keep a rollback copy of the previous checklist entry outside the repository. Do not stage, commit or publish machine-specific configuration. Other harnesses use the generated executable path and argument array with stdio transport and a 120-second tool timeout where supported.

Reload MCP connections if supported. Confirm seven tools appear. On a known accessible task, compare `list_checklists` using the native task ID with the official connector's task read including checklists. Never create, edit, assign or delete anything as a setup test. If the current session cannot refresh, test the generated stdio command directly with MCP initialize, tools/list and a read-only tools/call, then tell the user which reload remains. Report the installed revision, workspace, checks and any remaining gaps. Retain the previous installation until verification succeeds.
