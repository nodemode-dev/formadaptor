# Changelog

## v0.7.0 · 2026-12-29

- Each app's README gets a FormBench section with a picture of the app's current scores and a link to the full comparison. The website keeps the picture up to date, so the section is added once and needs no change when scores move.
- The section arrives as one pull request per app, eight apps a run. Nothing outside the section's two markers changes, a README without a safe place for it is skipped with the reason, and a pull request you close is not opened again.
- Nothing is proposed until the website serves the scores and both pictures, light and dark, for that app.
- `scripts/fscores.zsh` does the same from your own computer: it shows where each app stands, opens the pull requests in your name, and merges those whose checks passed and that add nothing but the section.
- `propose.py matrix --target` takes one target, `readme` for the next READMEs, or `readme-<app>` for one app. Without it, nothing changes.
- 127 tests in 6 files.

## v0.6.1 · 2026-12-25

- A proposal's title and change list now compare the spec with the target's own copy, so an app that would leave is named. The run stops instead when `spec/ids.json` still has that app and the spec's registry is no newer than the copy's.
- `family.json` lists the apps the registry holds switched off in `disabled`, so one switched off without a new registry version leaves a target at the next run instead of stopping it.
- A GitHub rate limit, or a refused manifest or `form-app.json` request, stops the build instead of marking an app private or without agents.
- An app has an Android build only when its release holds the APK.
- A proposal closed without a merge is not opened again.
- FormPortal's site path is `formportal`.
- A manifest with a small fault (a field too many, a missing section, another letter case in the app name) still gives its counts and platform facts, less the faulty part, and one warning names every problem. A wrong type, another format or version, or another app's manifest is still refused. A count the manifest does not give is left out, and `spec/family.schema.json` no longer requires it.
- The setup pages match what has run.
- 82 tests in 5 files.

## v0.6.0 · 2026-12-21

- `docs/SPEC.md` publishes the MCP launch contract: one command, `<program> run mcp`, starts any Form app's MCP server, with the seven points every app keeps. The wording is the same as in formcompiler's `docs/REGISTRY.md`.
- `spec/agent-manifest.schema.json` now has the optional `mcp.launch`, which the checker has accepted since 0.5.2, and names `["run", "mcp"]` as the family's args. A manifest without it, or with an older spelling, stays valid.
- 82 tests in 5 files.

## v0.5.2 · 2026-12-20

