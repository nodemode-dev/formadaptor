# formadaptor

One family spec for the Form apps, and pull requests that keep every repository that lists the apps in step with it.

formadaptor reads formcompiler's registry, asks GitHub which app repositories are public and which release each public app last published, and writes `family.json`. Its `scripts/propose.py` then runs each target repository's own generator against that file and opens a pull request in the target when its committed files differ; formcompiler's `adaptor.yml` runs it in two jobs, `plan` with no secret and `apply` with the token and no target code, and formadaptor itself holds no secret. The targets are formMCP, formskills, form.ext and formai-templates (the organisation profile is listed and off); formai-templates gathers each public app's templates and demos, so before its generator runs formadaptor puts a shallow clone of each public app at its released tag beside the checkout. Each target keeps a copy of the spec its files were generated from and checks itself against it in its own CI. A target's generated files change only when something that target shows changes: they never carry the registry version, the spec's build time or its hash, so a compiler release that changes nothing a target shows proposes nothing, and a run warns when a generator records anything else. Every hour formadaptor also reports, without acting, where an app's `main` offers agents something its newest release does not. It never pushes to `main` anywhere and never runs app code.

formadaptor also puts each app's FormBench scores into its README, a few apps at a time and once per app: a section between two markers with a picture the website keeps current. It is the only thing formadaptor writes itself; everything outside the markers stays as it is ([docs/TARGETS.md](docs/TARGETS.md), "The apps' READMEs").

- The spec and the agent manifest the apps write: [docs/SPEC.md](docs/SPEC.md)
- The contract each target's generator meets: [docs/TARGETS.md](docs/TARGETS.md)
- What the owner sets up: [docs/OWNER_SETUP.md](docs/OWNER_SETUP.md)

```sh
python3 -I scripts/spec.py build --compiler ../formcompiler --out family.json
python3 -I scripts/propose.py run --target formmcp --checkout ../formMCP --family family.json --dry-run
python3 -I scripts/propose.py checkouts --target formai-templates --checkout ../formai-templates --family family.json
python3 -I scripts/propose.py run --target formai-templates --checkout ../formai-templates --family family.json --dry-run
python3 -I scripts/propose.py plan --target formmcp --checkout ../formMCP --family family.json --out plans/plan-formmcp
python3 -I scripts/propose.py changed --plans plans
python3 -I scripts/propose.py run --target readme-formcad --checkout ../formCAD --dry-run
python3 -I scripts/advisory.py --family family.json
```

## Android and the platform fields

From 0.5.0 each public app in `family.json` also says what it offers per platform: whether its release has an Android build and the APK's name (`android`), how its MCP server starts on the desktop and on Android (`mcp`), its skills folder (`skills`), its language model presets (`providers`), its assistant panel (`assistant`), its agent dock's entries on the desktop and on Android (`agents.desktop`, `agents.android`), where its menus are (`menus`) and whether FormSlot ships in its APK (`formslot`). They come from the registry's `android` extra, the release's APK file, the release's `form-app.json` and the optional `platforms` block of the app's `agents/manifest.json`, with the suite's defaults where those say nothing. The fields are optional in the schema, so readers of the 0.4 spec keep working. formadaptor itself is a set of scripts and has no Android build.

Version 0.6.1. Licence: GPL-3.0-only (see LICENSE and NOTICE).
