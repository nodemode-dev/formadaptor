# Build notes · formadaptor

formadaptor has nothing to compile: it is standard-library Python 3 scripts, run as `python3 -I`, and two JSON schemas. A build is a run of the spec build; the checks are the scripts' own checks and the tests in `tests/`.

## Run

```sh
python3 -I scripts/registry.py ids --compiler ../formcompiler --check
python3 -I scripts/spec.py build --compiler ../formcompiler --out family.json
python3 -I scripts/manifest.py check <app>/agents/manifest.json --app <registry name>
```

`spec.py build` reads formcompiler's registry from the local checkout given to `--compiler` and asks GitHub for everything else: each repository's visibility, its releases, the release's `form-app.json`, `agents/manifest.json` at the release tag and, for apps with the registry's `android` extra, `android/build.gradle.kts` at that tag. It has no option to read app repositories from local folders. `GH_TOKEN` is used when set; a public run needs none.

## 0.5.0 · 2026-12-14

- `registry.py ids --check` against formcompiler 0.34.8: 48 entries, in step.
- The spec build against formcompiler 0.34.8 with a local stand-in for the GitHub API that answers from the clones in one folder (each clone public, one release at the version in its checkout, files from the working tree): 48 apps, 47 public; output valid against `spec/family.schema.json` (jsonschema 4.26.0, draft 2020-12). The same output with the 0.5.0 fields removed validates too, so a 0.4.3 spec still passes the new schema.
- `manifest.py check` on a sample manifest with every `platforms` key passes, and on one with a wrong Android agent and macOS menu names both errors.
- Not run here: the spec build against GitHub itself (the workspace's proxy refuses the app repositories), the tests, and actionlint (no workflow changed).
