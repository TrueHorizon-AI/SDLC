# ClickUp checklists

Keep [ClickUp’s official MCP connection](https://developer.clickup.com/docs/connect-an-ai-assistant-to-clickups-mcp-server) for search, tasks, Docs and member lookup. This local stdio server adds seven native checklist tools through the [ClickUp REST API](https://developer.clickup.com/reference/editchecklistitem).

## Set up from chat

Open the target project in a local coding harness. Paste the following prompt with the URL of [SETUP.md](./SETUP.md) or attach that file.

> Set up ClickUp and native checklists for this project using the linked SETUP.md. Keep my existing connections, handle installation and configuration, and verify with a read-only check. Keep tokens out of chat.

Use the same [source ZIP](../clickup-checklists.zip) on all three platforms. The agent can work from the repository directly. The engineer signs into ClickUp and, if needed, enters a [personal API token](https://app.clickup.com/settings/apps) in a local masked window. The installer never asks for a token as a command argument.

## Platforms

Use a local desktop, Python 3.11+ with Tk and a harness that launches stdio servers. No pip dependencies or public listener are required.

| OS | Credential storage | Prerequisites |
| --- | --- | --- |
| macOS | Login Keychain via Security.framework | Python with Tk, e.g. the python.org build. Approve the expected Keychain request for Python. |
| Windows | Credential Manager, local user | Python for Windows with Tcl/Tk. Use the Windows interpreter, including for tests. |
| Linux | Secret Service via /usr/bin/secret-tool | Unlocked desktop keyring, session D-Bus and Tk. Debian/Ubuntu packages include python3-tk, libsecret-tools and a provider such as gnome-keyring. |

Run the [desktop test](./SETUP.md) before first use. It uses a temporary dummy credential and displays an auto-closing window. macOS and Linux desktop checks have passed. Native Windows testing is still pending.

## Tools and permissions

Use native task IDs. Call `list_checklists` first for checklist and item IDs. Use `create_checklist`, `edit_checklist` and `delete_checklist` for groups, and `create_checklist_item`, `edit_checklist_item` and `delete_checklist_item` for individual entries. Set `resolved` to true or false. Assignees are decimal user ID strings. Set `assignee` or `parent` to null to clear. Checklist positions start at zero. Each create call creates one object. Read back before retrying an uncertain write.

The official connector uses OAuth. The local extension uses a separate [personal token](https://developer.clickup.com/docs/authentication) with the user’s permissions. The extension validates the account and workspace during setup. For each operation it retrieves the task, checks the configured workspace and verifies supplied checklist, item and parent IDs. Deletes need a local confirmation within 45 seconds. Other writes can proceed without a separate dialog. Configure your harness's tool permissions accordingly.

Treat scripts and the local interpreter as trusted software. Other programs running as your OS user may have access to the same credential store. On Mac, prefer one-time access when prompted for an interpreter. The local setup dialog and OS prompts are private. Avoid screen sharing, clipboard history, HTTP logging and agent screenshots during setup.

## Maintenance

Run the same setup guide to update. The installer uses a content-specific directory, so you can restore the previous MCP entry for rollback. Older Swift macOS and Python Windows/Linux installations use compatible credential names. Only one checklist server should be enabled per project. Keep local machine paths and IDs out of shared Git changes.

For removal, disable just `clickup_checklists` in the harness. To also remove the shared local credential, run the registered executable with the same arguments, replacing `serve` with `forget`, and type REMOVE in your own terminal. This can affect other projects or older versions using the same credential. Rotate a compromised token in ClickUp.

For maintainers, run `python -I -B test_checklists.py --desktop` and `python -I -B package.py` from this directory after a change. The archive is generated only from the allowlisted source files. Never edit a second platform copy.
