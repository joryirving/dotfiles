{{ includeTemplate "shared/agent-operating-policy.md" . }}
{{ includeTemplate "shared/agent-workflow.md" . }}
{{ if index . "orcaHost" }}
## GitHub identity

Use ToolHive GitHub MCP as `itsmiso-ai` for GitHub operations. Confirm the account with `github_get_me` before the first write. Use native Git for local worktree operations. Before a local commit or native push, confirm that the author or push credentials, respectively, belong to `itsmiso-ai`. If you cannot confirm the identity, stop and ask. Never fall back to personal credentials.
{{ else if and .personal (eq .chezmoi.os "darwin") }}
## GitHub identity

Use native Git and `gh` as `joryirving` on this Mac. If the personal account is unavailable, ask instead of switching to ToolHive GitHub MCP.

Sign commits by default. If signing fails because 1Password is locked, retry only that commit with `git commit --no-gpg-sign` and report the unsigned commit. For other or unclear signing errors, stop and ask. Never disable signing in repository or global Git settings.
{{ end }}

## ToolHive and Dispatch

- ToolHive is a gateway to shared tools. When available, prefer it for Dispatch. Use `find_tool` with the service, task and exact operation as keywords. Check the returned name, description and input schema before calling `call_tool`. Never pick a write operation by search rank.
- For interactive Dispatch work, pass `agentName: "smurf"` wherever supported unless the user specifies another identity. To read the queue, find `get_queue` and call `dispatch-mcp_get_queue` with `parameters: {"agentName":"smurf"}`. Never use `next-task` to inspect the queue. It can assign work.
- If a write fails or times out, read back the current state before retrying. Never repeat a write through another connection to see if it worked.

{{ includeTemplate "agent-style.md" . }}
