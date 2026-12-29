# Targets: the generator contract

A target is a repository with a file that lists the Form apps. formadaptor never writes that file itself: the target's own generator does, from `family.json` (docs/SPEC.md). Each target is declared in `targets.json`. The FormBench section of the apps' READMEs is the one exception and has its own part below.

## The contract

A target ships one generator, run from the root of a clean checkout of its `main`:

- `[command] --family [path to family.json]` writes the target's generated files and exits 0.
- `[command] --family [path to family.json] --check` writes nothing; exits 0 when the committed files equal what it would write, and exits 1 and prints the name of each file that differs when they do not. Any other exit code is an error and nothing is proposed.

The generator:

- never needs the network and is given no token (it runs with only `PATH`, `HOME`, `LANG`, `LC_ALL`, `TMPDIR`); a generator that reads the apps' own files declares `app_checkouts` (below) and reads the clones formadaptor makes there;
- lists public apps only (`"public": true`) and writes nothing about an entry with `"public": false`;
- changes its output only when something the target shows changes: it never copies `source.registry_version`, `generated` or `content_sha256` into its output, because a compiler release that changes nothing a target shows would otherwise open a pull request in every target, each asking for a new release of that target. Which spec the output was generated from is recorded in the kept copy below and nowhere else;
- is deterministic: the same `family.json` gives the same bytes;
- changes only the files declared for it in `targets.json`;
- keeps, in the target's own repository, a copy of the family spec its output was last generated from, at the path the target chooses and declares as `spec_copy` in `targets.json` (today `setup/family.spec.json` in formMCP and formskills, `scripts/family.spec.json` in the profile repository);
- rewrites that copy, byte for byte from the file given to `--family`, only when its generated output differs from what is committed, so a change in the spec that changes nothing in its output (another app's version, say) leaves the repository as it is;
- is checked by the target's CI with `[command] --family [the copy] --check`, with no network.

formadaptor holds generators to this. When `--check` says the output differs, the files the generator then changes, its output and its copy, go into one pull request. When the generator changes only its copy, nothing a person can see has changed and nothing is proposed (the run warns). When it changes its output but leaves the copy different from the spec it was given, nothing is proposed and the run fails naming the copy, because that pull request would fail the target's own check.

formadaptor also watches the first rule. Before the generator writes, it reads the target's kept copy; when the output then differs although the kept copy and the spec given hold the same public app data (the `apps` entries with `"public": true`, compared whole), the run's summary carries a warning that names the target and says its generator is recording something that is not app data. It is a warning only: the pull request is still opened, and the fix is in the target's generator.

## targets.json

| Field | Meaning |
| --- | --- |
| `name` | Short name, used in formcompiler's `adaptor.yml` matrix and in each plan's folder name, `plan-<name>`. |
| `repository` | `nodemode-dev/<repo>`. formcompiler's release App mints its token for this one repository, and `apply` refuses a plan that names another. |
| `enabled` | `false` skips the target. |
| `command` | The generator as an argument list (no shell), for example `["python3", "-I", "setup/family.py"]`. `--family <path>` and `--check` are appended. |
| `files` | The paths the generator may change, the copy of the spec included; a path ending in `/` allows any file under it. |
| `spec_copy` | The target's kept copy of the spec; must also be in `files`. |
| `app_checkouts` | Optional: `../<folder>`, one new folder beside the target's checkout. Before the generator runs, formadaptor puts there a shallow clone of each app the spec lists as `"public": true` with a `release`, at `release.tag`, in a folder named for its `repo` (`../formai-templates-apps/form.ext`). Public repositories over https with no token, hooks off; nothing in them is run. A folder that already holds anything is refused. The generator still needs no network: it reads the clones. |
| `branch_prefix` | `bot/formadaptor-`. The branch is the prefix plus the first 10 hex of the SHA-256 of the changed paths and their new bytes. |

## The apps' READMEs

Every app's README shows its FormBench scores in one section between two markers, `<!-- formbench:start -->` and `<!-- formbench:end -->`. The section holds two picture addresses and a link, and no number: the website draws the picture from the newest scores, so the section is written once. A generator in each of 47 repositories would be 47 copies of the same few lines, so this is the one thing formadaptor writes itself, with `scripts/readmes.py`, and it runs nothing from the app's repository.

`targets.json` holds it as `readmes`, beside `targets`:

| Field | Meaning |
| --- | --- |
| `enabled` | `false` switches all of it off. |
| `at_once` | How many apps one run takes, 1 to 20. The next run goes on with the following ones. |
| `branch_prefix` | `bot/formbench-readme-`. It must not begin with a target's prefix, or the other way round, because each closes its own older proposals. The branch is the prefix plus the first 10 hex of the SHA-256 of the section itself, so a change elsewhere in the README opens no second pull request. |

Each app of `spec/ids.json` is then a target named `readme-<its id on formai.tools>` whose only file is `README.md`. A run takes an app when all of this is true:

- `https://formai.tools/benchmarks/data/scores.json` lists it. The app's name and the product it is compared with come from there and must be plain text.
- `score.svg` and `score-dark.svg` for it both answer 200 with a picture. An app the website does not show yet waits.
- Its README on `main` does not hold the section as it should be.
- The same section was not proposed before. An open pull request waits for you, a closed one is not opened again, and a section that was merged and later taken out stays out.

Where the section goes: in place of an older one between the markers; else directly before `## Download`; else before `## Run it from source`; else at the end. Not one byte outside the markers changes, except the empty line that sets the section apart. A README is refused, with the reason in the run's summary, when the markers are not one pair, another section stands between them, it has a FormBench section without markers, one of the two headings stands twice or inside a details section, a code block, comment or details section is never closed, it has no heading, or it mixes two kinds of line ending.

`propose.py apply` writes the section again into its own checkout and refuses a plan that is not exactly that.

```sh
python3 -I scripts/propose.py matrix --target readme
python3 -I scripts/propose.py run --target readme-formcad --checkout ../formCAD --dry-run
python3 -I scripts/readmes.py write --app formcad --file ../formCAD/README.md --scores scores.json --check
```

`matrix` without `--target` lists the generator targets only and asks nothing of the network; with an empty text it adds the next READMEs. To do it by hand in the owner's name: `scripts/fscores.zsh` ([OWNER_SETUP.md](OWNER_SETUP.md)).

## What each target must change

| Target | File | Generator | What must change |
| --- | --- | --- | --- |
| formMCP | `core/data/family.json`, copy `setup/family.spec.json` | `setup/family.py` | Met on its `main`: `--family PATH`, public apps only; `launcher`, `mcp` (`agents.mcp`) and `released` (`release` is not null) from the spec; no `source.commit`; the file named on drift; the copy rewritten only when the output changes; CI runs `--check` against the copy. |
| formskills | `core/data/apps.json`, copy `setup/family.spec.json` | `setup/apps.py` | Met on its `main`: the same as formMCP, keeping its rule of apps with a skills folder (`agents.skills` not empty) and a topic for every kind, with a fallback for a kind it does not know. |
| .github | `profile/README.md`, copy `scripts/family.spec.json` | `scripts/apps_table.py` | Disabled in `targets.json`: it is switched on when the page's listing rule is chosen. It reads `--family PATH` and has `--check` on its working branch, but the page is kept at its published table until the owner settles which apps it lists, and no copy is committed yet, so a run here would fail by the rule above on every spec change. Still to do: keep the copy at `scripts/family.spec.json` by the rule above and point `apps-table.yml`'s `--check` at it instead of fetching the spec. The page lists apps whose `state` is `live`, and `state` is the registry's (docs/SPEC.md); which apps should show is the owner's decision, not the generator's. |
| form.ext | `.claude/skills/HOSTS.md`, `setup/hosts.json`, copy `setup/family.spec.json` | `setup/hosts.py` | Met on its `main`: it writes the host list and HOSTS.md from the spec's public apps (`manifest.extensions` from the spec where an app has it, a side file `setup/hosts.side.json` for the rest), copies the spec only when either file changes, and its CI runs `--check` against the copy. Enabled; the generator must be on form.ext's `main` before a run can find it. Copying each host's skills from its released tag needs the skills archives, which the spec does not carry; that part stays a separate step until formadaptor passes downloaded, checksum-checked archives to the generator. |
| formai-templates | `apps/` (every file under it), `index.json`, copy `scripts/family.spec.json` | `scripts/collect.py --apps-root ../formai-templates-apps` | Met on its `main`, built locally and pushed by the owner when the repository is created: it copies each public released app's templates and demos, as its own `sources.json` names them, from the clones in `app_checkouts`, takes each version from `release.version`, and rewrites its copy only when `apps/` or `index.json` change. Enabled; until the repository is created and the App installed on it, its job is a skip with one line. Its CI runs `scripts/check.py`; running `--check` against the copy too needs the clones, so it stays formadaptor's. A proposal can hold many files and media up to 50 MB each (`collect.py` and `check.py` refuse larger ones): it is one commit pushed with git, like every proposal, so no file goes through the contents API. |

When the first rule of the contract was written, formMCP, formskills and form.ext each recorded the registry version in their output (measured: formcompiler 0.16.0 to 0.16.1 moved that one line in each and nothing else). Each has since dropped it. Until a target's change is on its `main`, a compiler release proposes that one line to it and the run warns as described above.

formtray is not a target: its bundled app list is the owner's dated release schedule, kept by hand, because it carries release dates for apps that are not public yet.

Proposing runs in formcompiler's `adaptor.yml`, in two jobs per target. `propose.py plan` runs the generator in a job with no secret and writes `proposal.json` and a copy of each changed file; `propose.py changed` lists the targets that have a plan; `propose.py apply` holds the token, runs nothing from the target, re-checks every planned file and opens the pull request. When the target's `main` has moved since the plan, apply pushes nothing and the next run proposes again. A proposal's title and list of changes compare the new spec with the target's own copy. When that copy holds a public app that the new spec does not list at all, the run fails and names it if `spec/ids.json` still has the app and the new spec's registry version is no newer than the copy's, which is what a stale spec looks like. Otherwise (the app left the registry, a newer registry disabled it, or a spec of the same registry version lists it under `disabled`) the proposal opens with a first line naming what it removes. Whether a target that cannot be reached (not created yet, no `main`, or the App not installed on it) is a skip is up to that workflow.

formportal, formai.studio and formcompiler's README are listed in the design as later targets; they are not in targets.json yet.
