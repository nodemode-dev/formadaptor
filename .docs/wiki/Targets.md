# Targets and other readers

A target is a repository with files that list the Form apps. formadaptor never writes those files: the target's own generator does, from `family.json`, and formadaptor proposes the result as a pull request. Other repositories read the spec without being targets. The full contract is `docs/TARGETS.md`.

## The targets

| Target | Repository | Generator | Files it writes | State |
| --- | --- | --- | --- | --- |
| formmcp | nodemode-dev/formMCP | setup/family.py | core/data/family.json and the kept copy setup/family.spec.json | enabled |
| formskills | nodemode-dev/formskills | setup/apps.py | core/data/apps.json and setup/family.spec.json | enabled |
| formext | nodemode-dev/form.ext | setup/hosts.py | .claude/skills/HOSTS.md, setup/hosts.json, setup/family.spec.json | enabled |
| formai-templates | nodemode-dev/formai-templates | scripts/collect.py --apps-root ../formai-templates-apps | apps/, index.json, scripts/family.spec.json; reads clones of each public app at its release tag | enabled |
| profile | nodemode-dev/.github | scripts/apps_table.py | profile/README.md, scripts/family.spec.json | off until the owner chooses the listing rule |

These paths are in the target repositories, as `targets.json` declares them, so they are written here without code formatting.

## The generator contract

- `[command] --family <path>` writes the target's files and exits 0; `--check` writes nothing, exits 0 when the committed files match and 1 (naming each file) when they differ. Any other exit is an error.
- No network and no token: the generator runs with only `PATH`, `HOME`, `LANG`, `LC_ALL` and `TMPDIR`.
- Public apps only; nothing about an entry with `"public": false`.
- Deterministic, and its output changes only when something the target shows changes: it never copies `source.registry_version`, `generated` or `content_sha256`.
- It changes only its declared files, and rewrites its kept spec copy only when its output changes.
- The target's own CI runs `--check` against its kept copy, offline.

formadaptor enforces this: a generator that changes only its copy proposes nothing (with a warning); one that changes its output but leaves the copy different fails the run naming the copy; one whose output changes although the public app data did not gets a warning that it records something that is not app data.

## The apps' READMEs

`targets.json` also has `readmes`. It makes every app of `spec/ids.json` a target named `readme-<id>` whose only file is README.md, and formadaptor writes that file's FormBench section itself (`scripts/readmes.py`), between two markers and nowhere else. A run takes `at_once` apps (8), only those whose two pictures the website serves, and asks once: an open, closed or merged pull request for the same section is not repeated. The section holds no number, so later runs find it in step. The rules are in `docs/TARGETS.md`, the owner's steps in `docs/OWNER_SETUP.md`.

## Other readers

- **formcompiler** runs the proposals (`adaptor.yml`) and its `formai-build` list of repositories it does not build includes formadaptor, which is not an app.
- **formMCP** reads `android.package` (v0.5.1) to find each app's engine on a device.
- **formtray is not a generator target** (its README has the FormBench section like every app's): its bundled app list is the owner's dated release schedule, kept by hand. Do not add it back.
- formportal, formai.studio and formcompiler's README are planned later targets, not in `targets.json` yet.

## Adding a target safely

1. Give the target repository a generator that meets the contract, with its kept spec copy committed and `--check` in its CI, on its `main`.
2. Add it to `targets.json` with `enabled` set to `false`, and run `python3 -I scripts/propose.py run --target <name> --checkout <path> --family family.json --dry-run`.
3. Install formcompiler's release App on the target (see `docs/OWNER_SETUP.md`), then set `enabled` to `true`.

## Related

[[Pipeline]] · [[Data-Formats]] · [[Troubleshooting]]
