# Branching model

The branch model for formadaptor. The repository has one owner and a co-owner and holds pipeline scripts, not an app, so the process is light: one protected branch, short-lived work branches, and every change lands through a pull request merged with a merge commit.

## The branches

```
main ────●──────────●──────────●──────── protected; the spec workflow and formcompiler's adaptor run from it
          \        /          /
           feat/[topic]-[x.y.z]          work branches, short-lived,
            fix/[topic]-[x.y.z]          deleted after merge

spec ─────────────────────────────────── family.json only, written by the spec workflow
```

| Branch | Role | Rules |
| --- | --- | --- |
| `main` | The scripts and workflows in use | Protected. Pull requests only, merged with a merge commit, never squashed or rebased. CI must pass. |
| `spec` | The published `family.json` | Written only by `scripts/spec.py publish` in the `spec` workflow. Never edit or push it by hand. |
| `feat/[topic]-[x.y.z]` | New capability | Branch from `main`, pull request back to `main`. |
| `fix/[topic]-[x.y.z]` | Bug fix | Branch from `main`, pull request back to `main`. |
| `docs/[topic]` | Documentation and wiki | Branch from `main`, pull request back to `main`. No version bump. |
| `chore/[topic]` | Tooling, CI | Branch from `main`, pull request back to `main`. |

In target repositories formadaptor's proposals use `bot/formadaptor-<hash>` branches; formadaptor never pushes to any `main`.

## Workflow

1. `git switch main && git pull`, then `git switch -c feat/[topic]-[x.y.z]`.
2. Commit in small steps in the family style (`type(scope): sentence`). Author and committer are `nodemode-ai <mackin@nodemode.ai>`, with no co-author or attribution trailer.
3. For a release, the last commit bumps the version sites: `chore(release): x.y.z`.
4. `fpush` signs the commits, pushes, opens the pull request into `main` and merges it with a merge commit when the checks pass.

## Versions and tags

Semver with dots, `v` then three integers (`v0.5.1`), never underscores or hyphens inside the version. formadaptor has no build and no binary release; a version is the state of `main` after its release commit. Any tag reads `vX.Y.Z` and sits on a `main` commit.

## GitHub protection settings

For `main`: require a pull request, require the `self-check` jobs, allow merge commits only, block force pushes and deletions. Actions may not create or approve pull requests in this repository.
