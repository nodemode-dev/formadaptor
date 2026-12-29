# Scripts

Every script is standard-library Python 3, run as `python3 -I` from the repository root. Each reads GitHub through `scripts/github_api.py`, which uses `GH_TOKEN` when set; a run over public repositories needs none.

## Layout

| Script | Commands | What it does |
| --- | --- | --- |
| `scripts/spec.py` | `build`, `fetch`, `publish`, `title` | builds `family.json` from a formcompiler checkout and GitHub; fetches the published one from the `spec` branch; publishes; prints a pull request title for a change between two specs |
| `scripts/propose.py` | `matrix`, `run`, `checkouts`, `plan`, `changed`, `apply` | the targets as a workflow matrix; runs a target's generator (`--dry-run` to propose nothing); clones public apps at their tags for targets with `app_checkouts`; writes a plan without a token; lists targets with a plan; checks a plan and opens the pull request |
| `scripts/readmes.py` | `apps`, `write`, `pull`, `agrees` | the FormBench section of an app's README: which apps have scores, writing or checking the section, the pull request's branch and text, and whether a change is the section and nothing else |
| `scripts/fscores.zsh` | `--check`, app names, `--all`, `--merge` | the same by hand on the owner's computer, through `gh` and signed; fetches formadaptor's `main` when it does not stand in a checkout |
| `scripts/registry.py` | `ids`, `list` | reads formcompiler's registry; `ids --check` fails when `spec/ids.json` is not in step |
| `scripts/manifest.py` | `check`, `counts` | checks an app's `agents/manifest.json` against the schema (`--app` the registry name), or prints its counts |
| `scripts/advisory.py` | (options only) | reports where an app's `main` offers agents something its newest release does not |
| `scripts/facts.py` | (module) | the platform fields: the registry's `android` extra, the release's APK, the MCP command and transport |
| `scripts/releases.py` | (module) | the newest stable, non-yanked release and its `form-app.json` |
| `scripts/visibility.py` | (module) | whether a repository is public |
| `scripts/github_api.py` | (module) | the GitHub client |
| `scripts/HASHOUT_LOG.md` | | the decision log for every script and workflow, newest first |

## Common runs

```sh
python3 -I scripts/registry.py ids --compiler ../formcompiler --check
python3 -I scripts/spec.py build --compiler ../formcompiler --out family.json
python3 -I scripts/manifest.py check ../formvis/agents/manifest.json --app formvis
python3 -I scripts/propose.py run --target formmcp --checkout ../formMCP --family family.json --dry-run
python3 -I scripts/propose.py checkouts --target formai-templates --checkout ../formai-templates --family family.json
python3 -I scripts/propose.py plan --target formmcp --checkout ../formMCP --family family.json --out plans/plan-formmcp
python3 -I scripts/propose.py changed --plans plans
python3 -I scripts/propose.py matrix --target readme
python3 -I scripts/propose.py run --target readme-formcad --checkout ../formCAD --dry-run
python3 -I scripts/advisory.py --family family.json
```

`spec.py build` also takes `--previous` (the published spec) to report what changed. It cannot read app repositories from local folders: it always asks GitHub.

## Tests

`python3 -m pytest tests -q -p no:cacheprovider` (install `tests/requirements.txt` first). Six files: `tests/test_spec.py`, `tests/test_propose.py`, `tests/test_readmes.py`, `tests/test_sources.py`, `tests/test_advisory.py`, `tests/test_workflows.py`. Network calls are faked through the client's transport. `tests/test_workflows.py` also checks that the version sites agree (`tests/conftest.py` lists them).

## Related

[[Pipeline]] · [[Data-Formats]] · [[Development-Workflow]]
