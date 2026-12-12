---
name: wrapup
description: Return the current repository to its clean default branch after a merged GitHub pull request.
disable-model-invocation: true
---

# Wrap up a merged pull request

Use this skill only on explicit request. Load the shared Git and GitHub skills when available. Reuse their repository, pull request, and worktree guidance. Otherwise, use local Git and read-only GitHub tools or `gh`.

## Verify completion

1. Record the current branch, full HEAD SHA, and checkout path. Use `git worktree list --porcelain -z` to identify the primary checkout and linked checkouts. Stop on a detached HEAD, a bare primary checkout, or uncertain checkout ownership.
2. Identify the target GitHub repository and matching fetch remote. Read the default branch from GitHub, for example with `gh repo view HOST/OWNER/REPO --json defaultBranchRef`. Do not assume `origin`, `main`, or a cached remote HEAD is correct.
3. If already on the default branch in the primary checkout, skip PR lookup and task cleanup. Still check cleanliness and synchronization. Do not look for old task branches to remove.
4. Otherwise, identify one PR for the task using a known PR URL or GitHub head lookup. Match the head repository and branch against the task and local configuration. A branch name alone is insufficient, especially for forks or reused names. Require `MERGED` into the verified default branch, a merge commit SHA, and the final PR head SHA. Stop if any evidence is missing or ambiguous.
5. Require the local feature tip to equal the final PR head SHA. Stop on any mismatch, including local commits absent from the PR. Inspect the branch upstream and live PR head ref if present. Stop if the live head advanced or points to unrelated work. A deleted remote head is expected after merge. A stale tracking ref is not proof of publication.
6. Inspect the task and primary checkouts with `git status --porcelain=v1 --untracked-files=all --ignore-submodules=none`. Stop on staged, unstaged, untracked, or submodule changes, conflicts, or an active Git operation. Before worktree removal, repeat status with `--ignored`. Stop if removal can discard ignored files, nested repositories, or submodule data. Do not remove locked or shared worktrees. Stop if another process can still write to the task checkout.

## Return to the default branch

1. Inspect the fetch mapping before fetching. Stop if it can overwrite local branches or another remote's refs. Fetch the verified base remote with `--no-prune --no-prune-tags`. Make sure the fetch updates the expected remote-tracking ref. Stop if the local default branch tracks a different upstream. If the local branch or its upstream is missing, establish tracking only when the mapping is clear.
2. For a task branch, use `git merge-base --is-ancestor` to prove that the GitHub merge commit is reachable from the fetched tip. Stop if this test fails. After a squash or rebase merge, the feature tip itself need not be reachable. Require both the exact PR head match and the merge commit in the default branch history.
3. Make sure the local default branch can fast-forward to the fetched tip. Stop if it is ahead, diverged, or checked out outside the primary checkout. If the primary checkout is on an unrelated branch, stop and report that checkout as a blocker.
4. If the task uses a linked worktree, move the session to the primary checkout when the harness supports it. In OpenCode, use `session.move` and wait until the next tool call to verify the new location. Otherwise, run the remaining Git commands from the primary checkout. If the harness still depends on the task directory, leave that worktree in place and report the blocker.
5. Switch to the default branch in the primary checkout with `--no-overwrite-ignore`. Skip switching if it is already checked out. If the tips differ, use `git merge --ff-only --no-autostash --no-overwrite-ignore` against the fetched default tip. Stop if HEAD does not equal the fetched tip or the checkout is not clean.

## Clean up the task

1. Recheck the recorded branch tip, merge evidence, and worktree ownership and status before removal. Stop on any change or uncertainty. From the primary checkout, remove only the recorded worktree with non-forced `git worktree remove` or its non-forced harness equivalent. If removal fails or is blocked, leave the branch in place.
2. Make sure no worktree has the feature branch checked out. If the tip is reachable from the updated default branch, use `git branch -d -- <feature>`. If Git refuses, report the reason and stop. If the tip is not reachable because of a squash or rebase merge, use `git update-ref -d refs/heads/<feature> <verified-head-sha>`. This deletes only the verified ref and fails if the tip changed. Use it only after the checks above and when no concurrent checkout can claim the branch. Do not use it to bypass a refusal for another reason.
3. Preview stale metadata with `git worktree prune --dry-run --verbose` and keep the default expiration. Prune only if every previewed entry belongs to the completed task and is safe to remove. Missing paths can belong to offline worktrees. If any previewed entry is unrelated or uncertain, skip pruning and report why.
4. Preview stale tracking refs with `git remote prune --dry-run <remote>` for the verified base remote. Prune only if the fetch mapping and preview affect only that remote's tracking namespace. Skip pruning if it can affect tags, local branches, or another remote's refs. Never push a deletion.

## Reconcile Dispatch

1. After verifying the merge, use the existing Dispatch workflow for the task. If there is no Dispatch task or the linked issue is unclear, do not guess or change Dispatch state.
2. Check the linked issue's current state on GitHub before unclaiming. If the issue is closed, skip only the unclaim. Continue workspace cleanup and any other applicable Dispatch steps.
3. If the merged PR is partial and the issue remains open, verify that the claim belongs to the interactive agent. Release only that claim with `unclaim_issue`. Do not close the issue or mark it done. If you cannot verify the issue state or claim owner, leave the claim alone and report why.

## Report readiness

From the primary checkout, make sure the default branch is checked out and HEAD equals its freshly fetched upstream SHA. Make sure the working tree is clean. Verify any removals against local refs and the worktree list. Report the merged PR URL, full baseline SHA, removed branch and worktree, and remaining blockers or skipped cleanup. If already at the clean baseline, report success without claiming a PR or removal. If a step fails after a change, report what completed and what remains. Do not guess which branch to delete on a later run.

Never reset, stash, clean, force-switch, force-remove a worktree, or modify remote branches to finish this workflow.
