# Troubleshooting

Real failure modes from the CHANGELOG, `scripts/HASHOUT_LOG.md`, `BUILD_NOTES.md` and the scripts' own messages, each with its fix.

## "agents/manifest.json does not follow the schema"

The spec build warns when an app's manifest at its release tag fails `scripts/manifest.py`'s check, and names every problem in one line. The warning ends in one of two ways:

- "what is right in it is used": the counts and platform facts are in `family.json`, less the parts the warning names.
- "its counts are left out": a wrong type, another `format` or `version`, or another app's manifest. The app still appears in `family.json`, without its `manifest` counts and with default platform facts.

To clear a warning, change the app's `agents sync` writer and release the app, because the build reads the manifest at the release tag. Check a manifest locally with `python3 -I scripts/manifest.py check <app>/agents/manifest.json --app <registry name>`.

Nine apps' main branches draw the first kind of warning at 0.6.1:

| App | What the check finds | What the spec lacks until the app writes it | Fix in the app |
| --- | --- | --- | --- |
| formCAD | app is 'formcad', the registry name is 'formCAD'; `mcp.all_tools`, `mcp.confined` and `dock.name` are not manifest fields; `mcp.approval_gated` is missing; 27 names in `mcp.read_only` are not in `mcp.tools` | the approval count; `read_only` counts only listed tools | write `"app": "formCAD"`, drop the three fields, add `approval_gated`, list in `read_only` only names from `tools` |
| formcraft | `extensions` is missing; `mcp.window_tools` is not a manifest field; `mcp.approval_gated` names `command_run`, which is not in `mcp.tools` | the extension host fact | write `"extensions": null` (or the host API), drop `window_tools`, list or drop `command_run` |
| formmorpheus | `extensions` and `dock.positions` are missing; `mcp.asks_first`, `mcp.commands`, `mcp.versions` and `dock.contract` are not manifest fields | the extension host fact and the dock positions | add the two, drop the four |
| formNET | `skills_root`, `skills_mirror`, `mcp.command`, `mcp.count`, `mcp.legacy_protocols`, `mcp.protocol`, `mcp.writes_confined`, and `folder`, `description` and `files` on a skill are not manifest fields; `dock` and `extensions` are missing | the dock counts and the extension host fact | drop the fields, add `dock` and `extensions` |
| formpromo | `clients` is not a manifest field; `dock` and `extensions` are missing | the same | drop `clients`, add `dock` and `extensions` |
| formsocial, formREC (registry name `formrec`) | `app_version` is not a manifest field | nothing | drop `app_version` |
| formslot | `mcp.own_store`, `mcp.protocols` and `mcp.titles` are not manifest fields | nothing | drop the three fields |
| formsurface | `mcp.gate` is not a manifest field | nothing | drop `gate` |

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
| "scores.json answered 404; none is looked at", or "score.svg answered 404" for one app | the website does not serve the scores, or this app, yet | release the website; the next run goes on by itself |
| a README is named with a warning and skipped | it has no safe place for the section; the warning says why | mend that README on its `main` (docs/TARGETS.md, "The apps' READMEs") |
| an app's README pull request was closed by mistake | a closed one is not opened again | reopen it on GitHub |
| `adaptor` stops with "unrecognized arguments: --target" | formcompiler was merged before formadaptor | merge formadaptor and run it again |
| CI `lint` fails at `ids --check` | formcompiler's `main` has an entry `spec/ids.json` lacks | as above |
| CI `lint` fails on markdown | an em dash or an emoji in a tracked file | replace it |

## Related

[[Pipeline]] · [[Data-Formats]] · [[Targets]]
