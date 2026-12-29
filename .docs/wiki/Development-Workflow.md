# Development workflow

Read `CLAUDE.md`, `README.md`, `docs/SPEC.md`, `docs/TARGETS.md` and `scripts/HASHOUT_LOG.md` (newest entries first) before changing a workflow or a script. `BUILD_NOTES.md` records what was run for each release and what was not.

## Conventions

1. **Surgical edits.** Hand-made, one region per change; no sed, scripts or patches on tracked files.
2. **No comments in code.** The reasons live in `scripts/HASHOUT_LOG.md`, entry by file and symbol.
3. **Text.** No emoji; no em dash in Markdown.
4. **Standard-library Python only**, scripts run as `python3 -I`.
5. **Workflows:** every third-party action pinned to a full commit SHA with its version as a trailing comment; least permissions at the top, widened per job; no `${{ }}` inside a `run:` script (values go through `env:`); every job that publishes or proposes guarded by the repository name and `main`.
6. **Privacy:** nothing from a private repository in any output.
7. **Versions** with dots, bumped together.
8. **Commits** by `nodemode-ai <mackin@nodemode.ai>`, with no co-author or attribution trailer; the commits formadaptor proposes in targets use the same identity.

## What CI checks

`.github/workflows/self-check.yml` on every push to main, every pull request and by hand:

| Job | What it checks |
| --- | --- |
| `test` | `python3 -m pytest tests` (127 tests in 6 files) |
| `lint` | actionlint (pinned and hash-checked) on the workflows, `py_compile` of the scripts, `registry.py ids --check` against formcompiler's `main`, `propose.py matrix` (the targets file loads), no em dash in tracked Markdown and no emoji in tracked text |

`.github/workflows/spec.yml` is the production pipeline (see [[Pipeline]]). There is no wiki workflow: `tests/test_workflows.py` allows only these two, so the wiki is published by hand (see [[Home]], Editing this wiki).

## Changing it safely

- **A new registry entry in formcompiler:** add its row to `spec/ids.json` and run `python3 -I scripts/registry.py ids --compiler ../formcompiler --check`. Until it is paired, the spec build stops.
- **A new spec field:** additive and optional in `spec/family.schema.json`, documented in `docs/SPEC.md` with its source; do not bump `format_version`.
- **A workflow change:** run actionlint locally, keep SHAs pinned, keep `env:` for values.
- **A new target:** see [[Targets]]; start it disabled.
- **The advisory check** only reports; never make it fail a run.

## Releases

formadaptor is not an app: formcompiler does not build it, there are no binaries and no download. A release is a version bump on main:

1. The last commit of the branch is `chore(release): x.y.z`. The last one (`chore(release): 0.5.1`) changed `VERSION`, `CHANGELOG.md` (a `## vX.Y.Z · date` section), `README.md` (the version line), `scripts/HASHOUT_LOG.md` (the current build version line) and `tests/test_workflows.py`. The version sites checked by the tests are listed in `tests/conftest.py`.
2. `fpush` signs the commits, opens the pull request and merges it with a merge commit (never squash).
3. Nothing else: the next `spec` run on main uses the new scripts. formcompiler's `adaptor.yml` checks out this repository's `main`.

The branch model is in `.docs/BRANCHING.md`.
