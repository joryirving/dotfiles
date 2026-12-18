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

## Stale-base bypass

Use `gh pr merge` with `--admin` and `--match-head-commit` only after all of these checks pass:

1. Require the sweep's review gate and green CI on the exact head. Confirm that freshness is the only unmet requirement under active rulesets and classic protection. Confirm that the account can bypass it. Do not use admin merge for a required queue, another blocker, or unclear rules.
2. Inspect the intervening base changes and their effect on the PR. Consider shared dependencies, interfaces, build and test inputs, and deployment configuration. Separate file paths alone do not establish independence. If the changes affect the PR or its review or CI evidence, or if the impact is unclear, use a guarded update.
3. Re-read the base, head, reviews, checks, and effective rules immediately before the call. If anything changed, re-audit. The head guard does not lock the base, reviews, or rules.

For chart or image updates, check whether the changes affect the same deployed component or share configuration or test inputs. Independent updates can pass this check. Record the bypassed rule, audited head and base, and why the changes are independent.
