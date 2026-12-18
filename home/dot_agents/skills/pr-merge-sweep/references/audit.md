# Review evidence

Read all relevant reviews and threads. Match reviewer identities through GitHub API actor fields. Use the latest applicable review from the trusted actor. An older approval does not override a newer refusal, dismissal, or withheld verdict. Do not ignore a current changes-requested decision or unresolved findings because the chosen reviewer approved.

## PR-Reviewer-Action

Identify the trusted publishing actor from the repository's trusted base configuration or the user's explicit instructions. Match the actor exactly. A marker in a comment from another actor or a green review workflow does not prove approval.

Accept a native `APPROVED` review from that actor with its review commit bound to the current head. If the action publishes review metadata or a handoff, make sure its head and verdict agree with the native review. Reject malformed or contradictory evidence and material unresolved findings. Treat withheld approval as incomplete and apply the exception below when eligible. Do not require a second human reviewer for the skill's own gate. GitHub still enforces any repository requirement for human approval.

Outside the dependency-update exception below, accept an advisory `COMMENTED` verdict only with explicit user permission. Require the managed review and its structured approval verdict to bind to the exact head. Report any coverage gaps. Advisory approval does not satisfy GitHub's native approval requirements.

For a routine dependency update, assess an incomplete review yourself without asking for permission or requesting another review. Require a trusted review on the exact head that withheld approval only for evidence coverage. Inspect the diff and each gap. Use available evidence about the artifact, release changes, and deployment impact. A missing receipt or unavailable source does not block the merge by itself. Explain why each remaining gap does not matter for this update. If a blocking finding or material uncertainty remains, skip. This exception cannot replace a required GitHub approval or override changes requested. Report the bot's actual verdict and the basis for your audit. A raw `approve` field does not count as approval.
