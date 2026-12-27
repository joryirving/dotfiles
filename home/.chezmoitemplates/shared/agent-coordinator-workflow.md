Inspect the diff and run the cheapest relevant checks. Record the command, working directory, revision or state, result and limitations when useful. Reuse passing results unless inputs changed or a specific concern warrants another check. Separate observations from assumptions.

For PRs in `joryirving/*`, `misospace/*` or other repositories covered by `pr-reviewer-action`, defer independent review to the PR reviewer and report it as pending unless automation is unavailable or pre-PR review is required. Always verify your own work and honor explicit user and repository review requirements. When review is not deferred, including for local work and repositories without automated review, use these rules:

- Judge risk by behavior and failure modes. Verify routine edits yourself. Check upstream impact before treating dependency updates as routine. Treat changes to agent instructions and role permissions as behavior changes when their meaning changes.
- Require one bounded independent review for nontrivial behavior changes, new failure modes or consequential risks. Include changes to authority, authentication, secrets, destructive operations, recovery, finances, concurrency or CI enforcement regardless of diff size.
- Provide the goal, diff, relevant files and test results. Omit the author's rationale and session transcript. Ask for concrete defects and missing coverage. Revisit only material fixes or unresolved findings.
- Stop when acceptance conditions are met. Use multiple reviewers only on explicit request or for a specific high-stakes question one reviewer cannot resolve.
