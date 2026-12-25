# Troubleshooting

Real failure modes from the CHANGELOG, `scripts/HASHOUT_LOG.md`, `BUILD_NOTES.md` and the scripts' own messages, each with its fix.

## "agents/manifest.json does not follow the schema; its counts are left out"

The spec build warns when an app's manifest at its release tag fails `scripts/manifest.py`'s check. The app still appears in `family.json`, without its `manifest` counts. The fix is always in the app's repository (its `agents sync` writer), followed by a release of that app, because the build reads the manifest at the release tag. Check a manifest locally with `python3 -I scripts/manifest.py check <app>/agents/manifest.json --app <registry name>`.

A warning names every problem found. The check on each app's main branch refused these nine apps at 0.6.0:

| Warning | What the check found | Fix in the app |
| --- | --- | --- |
| formCAD: app is 'formcad', the registry name is 'formCAD'; `mcp.all_tools`, `mcp.confined` and `dock.name` are not manifest fields; `mcp.approval_gated` is missing | `app` must equal the registry name exactly, case included; `mcp` and `dock` take only their own fields | write `"app": "formCAD"`, drop the three fields, add `approval_gated` |
| formcraft, formmorpheus: manifest.extensions is missing | every top-level key is required; `extensions` may be `null` but must be there | write `"extensions": null` (or the host API) |
| formNET: `skills_mirror` and `skills_root` are not manifest fields; `dock` and `extensions` are missing | no top-level key outside the seven (plus `platforms`) is allowed | drop the two fields, add `dock` and `extensions` |
| formpromo: manifest.clients is not a manifest field; `dock` and `extensions` are missing | the same | drop `clients`, add `dock` and `extensions` |
| formsocial, formREC: manifest.app_version is not a manifest field | the same | drop `app_version` |
| formslot: `mcp.own_store`, `mcp.protocols` and `mcp.titles` are not manifest fields | `mcp` takes only `tools`, `read_only`, `approval_gated`, `transports` and optional `dispatch` and `launch` | drop the three fields |
| formsurface: mcp.gate is not a manifest field | the same | drop `gate`, list gated tools in `approval_gated` |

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
