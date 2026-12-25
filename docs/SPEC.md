# The family spec and the agent manifest

## family.json

Published at `https://github.com/nodemode-dev/formadaptor/blob/spec/family.json` (raw: `https://raw.githubusercontent.com/nodemode-dev/formadaptor/spec/family.json`) by the `spec` workflow (every 12 hours at minute 33, 00:33 and 12:33 UTC, or by hand, or `fadaptor` in formai-github.zsh), only when its content changed. Schema: `spec/family.schema.json`.

| Field | Meaning |
| --- | --- |
| `format`, `format_version` | `formai-family`, `1`. |
| `generated` | When it was built. Not part of the content; never copy it. |
| `source` | `{"repository": "nodemode-dev/formcompiler", "registry_version": "<formcompiler VERSION>"}`. A consumer must not copy `registry_version` into a file it generates: the version moves with every compiler release, also one that changes nothing the consumer shows, and each copy would then drift for no visible reason. |
| `content_sha256` | SHA-256 of the document without `generated` and `content_sha256`, keys sorted, no whitespace. |
| `disabled` | From 0.6.1: the catalogue ids the registry holds switched off (`enabled: false`), sorted; left out when there is none. It lets a target's run remove such an app although the registry version did not move. |
| `apps` | Every enabled registry entry, sorted by `id`. |

An app whose repository is private is `{"id": "<catalogue id>", "public": false}` and nothing else. A public app has the fields below. "Registry" is formcompiler's `apps/<registry name>.json` at `main`; every other source is named. formadaptor copies each value as it finds it and decides none of them.

| Field | Meaning | Comes from |
| --- | --- | --- |
| `id` | The catalogue id (`formai` for FormPortal). | Registry `catalog.id`. |
| `public` | `true`. | GitHub: `GET /repos/nodemode-dev/<repo>` answers 200 with `"private": false`. |
| `app` | Registry name. | Registry `app`. |
| `repo` | Repository name. | formadaptor's `spec/ids.json` `repo` (checked against the registry's `repository` on every build). |
| `repository` | `nodemode-dev/<repo>`. | Registry `repository`. |
| `site` | Path on formai.studio. | formadaptor's `spec/ids.json` `site`. |
| `name`, `kind`, `summary`, `licence` | Display name, kind, one-line summary, licence. | Registry `catalog.name`, `catalog.kind`, `catalog.summary`, `catalog.licence`. |
| `state` | The registry's state for the app (`live`, `public`, `prelaunch` today). | Registry `catalog.state`, and nothing else: not GitHub, not the release, not formai.studio's catalogue. |
| `launcher` | The command that starts the app. | Registry `build.cli`, else registry `app`. |
| `agents` | `{"mcp": bool, "skills": "<skills folder or empty>", "desktop": [...], "android": [...]}`. `desktop` and `android` (from 0.5.0) are the agent dock's entries per platform (ids below). | `mcp`: the same value as `mcp.available` below (the release's `form-app.json` `agents.mcp.available`, else registry `agents.mcp`), so the two never disagree. `skills`: registry `agents.skills`. `desktop` and `android` as in "Platform fields" below. |
| `release` | The newest published, non-draft, stable (`vX.Y.Z`), non-yanked release, or `null` when there is none. | GitHub: `GET /repos/nodemode-dev/<repo>/releases`, less the versions in formcompiler's `yanked.json`. |
| `release.version`, `release.tag`, `release.published`, `release.url` | `X.Y.Z`, the tag, when it was published, its page. | The release's `tag_name`, `published_at` (else `created_at`) and `html_url`. |
| `release.skills` | Skill folder names, sorted; left out when the release has no readable `form-app.json`. | The release asset `form-app.json`, `agents.skills.skills[].folder` (else `.name`), only when its `app` and `version` match. |
| `manifest` | Counts (below); left out when the file is missing or refused (see "How the build reads a manifest"). | `agents/manifest.json` in the app's repository at `release.tag` (`GET /repos/nodemode-dev/<repo>/contents/agents/manifest.json?ref=<tag>`). |
| `android`, `mcp`, `skills`, `providers`, `assistant`, `menus`, `formslot` | What the app offers per platform, from 0.5.0. | "Platform fields" below. |

