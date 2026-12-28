# Data formats

formadaptor reads two files of its own (`spec/ids.json`, `targets.json`), reads each app's `agents/manifest.json` and release `form-app.json`, and writes one: `family.json`. The full field tables are in `docs/SPEC.md` and `docs/TARGETS.md`; this page is the map.

## Layout

| Path | What it is |
| --- | --- |
| `spec/family.schema.json` | the schema of `family.json` (format `formai-family`, `format_version` 1) |
| `spec/agent-manifest.schema.json` | the schema of each app's `agents/manifest.json` (format `form-agent-manifest`, version 1) |
| `spec/ids.json` | pairs every formcompiler registry entry with its repository name and its site id on formai.studio (48 entries at v0.5.0) |
| `targets.json` | the targets (format `formadaptor-targets`, `format_version` 1) |
| `tests/fixtures/manifest.formvis.json` | a sample manifest used by the tests |

## family.json

Published on the `spec` branch of this repository (raw at raw.githubusercontent.com, `nodemode-dev/formadaptor/spec/family.json`) only when its content changed.

- **Top level:** `format`, `format_version`, `generated` (build time, never copy it), `source` (`repository` and `registry_version`, never copy the version), `content_sha256` (of the document without `generated` and itself), `disabled` (from 0.6.1, the ids the registry holds switched off; left out when there is none), `apps` sorted by `id`.
- **A private app:** `{"id": "<catalogue id>", "public": false}` and nothing else.
- **A public app:** `id`, `public`, `app` (registry name), `repo`, `repository`, `site`, `name`, `kind`, `summary`, `licence`, `state` (the registry's `catalog.state`, copied), `launcher`, `agents` (`mcp`, `skills`, `desktop`, `android`), `release` (version, tag, published, url, skills; or `null`), `manifest` (counts, left out when the manifest is missing or refused; a part it does not give is left out too).
- **Platform fields (v0.5.0, optional):** `android` (`available`, `apk`, `package` from v0.5.1, `min_sdk`, `form_factors`), `mcp` (`available`, `command`, `transport`, `android`), `skills`, `providers`, `assistant`, `menus`, `formslot`. Each comes from the registry's `android` extra, the release's APK file, the release's `form-app.json` or the manifest's `platforms` block, with the suite's default where those say nothing.

## The agent manifest

Each app writes `agents/manifest.json` with its own `agents sync`. Required keys, and no others: `format`, `version`, `app` (the registry name, exactly), `mcp` (or `null`: `tools`, `read_only`, `approval_gated`, `transports`), `skills` (name and sub-skills each), `dock` (`present`, `positions`, `tabs`), `extensions` (`host_api` or `null`). Optional: `mcp.dispatch` (tools that reach many commands, with `reaches`), `mcp.launch` (the program an installed copy runs to serve its tools, with `["run", "mcp"]`; the rules are "The MCP launch contract" in `docs/SPEC.md`) and `platforms` (`android`, `desktop`, `providers`, `assistant`, `menus`). The spec carries counts, not the lists. Check one with `python3 -I scripts/manifest.py check agents/manifest.json --app <registry name>`.

## targets.json

Each target: `name`, `repository`, `enabled`, `command` (the generator as an argument list), `files` (paths it may change; a trailing `/` allows a folder), `spec_copy` (its kept copy of the spec, also in `files`), optional `app_checkouts` (a sibling folder for clones of the public apps), `branch_prefix` (`bot/formadaptor-`).

## Rules for changing a format

1. A new field in `family.json` or the manifest is additive and optional in its schema, so readers of an older spec keep working.
2. `format_version` changes only when a field is removed or changes meaning.
3. A new registry entry in formcompiler needs a row in `spec/ids.json` in the same release window, checked with `python3 -I scripts/registry.py ids --compiler <formcompiler checkout> --check`.
4. Document every field in `docs/SPEC.md` with where it comes from.

## Related

[[Pipeline]] · [[Scripts]] · [[Targets]]
