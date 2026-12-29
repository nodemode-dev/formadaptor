# formadaptor

formadaptor keeps every repository that lists the Form apps in step with one family spec. It reads formcompiler's registry, asks GitHub which app repositories are public and which release each public app last published, and writes `family.json`, published on this repository's `spec` branch. formcompiler's `adaptor.yml` then runs each target repository's own generator against that file and opens a pull request in the target when its committed files differ. The targets are formMCP, formskills, form.ext and formai-templates (the organisation profile is listed and off). formadaptor holds no secret, never pushes to `main` anywhere, never writes a target's file itself (except the FormBench section of the apps' READMEs) and never runs app code. It is a set of standard-library Python scripts and two JSON schemas; there is no app, no user interface and no Android build.

**Current version:** v0.6.1 (from `VERSION`) · **Stack:** Python 3 standard library (scripts run as `python3 -I`), JSON Schema draft 2020-12, GitHub Actions · **Platforms:** runs on GitHub Actions (ubuntu-24.04) and on any machine with Python 3 and a formcompiler checkout; no desktop, Android or web build

## Status at a glance

| Area | State |
| --- | --- |
| Spec build (`scripts/spec.py`) and publish to the `spec` branch | In use, every 12 hours |
| Targets formMCP, formskills, form.ext, formai-templates | Enabled |
| Target `profile` (nodemode-dev/.github) | **Off** until the owner chooses the page's listing rule |
| Platform fields (v0.5.0) and `android.package` (v0.5.1) | In use; optional in the schema |
| Advisory check (`scripts/advisory.py`) | Reports only; never fails a run |
| Agent manifests of the apps | In the latest spec build the owner reported, eight apps' manifests at their release tags did not follow the schema, so their counts were left out (see [[Troubleshooting]]) |
| FormBench section in the apps' READMEs (`scripts/readmes.py`) | Enabled; starts once formai.tools serves the scores |
| Tests | 127 tests in 6 files; actionlint in CI |
| Spec build against GitHub itself | Not run in the build sandbox (BUILD_NOTES); runs in the `spec` workflow |

## Where to go

- How the pipeline runs, stage by stage: [[Pipeline]]
- `family.json`, the agent manifest, `targets.json` and `spec/ids.json`: [[Data-Formats]]
- Every script and its commands: [[Scripts]]
- How targets and other repos use the spec: [[Targets]]
- Conventions, CI, releases and changing it safely: [[Development-Workflow]]
- Something broke: [[Troubleshooting]]

The full contracts are in the repository: `docs/SPEC.md` (the spec and the agent manifest), `docs/TARGETS.md` (the generator contract) and `docs/OWNER_SETUP.md` (what the owner sets up).

## Editing this wiki

The source of truth is the `.docs/wiki/` folder in this repository. Edit pages there on a `docs/*` branch and merge through a pull request. Nothing publishes the wiki automatically: this repository's workflow policy (`tests/test_workflows.py`) allows only `self-check.yml` and `spec.yml`, with read-only permissions at the top, so there is no wiki workflow. After a merge to main, the owner publishes by hand: clone `https://github.com/nodemode-dev/formadaptor.wiki.git`, copy `.docs/wiki/` over it (`rsync -a --delete --exclude .git .docs/wiki/ <wiki clone>/`), commit as `docs(wiki): sync from <short sha>` and push. Direct edits in the GitHub wiki UI are overwritten by the next publish, so keep every change in the repository. The GitHub wiki must have one page created by hand once before the first publish, or the clone fails.

Formatting rule for every page: no emoji, no em dash (use the interpunct `·`, a comma, a colon or parentheses), real paths rather than abstract descriptions, versions written `v1.2.3` with dots.