### Platform fields

From 0.5.0 every public app carries the fields below, and `agents` gains `desktop` and `android`. They are additive: the schema lists none of them as required, so a reader written for 0.4 keeps working and a spec without them still validates. `format_version` stays 1. Each value is copied from the source named; where the source says nothing, the default is written, which is the suite's contract for that field, never a guess about the app.

```json
{
  "android": {"available": true, "apk": "formpdf-0.73.0-android-arm64.apk", "package": "ai.nodemode.formpdf", "min_sdk": 34, "form_factors": ["desktop", "tablet", "phone"]},
  "mcp": {"available": true, "command": ["formpdf", "mcp"], "transport": "stdio", "android": "none"},
  "skills": {"path": ".claude/skills", "android": "none"},
  "providers": {"presets": ["opencode-zen", "opencode-go", "anthropic", "openai", "xai", "google", "openrouter", "ollama", "lmstudio"], "custom": true},
  "assistant": {"available": true, "default_enabled": false},
  "agents": {"mcp": true, "skills": ".claude/skills", "desktop": ["claude-code", "codex", "opencode", "grok-build", "cursor", "antigravity", "ollama"], "android": ["providers", "ollama"]},
  "menus": {"macos": "global", "linux": "titlebar", "windows": "titlebar", "linux_desktop_titlebar_setting": true},
  "formslot": {"bundled_on_android": false}
}
```

"Platforms" is the optional `platforms` block of the app's `agents/manifest.json` at `release.tag` (below); "form-app.json" is the release asset formcompiler writes.

| Field | Meaning | Comes from, then the default |
| --- | --- | --- |
| `android.available` | The release has an Android build. | True only when the registry entry has an extra named `android` (`extras[].name`) and the release has a file ending in `-android-arm64.apk`. False with no release. |
| `android.apk` | The APK's file name. | The name of that file when available, else `null`. |
| `android.package` | The Android application id, which formMCP uses to find the app's engine on a device. | Registry `catalog.identifier` (the APK's `applicationId`), written whether or not the release has an Android build; `null` when the registry has none. |
| `android.min_sdk` | Lowest Android API level. | Platforms `android.min_sdk`, else 34. |
| `android.form_factors` | Layouts the app has on Android, of `desktop`, `tablet`, `phone`. | Platforms `android.form_factors`, else all three; empty when not available. |
| `mcp.available` | The app has an MCP server. | form-app.json `agents.mcp.available`, else registry `agents.mcp`. |
| `mcp.command` | Program and arguments that start the server on stdio. | form-app.json `agents.mcp` (`command` as a list, or `command` or `binary` with `args`), else registry `agents.mcp_launch`, else `[launcher, "mcp"]`; empty when not available. |
| `mcp.transport` | `stdio` or `http`. | `http` when the manifest's `mcp.transports` lists http and not stdio, else `stdio`. |
| `mcp.android` | How the server runs on Android: `termux`, `none` or `in-app`. | Platforms `android.mcp` when Android is available and the app has a server, else `none`. |
| `skills.path` | The skills folder. | form-app.json `agents.skills.root`, else registry `agents.skills`, else empty. |
| `skills.android` | `termux` or `none`. | Platforms `android.skills` when Android is available, else `none`. |
| `providers` | Language model presets and whether a custom entry exists. | Platforms `providers`, else all nine presets and `custom: true`. Presets are listed in the order above. |
| `assistant` | The assistant panel and whether it starts on. | Platforms `assistant`, else `{"available": true, "default_enabled": false}`. |
| `agents.desktop` | Dock entries on the desktop, of `claude-code`, `codex`, `opencode`, `grok-build`, `cursor`, `antigravity`, `ollama`, `providers`. | Platforms `desktop.agents`, else the seven in the example. |
| `agents.android` | Dock entries on Android, of `claude-code`, `codex`, `opencode`, `grok-build`, `ollama`, `providers` (never Cursor or Antigravity). | Platforms `android.agents` when Android is available, else `["providers", "ollama"]`; empty when not available. |
| `menus` | Where the menus are: `macos` `global` or `none`; `linux` and `windows` `titlebar`, `native` or `none`; whether Linux offers "Use the desktop's titlebar". | Platforms `menus`, else the example. |
| `formslot.bundled_on_android` | FormSlot ships inside the APK. | Platforms `android.formslot` when Android is available, else false. |

