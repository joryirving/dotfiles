{{ includeTemplate "shared/agent-operating-policy.md" . }}
{{ includeTemplate "shared/agent-workflow.md" . }}

## ToolHive and Dispatch

- ToolHive is a gateway to shared tools. When available, prefer it for Dispatch. Use `find_tool` with the service, task and exact operation as keywords. Check the returned name, description and input schema before calling `call_tool`. Never pick a write operation by search rank.
- For interactive Dispatch work, pass `agentName: "smurf"` wherever supported unless the user specifies another identity. To read the queue, find `get_queue` and call `dispatch-mcp_get_queue` with `parameters: {"agentName":"smurf"}`. Never use `next-task` to inspect the queue. It can assign work.
- If a write fails or times out, read back the current state before retrying. Never repeat a write through another connection to see if it worked.

{{ includeTemplate "agent-style.md" . }}
