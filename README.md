# Dotfiles

This is my attempt at dotfiles.

## Installation

```
chezmoi init git@github.com:joryirving/dotfiles.git
```

## Courier takeover

Chezmoi installs the shared workflow at `~/.agents/skills/courier-takeover/`.
From the target checkout, run `/courier 123` in OpenCode or Claude Code.
In Zed, select `/courier` in the Agent Panel and enter the number in the same message.
In Codex, select the skill with `/skills` or enter `$courier-takeover 123`.
If a client does not expose these commands, ask it to use `courier-takeover` with the number.

The workflow needs GitHub access, Dispatch MCP with a maintainer credential, and read access to the Courier cluster.
If a worker can still write, the skill asks before requesting a supported stop for that run.
If it cannot verify termination and ownership, it stops before changing the branch.
A Dispatch issue claim does not transfer a PR-fix assignment or prevent Courier from starting one.
If the deployed tools cannot rule out that race, the skill reports the missing control and stops.

## Wrap up a merged PR

From the task checkout, run `/wrapup` in OpenCode, Claude Code, or Zed.
In Codex, choose `wrapup` from `/skills` or enter `$wrapup`.
Chezmoi installs the shared skill at `~/.agents/skills/wrapup/`.
The skill checks GitHub and local Git state before it updates the default branch or removes task work.

## Sweep and merge pull requests

Run `/pr-merge-sweep` in OpenCode, Claude Code, or Zed with a repository or pull request selector.
In Codex, choose `pr-merge-sweep` from `/skills` or enter `$pr-merge-sweep`.
Chezmoi installs the shared skill at `~/.agents/skills/pr-merge-sweep/`.
The skill audits reviews and CI before it merges or updates a branch. GitHub enforces repository rules.
If a stale base is the only blocker, the sweep bypasses the rule when the intervening changes do not matter. Otherwise, it updates the branch and audits again.
It skips release cuts, such as `release-please` pull requests, and reports every action and bypass.
