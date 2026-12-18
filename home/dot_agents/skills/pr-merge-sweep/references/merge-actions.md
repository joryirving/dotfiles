# Guarded merge actions

Use `gh` and the GitHub API from the repository context. Do not change a local checkout, commit, push, or rewrite a branch locally. Before every mutation, read a fresh pull request snapshot with the query in [audit](audit.md). Compare the head SHA, base SHA, checks, reviews, threads, rules, and bypass permissions with the audited decision.

## Pause and restore auto-merge

If `autoMergeRequest` is set and the pull request needs a wait, update, or rebase, disable auto-merge before changing anything. Record `autoMergeRequest.mergeMethod` and the enabling actor. Confirm `autoMergeRequest` is null before the long operation. A pull request with auto-merge can merge before the review gate finishes.

```sh
gh pr merge "$pr" -R "$repo" --disable-auto
```

Restore the original method only if the pull request is still open and the sweep skips it. Use the GraphQL mutation so the record matches the original setting:

```sh
gh api graphql -f query='
mutation($id: ID!, $method: PullRequestMergeMethod!) {
  enablePullRequestAutoMerge(input: {pullRequestId: $id, mergeMethod: $method}) {
    pullRequest { autoMergeRequest { mergeMethod } }
  }
}' -f id="$pr_id" -f method="$original_method"
```

Never restore auto-merge after a merge. Automatic remote branch deletion follows the repository setting. Do not pass `--delete-branch`, because it can touch local branch state.

## Update or rebase a branch

Use the GraphQL mutation with `expectedHeadOid` so a changed head cannot be rewritten:

```sh
gh api graphql -f query='
mutation($id: ID!, $oid: GitObjectID!, $method: PullRequestBranchUpdateMethod!) {
  updatePullRequestBranch(input: {
    pullRequestId: $id,
    expectedHeadOid: $oid,
    updateMethod: $method
  }) {
    pullRequest { headRefOid mergeStateStatus }
  }
}' -f id="$pr_id" -f oid="$head" -f method=REBASE
```

Use `REBASE` when the request asks for a rebase, the repository requires linear history, or the pull request has a linear commit sequence and the merge method is squash or rebase. Use `MERGE` when the request or repository convention favors merging the base into the head branch. Do not switch methods silently after a rejection or conflict. Skip the pull request and report the failure.

The update produces a new head SHA. Fetch the new snapshot, wait for checks and reviews on that SHA with a bounded watch, then run the full audit again. Do not carry old check or review results to the new head. If the trusted reviewer does not produce an approval for the new head, skip the pull request unless the review policy explicitly allows it.

`gh pr update-branch "$pr" --rebase -R "$repo"` exists, but it lacks the expected-head guard. Use it only after an immediate fresh read when the GraphQL mutation is unavailable, and re-read the result before continuing.

## Wait for pending work

Prefer an event watch over repeated polling. For pull request changes:

```sh
gh event listen --resource "$pr_url" \
  --event com.github.pull_request.review.submitted.v1,com.github.pull_request.state.changed.v1,com.github.pull_request.head.changed.v1,com.github.pull_request.check_suite.status.changed.v1 \
  --timeout 10m
```

Read the pull request after each event and before acting. If event listening is unavailable, use `gh pr checks "$pr" --watch --interval 10` for checks with a harness timeout, then read reviews and threads. Default total wait is 10 minutes. On timeout, skip the pull request and report the pending item. Never wait without a bound.

## Normal merge

Resolve one permitted method: `--squash`, `--merge`, or `--rebase`. Match the request, then the existing auto-merge method, then the repository's `viewerDefaultMergeMethod` if that method is allowed. If no permitted method is clear, ask one question before starting the sweep.

```sh
gh pr merge "$pr" -R "$repo" ${method_flag} --match-head-commit "$head"
```

Report success only after a fresh read shows `state: MERGED`, `merged: true`, the expected target base, and a merge commit. For a squash or rebase merge, the original head can be unreachable from the default branch. Still require the merged pull request to record the audited head and expected base.

If the repository uses a merge queue, the normal merge enqueues the pull request. Confirm `isInMergeQueue` or the queue entry, and wait with a bounded watch if requested. Report `queued` while the pull request remains open. Do not use `--admin` to skip a queue unless `merge_queue` is explicitly included in the allowed bypass rules.

## Bypass the strict up-to-date rule

Use the bypass path only when all of these conditions hold:

1. The only unsatisfied rule is the strict up-to-date rule. All checks, reviews, threads, and other rules pass independently.
2. `viewerCanMergeAsAdmin` is true, or the current user has admin permission and the applicable ruleset allows the current user to bypass. Do not infer permission from a previous command.
3. The unrelated base delta test in [audit](audit.md) proves that base commits do not touch paths changed by the pull request and do not change shared CI, build, shared test, or dependency configuration.
4. The bypass rule is allowed by the sweep policy. By default only the strict up-to-date rule is allowed.
5. The fresh snapshot immediately before the call still shows the same head and base evidence and no new failed check or refused review.

```sh
gh pr merge "$pr" -R "$repo" ${method_flag} --admin --match-head-commit "$head"
```

`--admin` bypasses every unmet rule at once. The independent audit is the protection against unintended bypasses. Do not call it when any other rule is unmet or unclear. Do not retry after an ambiguous error until a fresh read shows the pull request is still open and the conditions still hold. Record the bypassed rule, the base SHA, the audited head SHA, and the disjoint-path evidence in the report.

## Outcome verification

After any action, take a fresh snapshot.

- Normal or bypass merge: require `state: MERGED`, `merged: true`, `mergedAt` non-null, expected `baseRefName`, and a merge commit. If the head changed before the call, `--match-head-commit` refuses the merge. Re-audit or skip; do not remove the guard.
- Branch update: read `headRefOid` and `mergeStateStatus`. If the head changed, re-audit from the first audit step. If no update happened, report the reason and continue.
- Queue: report `queued` if the pull request stays open in the queue. Report merged only after the fresh read shows a merge.
- API error: read the pull request state before deciding whether the action happened. Never repeat an admin merge, force-push, or branch rewrite blindly.
