# Troubleshooting

Real failure modes from the CHANGELOG, `scripts/HASHOUT_LOG.md`, `BUILD_NOTES.md` and the scripts' own messages, each with its fix.

## "agents/manifest.json does not follow the schema; its counts are left out"

The spec build warns when an app's manifest at its release tag fails `scripts/manifest.py`'s check. The app still appears in `family.json`, without its `manifest` counts. The fix is always in the app's repository (its `agents sync` writer), followed by a release of that app, because the build reads the manifest at the release tag. Check a manifest locally with `python3 -I scripts/manifest.py check <app>/agents/manifest.json --app <registry name>`.

The latest build the owner reported warned for eight apps:

| Warning | What the check found | Fix in the app |
| --- | --- | --- |
| formCAD v0.68.0: app is 'formcad', the registry name is 'formCAD' | `app` must equal the registry name exactly, case included | write `"app": "formCAD"` |
| formcraft v0.14.1, formmorpheus v0.87.0: manifest.extensions is missing | every top-level key is required; `extensions` may be `null` but must be there | write `"extensions": null` (or the host API) |
| formNET v0.13.0: manifest.skills_mirror is not a manifest field | no top-level key outside the seven (plus `platforms`) is allowed | drop `skills_mirror` |
| formpromo v2.14.1: manifest.clients is not a manifest field | the same | drop `clients` |
| formsocial v0.9.1: manifest.app_version is not a manifest field | the same | drop `app_version` |
| formslot v0.20.0: mcp.own_store is not a manifest field | `mcp` takes only `tools`, `read_only`, `approval_gated`, `transports` and optional `dispatch` and `launch` | drop `own_store` |
| formsurface v0.72.1: mcp.gate is not a manifest field | the same | drop `gate`, list gated tools in `approval_gated` |

## Other failures

| Symptom | Cause | Fix |
| --- | --- | --- |
| the spec build stops with "spec/ids.json is not in step with the registry" | formcompiler registered an app that `spec/ids.json` does not pair (it happened at v0.2.2, v0.2.3, v0.4.0 to v0.4.3, v0.5.0) | add the row; run `python3 -I scripts/registry.py ids --compiler ../formcompiler --check`; merge right after formcompiler |
| a target gets a pull request on every compiler release that changes nothing it shows | its generator copies `source.registry_version`, `generated` or `content_sha256` | fix the generator; the run's summary warns and names the target |
| a run fails naming a target's spec copy | the generator changed its output but left its kept copy different from the spec given | fix the generator to rewrite its copy byte for byte when its output changes |
| a target's job is a skip with one line | the target is disabled, unreachable, or formcompiler's release App is not installed there | install the App (`docs/OWNER_SETUP.md` step 4) and enable the target |
| `apply` pushes nothing | the target's `main` moved since the plan | nothing to do; the next run proposes again |
| no new pull request while one is open | `plan` writes no plan when its branch is already the head of an open pull request (v0.3.1) | merge or close the open one |
| `app_checkouts` refused | the folder beside the target already holds something | start from a clean runner or remove the folder |
| CI `lint` fails at `ids --check` | formcompiler's `main` has an entry `spec/ids.json` lacks | as above |
| CI `lint` fails on markdown | an em dash or an emoji in a tracked file | replace it |

## Related

[[Pipeline]] · [[Data-Formats]] · [[Targets]]