- An app's `agents/manifest.json` may carry `mcp.launch`, the program an installed copy runs to serve its MCP tools (`{"binary": "formcut-engine", "args": ["--mcp"]}`), with the rules of formcompiler's `agents.mcp_launch`. formcompiler 0.36.1 puts it into the release's `form-app.json` when its registry names no program, so FormPortal and FormMCP can start the app's tools (nodemode-dev/formcut#75). Optional: a manifest without it stays valid.
- `spec/ids.json` gives FormDeck its own name: catalogue and site id `formdeck`, not the old `formslide`, matching formcompiler 0.35.3's registry and formai.studio/formdeck. The spec's FormDeck entry now has the id `formdeck`.
- 82 tests in 5 files.

## v0.5.1 · 2026-12-15

- Each public app's `android` block in `family.json` carries `package`, the Android application id: the registry's `catalog.identifier`, which every APK uses as its `applicationId`. formMCP reads it to find each app's engine on a device. It is written whether or not the release has an Android build, and is optional in the schema, so a 0.5.0 spec still validates.
- 82 tests in 5 files.

## v0.5.0 · 2026-12-14

- `spec/ids.json` gains FormAnything (`nodemode-dev/formanything`, catalogue and site id `formanything`), FormLingo (`nodemode-dev/formlingo`, `formlingo`) and FormMark (`nodemode-dev/formmark`, `formmark`), registered in formcompiler 0.34.8. The file now pairs all 48 registry entries.
- Each public app in `family.json` says what it offers per platform: `android` (whether the release has an Android build, the APK's name, API 34 and up, its form factors), `mcp` (whether it has a server, the command that starts it, its transport, how it runs on Android), `skills` (folder, and Android), `providers` (the language model presets and a custom entry), `assistant`, `menus`, `formslot`, and the agent dock's entries in `agents.desktop` and `agents.android`.
- Android counts only when the registry has the app's `android` extra and the release tag has `android/build.gradle.kts`; Android values are empty or `none` otherwise.
- An app can state these facts in a new optional `platforms` block of its `agents/manifest.json`; `scripts/manifest.py check` and the manifest schema accept and check it. Where an app says nothing, the suite's defaults are written.
- The new fields are optional in both schemas and `format_version` stays 1, so formMCP, formskills, form.ext and formai-templates keep reading the spec as before.
- The targets are unchanged: formai-templates stays on, the organisation profile stays off.
- 82 tests in 5 files.

## v0.4.3 · 2026-12-09

- `spec/ids.json` gains FormAvatar (`nodemode-dev/formavatar`, catalogue and site id `formavatar`) and FormSocial (`nodemode-dev/formsocial`, catalogue and site id `formsocial`), registered by formcompiler 0.33.1 for the launch of 9 December. The file now pairs all 45 registry entries.
- 82 tests in 5 files.

## v0.4.2 · 2026-12-05

- `spec/ids.json` gains FormChem (`nodemode-dev/formchem`, catalogue and site id `formchem`) and FormShot (`nodemode-dev/formshot`, catalogue and site id `formshot`), registered by formcompiler 0.29.0. The file now pairs all 43 registry entries.
- 82 tests in 5 files.

## v0.4.1 · 2026-12-05

- `spec/ids.json` gains FormDepth (`nodemode-dev/formdepth`, catalogue and site id `formdepth`) and FormBlocks (`nodemode-dev/formblocks`, catalogue and site id `formblocks`). formcompiler 0.27.0 registers FormDepth and 0.28.0 FormBlocks, and the spec build stops with "spec/ids.json is not in step with the registry" until both are paired. The file now pairs all 41 registry entries.
- 82 tests in 5 files.

## v0.4.0 · 2026-12-02

- `spec/ids.json` gains FormCite (`nodemode-dev/formcite`, catalogue and site id `formcite`) and FormLedger (`nodemode-dev/formledger`, catalogue and site id `formledger`). formcompiler 0.26.0 registers both, and the spec build stopped with "spec/ids.json is not in step with the registry" until they were paired. The file now pairs all 39 registry entries.
- The spec build runs every 12 hours instead of every hour: `hourly.yml` is now `spec.yml`, named `spec`, at `33 */12 * * *` (00:33 and 12:33 UTC), and can still be run by hand (Actions, spec, Run workflow). formcompiler's `adaptor.yml` follows 15 minutes later in its own pull request, and formai-github.zsh 1.9.0 adds `fadaptor`, which runs both by hand.
- 82 tests in 5 files.

## v0.3.1 · 2026-11-25

- `plan` writes no plan when its branch is already the head of an open pull request in the target, so formcompiler's `adaptor.yml` starts no `propose` job, and asks for no approval, while a proposal waits for a merge.
- `apply` does not push a branch the target already has, and goes straight to opening the pull request. A run that was refused the pull request no longer blocks the next one.
- The token reaches git through its environment and is in no argument list.
- docs/OWNER_SETUP.md step 4 says what the fine-grained token needs when formcompiler's `release` environment holds it instead of the App.
- 82 tests in 5 files.

## v0.3.0 · 2026-11-26

- formadaptor holds no secret. Proposing moves to formcompiler's `adaptor.yml`, with formcompiler's release App from its `release` environment; hourly.yml now builds and publishes the spec only, and propose.yml is gone.
- `scripts/propose.py plan` runs a target's generator as `run` does, needs no token, and writes `proposal.json` (format `formadaptor-plan`, version 1) with a byte copy of each changed file and its sha256; nothing to propose writes nothing. `changed --plans DIR` lists the enabled targets with a plan, as `matrix` does, and skips a malformed one with a warning. `apply` needs the token, runs no target code, re-checks every planned file (paths against the target's files, sha256, no link, repository, branch, base commit and change hash), and opens the pull request as `run` did; when the target's `main` has moved since the plan it pushes nothing and the next run proposes again.
- docs/OWNER_SETUP.md steps 3 and 4: no App and no secret here; formcompiler's release App needs "Pull requests: read and write" beside Contents and an installation on each target.
- 82 tests in 5 files.

## v0.2.3 · 2026-11-25

- `spec/ids.json` gains FormCraft (`nodemode-dev/formcraft`, catalogue and site id `formcraft`) and FormRig (`nodemode-dev/formrig`, catalogue and site id `formrig`), rows 36 and 37. formcompiler's `main` registers both, and `ids --check` compares every registry entry, so the `lint` job failed on the two names and the hourly build would have stopped on them. The file now pairs all 37 registry entries.

## v0.2.2 · 2026-11-22

- `spec/ids.json` gains FormSubstrate (`nodemode-dev/formsubstrate`, catalogue and site id `formsubstrate`) and FormSlot (`nodemode-dev/formslot`, catalogue and site id `formslot`), rows 34 and 35. formcompiler 0.22.0 registers both, switched off, and `ids --check` compares every registry entry, so the hourly build would stop without them. Neither enters `family.json` while it is switched off. Merge formcompiler 0.22.0 first and this right after.

## v0.2.1 · 2026-11-22

- `spec/ids.json` gains FormMorpheus (`nodemode-dev/formmorpheus`, catalogue and site id `formmorpheus`), private until released, as the 33rd row. Its registry entry is on formcompiler's branch `feat/register-morpheus-publisher`: merge that first and this right after, since the build stops while the two disagree. FormPublisher's row already matched.
- SubForm, now FormSubstrate, was named nowhere in this repository and has no registry entry yet, so nothing was renamed; its row joins when the registry has it.

## v0.2.0 · 2026-11-21

- formai-templates is a target. It gathers every public app's templates and demos for FormPortal's optional download, with its own `scripts/collect.py --apps-root ../formai-templates-apps`; its files are `apps/`, `index.json` and the kept copy `scripts/family.spec.json`. After an app publishes a release, the next run proposes that app's new or changed templates and demos there.
- A target may declare `app_checkouts`, one new folder beside its checkout (`../<folder>`). `scripts/propose.py checkouts` fills it before the generator runs: a shallow clone of each app the spec lists as public with a release, at `release.tag`, over https with no token and hooks off; nothing in them is run, a private app is never fetched, and a folder that already holds anything is refused.
- propose.yml: a target that cannot be reached (not created yet, no `main`, or the App not installed on it) is a skip with one line in the summary, and the other targets go on. The app checkouts step runs before the generator; the job's limit is 30 minutes.
- A proposal is still one commit pushed with git, so media files (up to 50 MB each in formai-templates) and many files at once need nothing new. The pull request body names at most 50 changed files, the kept copy first.
- docs/OWNER_SETUP.md step 11: create `nodemode-dev/formai-templates`, push its `main`, add it to the App's installation. No new secret.
- 87 tests in 5 files.

## v0.1.0 · 2026-11-19

- The first build. `scripts/spec.py` builds `family.json` (format `formai-family`, version 1) from formcompiler's registry, each repository's visibility on GitHub and each public app's newest stable, non-yanked release, with counts from the app's `agents/manifest.json` when it has one. A private app appears only as its id with `public: false`.
- `spec/ids.json` ties each registry entry to its repository, catalogue id and site id; `spec/family.schema.json` and `spec/agent-manifest.schema.json` describe the spec and the manifest the apps will write. docs/SPEC.md names where each field comes from; `state` is the registry's `catalog.state` and nothing else.
- `scripts/propose.py` runs each target's own generator with `--family` and `--check`, and opens one pull request from `bot/formadaptor-<hash>` when the target's files differ, closing older ones as superseded. Each target keeps a copy of the spec its files were generated from (`spec_copy` in targets.json), rewritten only when its output changes: a run that changes only the copy proposes nothing, and a run that changes the output without refreshing the copy is refused. A target's output changes only when something that target shows changes: the contract does not let a generator record the registry version (nor the spec's build time or hash), because a compiler release that changes nothing a target shows would otherwise open a pull request in every target. When a target's output differs although its kept copy and the new spec hold the same public app data, the run summary warns, naming the target; the proposal is not held back. formMCP, formskills and form.ext are targets; the profile target (.github) is listed and off until the page's listing rule is chosen and its generator writes its copy. A disabled target is a skip, never a failure. formtray is not a target: its app list is the owner's dated release schedule, kept by hand.
- The agent manifest has one optional field, `mcp.dispatch`, for an app that puts many commands behind one tool (formlit's `run_command`, formdesign's `use_tool`): a list of `{tool, reaches}`. The spec carries it in `manifest.mcp` only when an app's manifest has it; manifests and specs without it are unchanged.
- `scripts/advisory.py` compares each public app's `agents/manifest.json` and skill folders on `main` with its released tag and reports the differences in the hourly summary, without failing the run or proposing anything.
- Workflows: `hourly` at minute 33 builds and publishes the spec on the `spec` branch when it changed, runs the advisory check in a step that cannot fail, and starts `propose`; `propose` mints an App token per target repository; `self-check` runs the tests, actionlint, the id check and the text scan.
- 81 tests in 5 files.
