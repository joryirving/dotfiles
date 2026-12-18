# Audit data and rules

Collect fresh data for each pull request. Do not rely on `gh pr list` values after the initial selector match. Use raw API actor fields when identity matters: GitHub CLI output can render an app as `app/name` or omit the `[bot]` suffix. Match the canonical login and actor type exactly.

## Pull request snapshot

Use a GraphQL query for merge rules, reviews, threads, and permissions:

```sh
gh api graphql -f query='
query($owner: String!, $name: String!, $number: Int!) {
  repository(owner: $owner, name: $name) {
    pullRequest(number: $number) {
      id number url state isDraft merged mergedAt
      baseRefName baseRefOid headRefName headRefOid
      headRepository { nameWithOwner }
      isCrossRepository maintainerCanModify
      mergeable mergeStateStatus reviewDecision
      viewerCanMergeAsAdmin viewerCanDisableAutoMerge
      autoMergeRequest { mergeMethod enabledBy { login } }
      isMergeQueueEnabled isInMergeQueue mergeQueueEntry { state }
      author { login __typename }
      statusCheckRollup { contexts(first: 100) {
        pageInfo { hasNextPage }
        nodes {
          __typename
          ... on CheckRun { name status conclusion detailsUrl }
          ... on StatusContext { context state targetUrl }
        }
      } }
      reviews(first: 100) {
        pageInfo { hasNextPage }
        nodes { author { login __typename } state commit { oid } submittedAt body }
      }
      reviewThreads(first: 100) {
        pageInfo { hasNextPage }
        nodes { isResolved isOutdated path }
      }
      reviewRequests(first: 100) {
        totalCount
        nodes { requestedReviewer {
          __typename
          ... on User { login }
          ... on Bot { login }
          ... on Team { slug }
        } }
      }
    }
  }
}' -f owner="$owner" -f name="$name" -F number="$pr"
```

If `pageInfo.hasNextPage` is true for checks, reviews, or threads, fetch all pages. Treat an incomplete list as unread. `gh pr view "$pr" --json reviews,statusCheckRollup,files` is not a substitute for missing pages. For required checks that name an app integration, fetch the head commit check runs with REST to match `app.id`:

```sh
gh api --paginate "repos/$repo/commits/$head/check-runs?per_page=100"
```

## Release-cut detection

Skip a pull request that cuts or publishes a release, even when its checks and reviews pass. The default skip applies to `release-please` and similar release automation. Check the repository for release configuration or a release workflow, such as `release-please-config.json`, `.release-please-manifest.json`, or a workflow that uses `release-please-action`.

Treat a pull request as a release cut when any strong signal matches:

- The author is the release bot, such as `release-please[bot]` or `app/release-please`.
- The head branch follows the release-please branch pattern, such as `release-please--branches--main`.
- The labels include `autorelease: pending`, `autorelease: tagged`, or an equivalent release label.
- The title follows a release pattern, such as `chore(main): release 1.2.3` or `release: 0.4.0`, especially when the changed files update the release manifest, changelog, and version fields.
- The pull request only updates release metadata such as the manifest, changelog, and package or chart version for a release.

A bot actor or release branch is enough to skip. For a title-only signal, also inspect the changed files and repository release configuration before deciding. If the signal is uncertain, skip the pull request and report why. Act on a release cut only when the request explicitly names that pull request and authorizes the release.

## Repository rules and permissions

Read both rulesets and classic branch protection. Rulesets on a branch can come from the repository or an organization.

```sh
encoded_base="$(python3 -c 'import sys,urllib.parse; print(urllib.parse.quote(sys.argv[1], safe=""))' "$base")"
gh api --paginate "repos/$repo/rules/branches/$encoded_base?per_page=100"
gh api --paginate "repos/$repo/rulesets?per_page=100"
gh api "repos/$repo/rulesets/$ruleset_id"
gh api "repos/$repo/branches/$encoded_base/protection" 2>/dev/null || true
gh api "repos/$repo" --jq '{permissions,default_branch,allow_squash_merge,allow_merge_commit,allow_rebase_merge,allow_auto_merge,delete_branch_on_merge}'
gh api graphql -f query='
query($owner: String!, $name: String!, $branch: String!) {
  repository(owner: $owner, name: $name) {
    viewerDefaultMergeMethod
    mergeCommitAllowed
    rebaseMergeAllowed
    squashMergeAllowed
    deleteBranchOnMerge
    mergeQueue(branch: $branch) { id }
  }
}' -f owner="$owner" -f name="$name" -f branch="$base"
```

The effective branch rules show the rules that apply. Ruleset detail supplies `bypass_actors` and `current_user_can_bypass`. The pull request snapshot supplies `viewerCanMergeAsAdmin` and `viewerCanDisableAutoMerge`. A classic protection endpoint can return 404 when it is disabled. Do not treat 404 as permission to bypass.

Interpret blocking rules explicitly:

- `required_status_checks.parameters.strict_required_status_checks_policy: true` is the up-to-date rule. `mergeStateStatus: BEHIND` points to this rule only when no other rule is unsatisfied.
- `required_status_checks.parameters.required_status_checks` lists required contexts and their `integration_id`. Required checks must exist on the current head and pass.
- `pull_request` rules cover required approvals, dismissal of stale reviews, code owner review, last push approval, and thread resolution. Satisfy these with real reviews. Do not bypass them.
- `required_linear_history`, `required_signatures`, `required_deployments`, `code_scanning`, `file_path_restriction`, `file_path_pattern`, `workflows`, and `merge_queue` are separate rules. Only `required_status_checks` strict up-to-date is bypassable by default.
- `BLOCKED` can have several causes. Resolve each unsatisfied rule from the rules, checks, reviews, and threads. If the cause is unclear, skip.

