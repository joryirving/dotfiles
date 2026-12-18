# Guarded actions

Use the resolved GitHub host and repository for every call. Use the latest audited head SHA for `$head`.

## Normal merge

```sh
gh pr merge "$pr" -R "$repo" "$method_flag" --match-head-commit "$head"
```

Use `--squash`, `--merge`, or `--rebase` as permitted. A rebase merge is distinct from updating the PR branch. For a required queue, omit the method flag. If GitHub rejects a merge, report its reason. If a queue request creates an auto-merge request instead of an entry, report that state separately. Do not submit queue requests while any audit gate is pending.

## Update the PR branch

```sh
gh api graphql --hostname "$host" -f query='
mutation($id: ID!, $head: GitObjectID!, $method: PullRequestBranchUpdateMethod!) {
  updatePullRequestBranch(input: {
    pullRequestId: $id, expectedHeadOid: $head, updateMethod: $method
  }) {
    pullRequest { headRefOid mergeStateStatus }
  }
}' -f id="$pr_id" -f head="$head" -f method="$update_method"
```

Use `REBASE` or `MERGE` for `$update_method`. If the mutation or expected-head guard is unavailable, rejected, or returns errors, stop for that PR. Do not substitute an unguarded command. After a successful update, require fresh checks and review on the new head. If either is missing, leave the PR open without enabling auto-merge.

## Explicit stale-base bypass

Use `gh pr merge` with `--admin` and `--match-head-commit` only after all of these checks pass:

1. The user explicitly authorizes the stale-base exception for the resolved scope. General merge authorization does not include admin bypass.
2. The active rulesets and classic protection show that freshness is the only unmet requirement. Check actual bypass permission. If rules or their satisfaction are unclear, skip. Never bypass a merge queue or another protection under this exception.
3. Compare base changes since the merge base with the PR against the current base. Explain why the base changes do not affect the PR's behavior or the validity of its CI and review. Consider shared dependencies, interfaces, build and test inputs, and deployment configuration. Disjoint paths alone are insufficient. If you cannot establish independence, use a guarded update instead.
4. Re-read the base, head, reviews, checks, and effective rules immediately before the call. If anything changed, stop and re-audit. The head guard protects only the head. An admin merge can waive all unmet protections, and this check cannot prevent a concurrent change to the base, reviews, or rules. Use this path only if the user accepts that limitation as part of the exception.

Record the bypassed rule, audited head and base, and the evidence that the changes are independent.
