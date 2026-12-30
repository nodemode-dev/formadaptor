# Pipeline

formadaptor's work is split between two repositories so that the job holding a credential never runs a target's code. formadaptor's own `spec` workflow builds and publishes the spec with the built-in read token only; formcompiler's `adaptor` workflow plans and applies proposals with formcompiler's release App.

## Layout

| Path | What lives there |
| --- | --- |
| `.github/workflows/spec.yml` | build, check and publish `family.json` (every 12 hours at minute 33, 00:33 and 12:33 UTC, or by hand) |
| `.github/workflows/self-check.yml` | tests and lint on every push and pull request |
| `scripts/spec.py` | `build`, `fetch`, `publish`, `title` |
| `scripts/propose.py` | `matrix`, `run`, `checkouts`, `plan`, `changed`, `apply` |
| `scripts/advisory.py` | reports where an app's `main` offers agents something its newest release does not |
| `scripts/readmes.py` | the FormBench section of the apps' READMEs |
| `targets.json` | the targets and their generators, and the settings for the READMEs |
| formcompiler's adaptor workflow (in the formcompiler repository, not here) | the plan and apply jobs (in formcompiler, every 12 hours at minute 48, 15 minutes after `spec`) |

## The stages

1. **Read the registry.** `spec.yml` checks out formcompiler's `main` beside this repository. `scripts/registry.py` loads every registry file under formcompiler's apps folder, and `spec/ids.json` must pair every registry entry (otherwise the build stops with "spec/ids.json is not in step with the registry").
2. **Fetch the published spec.** `spec.py fetch` reads the current `family.json` from the `spec` branch, so the build can tell what changed.
3. **Build.** `spec.py build` asks GitHub, for each enabled registry entry, whether the repository is public (`scripts/visibility.py`), its newest stable, non-yanked release (`scripts/releases.py`, less the versions in formcompiler's `yanked.json`), the release's `form-app.json`, `agents/manifest.json` at the release tag (`scripts/manifest.py`) and, for apps with the registry's `android` extra, whether the release holds an APK (`scripts/facts.py`). It writes `family.json` in the shape `spec/family.schema.json` describes (the build uses the standard library only and runs no schema validator; BUILD_NOTES records validating sample output with jsonschema by hand) and says whether its content changed (`content_sha256` ignores `generated`).
4. **Advise.** `advisory.py` compares each public app's `main` with its newest release and reports what agents would gain from a release. It is `continue-on-error` and never fails the run.
5. **Publish.** Only when the content changed, the `publish` job puts `family.json` on the `spec` branch (`spec.py publish`), with `contents: write` for that job only.
6. **Plan** (formcompiler's `adaptor.yml`, no secret). For each enabled target: fetch the spec and the previous one, check the target is reachable, clone public apps at their release tags when the target declares `app_checkouts` (`propose.py checkouts`), run the target's generator in a clean checkout of its `main` with a minimal environment, and write a plan (`propose.py plan`: `proposal.json` plus a byte copy of each changed file and its SHA-256). No plan is written when nothing changed, or when the branch is already the head of an open pull request.
7. **Apply** (formcompiler's `adaptor.yml`, release App token for one target at a time). `propose.py changed` lists the targets with a plan; `propose.py apply` re-checks every planned file (paths against the target's declared files, SHA-256, no links, repository, branch, base commit and change hash), pushes a `bot/formadaptor-<hash>` branch and opens the pull request. It runs no target code. If the target's `main` moved since the plan, it pushes nothing and the next run proposes again.

The apps' READMEs go through the same two stages as targets named `readme-<id>`. The first job (`propose.py matrix --target "$TARGET"`) picks the next few: it reads `scores.json` and the two pictures from formai.tools, and each README and its pull requests from GitHub, with the run's read-only token. A fault there costs only the READMEs of that run, never the other targets.

## Rules the pipeline keeps

- Nothing from a private repository appears in any output: a private app is `{"id", "public": false}` only.
- formadaptor copies each field from its source and decides none of them.
- A proposal is always the target's output and its kept spec copy together, never the copy alone.
- Every job that publishes or proposes checks that it runs in `nodemode-dev/formadaptor` (or formcompiler) on `main`.
- Values reach shell steps through `env:`, never through `${{ }}` inside `run:`.

## Related

[[Data-Formats]] · [[Scripts]] · [[Targets]]