The release's file list comes with the release itself, so this takes no further request.

### What `state` is, and what else the spec carries

`state` is the registry's `catalog.state`, copied. formai.studio's catalogue can call an app live that the registry still calls `public` or `prelaunch` (six apps on 2026-11-18: FormPortal and FormEncoder `public`; FormMCP, FormSkills, FormPDF and FormTray `prelaunch`). Which source is right is the owner's decision; until it is made, a generator that lists "live" apps follows the registry. A generator that needs another rule can already build it from the spec without a new field: whether the app has a published stable release is `release` not being `null`, and its version and publication time are `release.version` and `release.published`. What formai.studio's own catalogue says is not in the spec: formadaptor does not read it.

## The agent manifest

Each app will write `agents/manifest.json` with its own `agents sync` and keep it true with `agents sync --check`. Schema: `spec/agent-manifest.schema.json`. Check a file with `python3 -I scripts/manifest.py check agents/manifest.json --app <registry name>`.

```json
{
  "format": "form-agent-manifest",
  "version": 1,
  "app": "formvis",
  "mcp": {
    "tools": ["open_image", "list_layers", "apply_filter", "export_image"],
    "read_only": ["list_layers"],
    "approval_gated": ["export_image"],
    "transports": ["stdio", "http"]
  },
  "skills": [{"name": "formvis-harness", "sub_skills": ["layers", "filters", "export"]}],
  "dock": {"present": true, "positions": ["right", "bottom"], "tabs": ["chat", "activity"]},
  "extensions": {"host_api": "1"}
}
```

Rules: every key is required and no other key is allowed, except the optional fields `mcp.dispatch` and `mcp.launch` and the optional block `platforms` (all below). `app` is the registry name. `mcp` is `null` when the app has no MCP server; otherwise `tools` lists every tool name the server lists, `read_only` the ones that change nothing, `approval_gated` the ones that wait for the person's approval in the app (both subsets of `tools`), and `transports` one or both of `stdio` and `http`. `skills` lists each skill folder the app ships with the names of its sub-skills (empty list for none). `dock.positions` uses `left`, `right`, `bottom`, `floating`; `dock.tabs` names the dock's tabs. `extensions` is `null` unless the app hosts form.ext extensions, then the host API version it implements. Names are `[A-Za-z0-9][A-Za-z0-9._-]*`, at most 80 characters, each once per list.

### `mcp.dispatch`: tools that run many commands

Some apps put most of what they offer behind one tool that takes a command or tool name (formlit's `run_command`, formdesign's `use_tool`), so `mcp.tools` alone says little of what the app can do. Such an app may add `mcp.dispatch`, a non-empty list with one object per dispatching tool:

```json
"dispatch": [{"tool": "run_command", "reaches": 289}]
```

`tool` is the dispatching tool's name; it must be in `mcp.tools`, once. `reaches` is a whole number of at least 1: how many commands or tools it can run that `mcp.tools` does not list. Like every other field it is written by the app's sync from its own registry of commands, never typed. An app with no such tool leaves the field out (not an empty list); a manifest without it stays valid and means the same as before.

### `mcp.launch`: how an installed copy starts its server

From 0.5.2 `mcp` may carry `launch`, the program an installed copy runs to serve its tools over stdio:

```json
"launch": {"binary": "formcut-engine", "args": ["run", "mcp"]}
```

It names exactly one of `binary`, a plain program name FormPortal finds inside the installed app (`Contents/MacOS` on macOS, `usr/bin` in a Linux package, `<name>.exe` on Windows), or `command`, a path inside the installed app relative to `form-app.json`; `args` is an optional list of strings. These are the rules of formcompiler's registry field `agents.mcp_launch`, and formcompiler 0.36.1 reads this field when the registry has none, so the release's `form-app.json` names the program (`agents.mcp.binary` or `agents.mcp.command`, with `args`). Without a program there, FormPortal and FormMCP cannot start the app's tools. An app that sets neither leaves the field out; a manifest without it stays valid and means the same as before.

