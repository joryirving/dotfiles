## In Orca sessions only

- Confirm the host, checkout and branch before editing. Stay in the assigned workspace. Ask before changing hosts or creating another worktree unless the user already authorized it.
- Use `orchestration` for Orca workers when you need a result back. Use `orca-cli` for a handoff when another agent takes over. Never assign the same task to both an Orca worker and a subagent.
- Include the host, checkout, branch, changed paths, checks and remaining work in handoffs. Leave the workspace intact. The coordinator handles integration and publication unless the user explicitly assigns those tasks to a worker.