`mergeStateStatus` values: `CLEAN` normally permits merge. `BEHIND` means the head is behind the base under a strict rule. `BLOCKED` means a protection rule is unsatisfied. `DIRTY` means conflict. `DRAFT` means draft. `UNKNOWN` means GitHub has not computed mergeability. `HAS_HOOKS` and `UNSTABLE` still require the check and rule audit. Always confirm with the actual gates.

## Check audit

Use checks from the exact head SHA. If the rollup includes only a page or another SHA, fetch the head commit checks and statuses instead.

- Accept a completed check with conclusion `success` or `neutral`. Accept `skipped` only for a non-required check or when the effective repository policy explicitly accepts skipped required checks. Do not accept a skipped required security or build gate as proof.
- Block on `failure`, `cancelled`, `timed_out`, `action_required`, `startup_failure`, or `stale`. Block on status context `failure` or `error`.
- Treat `QUEUED`, `IN_PROGRESS`, `PENDING`, and `EXPECTED` as pending. Wait with a bounded event watch, then re-read the snapshot. Missing required checks are pending until the wait expires, then skip.
- A required check can match by context name and integration id. Do not accept a same-name check from another app when the rule names an integration.
- Do not accept a check result from an earlier head, a different workflow run SHA, or a skipped workflow when the required context is missing.

## Review audit

Fetch all reviews and threads. For each trusted actor, use the newest review from that actor on the current head. A review with `commit_id` or `commit.oid` different from the current head is stale. If the review body carries an `ai-pr-review-sha` or metadata `head_sha`, it must also equal the current head.

Block when any of these conditions exists:

- `reviewDecision` is `CHANGES_REQUESTED` or any current review from a trusted reviewer requests changes.
- Any unresolved review thread exists, including an outdated thread unless the repository policy explicitly allows outdated threads to stay unresolved.
- The required review gate is missing, the approving reviewer is the pull request author, or the reviewer lacks trusted permission.
- The latest trusted reviewer review on the current head is not an approval.

A trusted human approval is a native `APPROVED` review on the current head from a non-author collaborator with write, maintain, or admin permission, or a reviewer that the repository's protection rules count as an approval. Check the collaborator permission through the API when the policy requires independent proof.

### `pr-reviewer-action` adapter

Use this adapter only when the repository workflow uses `misospace/pr-reviewer-action` or the request names that reviewer. Identify the trusted reviewer actor from the workflow's app token. Do not trust a marker in a review or comment written by any other actor.

The managed review body contains HTML comments and a handoff block:

- `<!-- ai-pr-reviewer:{...} -->` holds metadata such as `head_sha`, `base_sha`, `review_result`, and `required_checks`.
- `<!-- ai-pr-review-sha:<sha> -->` binds the body to a head.
- `<!-- ai-pr-reviewer-handoff:v1 -->` is followed by a JSON block with `head_sha`, `verdict`, `review_result`, unresolved requirement ids, unresolved review obligations, and unresolved required checks.

Apply these checks:

1. Require the exact trusted app actor and a review on the current head.
2. Require metadata `head_sha`, marker SHA, and handoff `head_sha` to equal the current head. Missing or malformed markers do not certify approval. A body-only fallback review without a `commit_id` bound to the head is not approval.
3. Require handoff `verdict` to be `approve`. Treat any `request_changes` verdict, blocking review state, or unaddressed blocker finding as a block.
4. For certified approval, require a native `APPROVED` review from the trusted actor on the exact head, with metadata `review_result` in `clean` or `issues`, not `partial`, and no unresolved requirement ids or review obligations. The action publishes native `APPROVED` only when coverage is complete and approval is certified.
5. An advisory `COMMENTED` review, including `verdict: approve` with `review_result: partial` or unresolved coverage checks, is not a certified approval. Use it only when the sweep request explicitly accepts that reviewer's advisory or partial approval. Report the partial state and coverage gaps in the outcome.

## Unrelated base delta test

A bypass of the strict up-to-date rule is allowed only when the base changes are provably unrelated to this pull request. If proof is incomplete, treat the delta as related and update or rebase the branch instead.

1. Fetch all pull request changed paths:

   ```sh
   gh api --paginate --jq '.[].filename' "repos/$repo/pulls/$pr/files?per_page=100"
   ```

   If the API truncates the file list or the list cannot be read, stop the test as unproven.

2. Find the merge base between the audited head and the current base. Use existing Git objects only. If objects are missing, fetch them into a temporary bare repository outside the user's checkout. Do not modify a working tree or branch.

   ```sh
   git merge-base "$head" "$base"
   git diff --name-only "$merge_base" "$base"
   git diff --name-only "$merge_base" "$head"
   ```

3. Require both changed-path sets to be disjoint. Also require that the base delta does not touch CI, build, shared test, shared template, or dependency configuration that can change checks or runtime behavior. Examples include `.github/`, workflow files, lockfiles, root dependency manifests, and shared build or test configuration.
4. If any path overlaps, any shared configuration changed, the base is unknown, or the comparison failed, the base delta is related. Use the update or rebase path.
5. Re-run this test immediately before a bypass merge. The base can move after the first check.