### The MCP launch contract

One command starts any Form app's MCP server on standard input and output: `<program> run mcp`. `<program> mcp` and `<program> --mcp` do the same and always will. formcompiler's `docs/REGISTRY.md` carries the same seven points; `scripts/mcp_smoke.py` below is formcompiler's.

1. One program inside every desktop package serves MCP: the bundled engine where the app has one, else the app's own program.
2. `run mcp`, `mcp` and `--mcp` start it, before anything opens a window, a port or the network.
3. Standard output carries only the protocol. Logs go to standard error or a file.
4. `initialize` and `tools/list` answer with no window open and no network, within 10 seconds. A tool that needs the window opens the app or returns an error result that says so.
5. `<program> run mcp --check` prints one JSON line, `{"app", "version", "tools", "transports"}`, and exits 0.
6. The app names the program in its own `agents/manifest.json`, `mcp.launch`, `{"binary": "<program>", "args": ["run", "mcp"]}`, written by its agents sync from the code.
7. The release proves it: `scripts/mcp_smoke.py` finds the program in the package the desktop job just built, starts it with an empty home folder and no display, asks `initialize` and `tools/list`, and compares the number of tools with `agents/manifest.json`. It warns, or stops the release where `mcp_contract` is true. `python3 scripts/mcp_smoke.py --app-dir APP --command PROGRAM run mcp` checks any command line by hand.

### `platforms`: what the app offers per platform

From 0.5.0 a manifest may carry one more optional top-level key, `platforms`, written by the app's sync like every other field. Each of its five keys is optional, and each present key has all of its own fields; a manifest without `platforms` stays valid and means the same as before.

```json
"platforms": {
  "android": {"form_factors": ["desktop", "tablet", "phone"], "min_sdk": 34, "mcp": "in-app", "skills": "termux", "agents": ["providers", "ollama", "claude-code"], "formslot": true},
  "desktop": {"agents": ["claude-code", "codex", "opencode", "grok-build", "cursor", "antigravity", "ollama", "providers"]},
  "providers": {"presets": ["opencode-zen", "opencode-go", "anthropic", "openai", "xai", "google", "openrouter", "ollama", "lmstudio"], "custom": true},
  "assistant": {"available": true, "default_enabled": false},
  "menus": {"macos": "global", "linux": "titlebar", "windows": "titlebar", "linux_desktop_titlebar_setting": true}
}
```

`android.min_sdk` is a whole number of at least 34; `android.mcp` is `termux`, `none` or `in-app`; `android.skills` `termux` or `none`; `android.agents` takes `claude-code`, `codex`, `opencode`, `grok-build`, `ollama` and `providers`, and `desktop.agents` those and `cursor` and `antigravity`; `providers.presets` takes the nine preset ids; lists name each value once. `android` says how the app behaves on Android once it has an Android build; the spec uses it only when the build is there (see "Platform fields").

### What the spec takes from the manifest

The spec carries counts, not the lists: `mcp.tools`, `mcp.read_only`, `mcp.approval_gated` (numbers) and `mcp.transports`, and `mcp.dispatch` as the same list of `tool` and `reaches`, present only when the manifest has it; `skills.count`, `skills.sub_skills` (total) and `skills.names`; `dock.present`, `dock.positions` and `dock.tabs` (number); `extensions.host_api`. `platforms` is not counted: its values become the app's platform fields, and `mcp.transports` also gives `mcp.transport`.

### How the build reads a manifest

The rules above are what an app writes, and `manifest.py check` holds a file to all of them. The spec build takes what is good and names every problem in one warning:

- A field the manifest has no place for, a missing section or field, the registry name in another letter case, and a value outside the allowed ones (a name in `read_only` that is not in `tools`, an unknown dock position) cost only that part. Its count is left out of `manifest`, or the platform field gets its default. Without `mcp.tools` there is no `manifest.mcp` at all.
- A wrong type, another `format` or `version`, or the manifest of another app refuses the whole file: no counts, and the platform fields get their defaults.
