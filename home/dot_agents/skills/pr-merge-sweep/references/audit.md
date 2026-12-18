# Review evidence

Read all relevant reviews and threads. Match reviewer identities through GitHub API actor fields. Use the latest applicable review from the trusted actor. An older approval does not override a newer refusal, dismissal, or withheld verdict. Do not ignore a current changes-requested decision or unresolved findings because the chosen reviewer approved.

## PR-Reviewer-Action

Identify the trusted publishing actor from the repository's trusted base configuration or the user's explicit instructions. Match the actor exactly. A marker in a comment from another actor or a green review workflow does not prove approval.

Accept a native `APPROVED` review from that actor with its review commit bound to the current head. If the action publishes review metadata or a handoff, make sure its head and verdict agree with the native review. Reject malformed or contradictory evidence, material unresolved findings, and withheld approval. Do not require a second human reviewer for the skill's own gate. GitHub still enforces any repository requirement for human approval.

Accept an advisory `COMMENTED` verdict only if the user explicitly permits that reviewer's advisory approval. Require the managed review and its structured approval verdict to bind to the exact head. Report partial coverage and its gaps. Advisory approval does not satisfy GitHub's native approval requirements.
