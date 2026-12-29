import json
import subprocess

import pytest

from conftest import client, contents, script

import propose
import readmes

SVG = (200, "image/svg+xml", b'<svg xmlns="http://www.w3.org/2000/svg"></svg>')
README = """<h1 align="center">FormVis</h1>

## Features

- One

```sh
## Download
```

## Download

| a | b |

## Run it from source

Text
"""
SCORES = {"format": "formai-scores", "format_version": 1, "apps": [
    {"id": "formvis", "name": "FormVis", "against": "Photoshop"},
    {"id": "formcad", "name": "FormCAD", "against": None},
    {"id": "formext", "name": "Form.ext", "against": "UXP Developer Tool"},
]}
CONTRACT = """<!-- formbench:start -->
## FormBench

<p>
  <a href="https://formai.tools/benchmarks/formcad/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://formai.tools/benchmarks/formcad/score-dark.svg">
      <img src="https://formai.tools/benchmarks/formcad/score.svg" alt="FormCAD's current FormBench scores: Parity against SOLIDWORKS and Beyond" width="720">
    </picture>
  </a>
</p>

How FormCAD compares with SOLIDWORKS and its open rivals, check by check: [formai.tools/benchmarks/formcad](https://formai.tools/benchmarks/formcad/). The picture always shows the newest scores.
<!-- formbench:end -->"""


def site(answers=None, scores=SCORES):
    def get(url, limit):
        assert url.startswith("https://formai.tools/benchmarks/")
        path = url.split("/benchmarks/", 1)[1]
        if path == "data/scores.json":
            return scores if isinstance(scores, tuple) else (200, "application/json", json.dumps(scores).encode())
        return (answers or {}).get(path, SVG)
    return get


def named(app):
    return {t["name"]: t for t in propose.load_readmes()[0]}[f"readme-{app}"]


def git(path, *args):
    return subprocess.run(["git", "-C", str(path), "-c", "user.name=t", "-c", "user.email=t@t", *args], check=True, capture_output=True, text=True).stdout


@pytest.fixture
def checkout(tmp_path):
    repo = tmp_path / "target"
    repo.mkdir()
    (repo / "README.md").write_text(README)
    git(repo, "init", "-q", "-b", "main")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "init")
    return repo


@pytest.fixture(autouse=True)
def quiet(monkeypatch):
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)
    monkeypatch.delenv("FORMADAPTOR_SITE_BASE", raising=False)


def test_the_block_is_the_contracts_and_holds_no_number_from_the_scores():
    assert readmes.block("formcad", "FormCAD", "SOLIDWORKS") == CONTRACT
    alone = readmes.block("formvis", "FormVis", None)
    assert "Parity against its open rivals and Beyond" in alone and "How FormVis compares with its open rivals, check by check" in alone


def test_the_block_goes_before_download_once_and_nothing_else_moves():
    new = readmes.write(README, "formvis", "FormVis", "Photoshop")
    block = readmes.block("formvis", "FormVis", "Photoshop")
    head, tail = README.split("## Download\n\n| a", 1)
    assert new == head + block + "\n\n## Download\n\n| a" + tail
    assert readmes.write(new, "formvis", "FormVis", "Photoshop") == new


@pytest.mark.parametrize("text, before", [
    ("# A\n\n## Run it from source\n", "## Run it from source"),
    ("# A\ntext\n## Download\n", "## Download"),
    ('# A\n\n<a id="download"></a>\n## Download\n', '<a id="download"></a>'),
    ("# A\r\n\r\n## Download\r\n", "## Download"),
    ("# A\n\n<!--\n## Download\n-->\n\n## Run it from source\n", "## Run it from source"),
])
def test_the_places(text, before):
    new = readmes.write(text, "formvis", "FormVis", "Photoshop")
    newline = "\r\n" if "\r\n" in text else "\n"
    block = readmes.block("formvis", "FormVis", "Photoshop").replace("\n", newline)
    assert block + newline * 2 + before in new
    head, tail = new.split(block + newline * 2)
    assert head.rstrip(newline) + newline * (len(text.split(before)[0]) - len(text.split(before)[0].rstrip(newline))) + tail == text
    assert readmes.write(new, "formvis", "FormVis", "Photoshop") == new


@pytest.mark.parametrize("text", ["# A\n\ntext\n", "# A\n\ntext"])
def test_without_either_heading_it_goes_to_the_end(text):
    new = readmes.write(text, "formvis", "FormVis", "Photoshop")
    assert new == "# A\n\ntext\n\n" + readmes.block("formvis", "FormVis", "Photoshop") + "\n"
    assert readmes.write(new, "formvis", "FormVis", "Photoshop") == new


def test_an_older_block_is_replaced_where_it_stands():
    old = "# A\n\n" + readmes.block("formvis", "FormVis", "Lightroom") + "\n\nkept\n\n## Download\n"
    assert readmes.write(old, "formvis", "FormVis", "Photoshop") == old.replace(readmes.block("formvis", "FormVis", "Lightroom"), readmes.block("formvis", "FormVis", "Photoshop"))


@pytest.mark.parametrize("text, said", [
    ("", "no heading"),
    ("only text\n", "no heading"),
    ("# A\n\n```sh\n## Download\n", "a code block that is not closed"),
    ("# A\n\n<!-- open\n\n## Download\n", "a comment that is not closed"),
    ("# A\n\n<details>\n\n## Download\n", "a details section that is not closed"),
    ("# A\n\n<details>\n\n## Download\n\n</details>\n", "inside a details section"),
    ("# A\n\n## Download\n\n## Download\n", "2 times"),
    ("# A\n\n## FormBench\n\nmine\n", "without the markers"),
    (f"# A\n\n{readmes.START}\n\n## Download\n", "not one start and one end"),
    (f"# A\n\n{readmes.END}\n{readmes.START}\n", "not one start and one end"),
    (f"# A\n\n```\n{readmes.START}\n{readmes.END}\n```\n", "not one start and one end"),
    (f"# A\n\n{readmes.START}\n## FormBench\n\n## License\n\ntext\n{readmes.END}\n", "another section between"),
    ("# A\r\n\n## Download\n", "two kinds of line ending"),
])
def test_a_readme_without_a_safe_place_is_refused(text, said):
    with pytest.raises(readmes.ReadmeError, match=said):
        readmes.write(text, "formvis", "FormVis", "Photoshop")


@pytest.mark.parametrize("name, against", [("Form<b>", "X"), ("FormVis", 'X" onload="y'), ("FormVis", "[x](http://y)"), ("FormVis", "a\nb"), ("", "X"), (None, "X"), ("FormVis", "")])
def test_words_from_the_site_that_are_not_plain_are_refused(name, against):
    with pytest.raises(readmes.ReadmeError, match="is not plain text"):
        readmes.block("formvis", name, against)


def test_every_app_of_the_ids_file_has_a_target_of_its_own_and_none_can_close_anothers_proposal():
    targets, at_once = propose.load_readmes()
    assert len(targets) == len({t["repository"] for t in targets}) == 49 and at_once == 8
    assert named("formext")["repository"] == "nodemode-dev/form.ext" and named("formportal")["readme"] == "formportal"
    assert all(t["files"] == ["README.md"] for t in targets)
    prefixes = {t["branch_prefix"] for t in propose.load_targets()}
    assert not any(t["branch_prefix"].startswith(p) or p.startswith(t["branch_prefix"]) for t in targets for p in prefixes)


@pytest.mark.parametrize("change, said", [
    ({"branch_prefix": "bot/formadaptor-readme-"}, "each closes its own older proposals"),
    ({"at_once": 0}, "at_once must be a number"),
    ({"at_once": 47}, "at_once must be a number"),
    ({"enabled": "yes"}, "enabled must be true or false"),
])
def test_bad_readme_settings_are_refused(tmp_path, change, said):
    doc = json.loads(propose.TARGETS.read_text())
    doc["readmes"].update(change)
    (tmp_path / "t.json").write_text(json.dumps(doc))
    with pytest.raises(propose.ProposeError, match=said):
        propose.load_readmes(tmp_path / "t.json")


def readme_routes(**texts):
    return {f"/repos/nodemode-dev/{repo}/contents/README.md?ref=main": contents(text) for repo, text in texts.items()}


def branch_of(app, name, against):
    return f"bot/formbench-readme-{readmes.digest(app, name, against)[:10]}"


def pulls_at(repo, branch):
    return f"/repos/nodemode-dev/{repo}/pulls?state=all&base=main&head=nodemode-dev:{branch}"


def test_the_next_readmes_are_a_few_at_a_time_and_only_those_with_something_to_write(capsys):
    done = readmes.write(README, "formcad", "FormCAD", None)
    routes = {**readme_routes(formCAD=done, formvis=README, **{"form.ext": README}),
              pulls_at("formvis", branch_of("formvis", "FormVis", "Photoshop")): [200, []],
              pulls_at("form.ext", branch_of("formext", "Form.ext", "UXP Developer Tool")): [200, []]}
    gh, _ = client(routes)
    targets = propose.load_readmes()[0]
    assert [t["name"] for t in propose.next_readmes(gh, targets, 8, site())] == ["readme-formext", "readme-formvis"]
    assert "1 in step, 2 to propose now" in capsys.readouterr().err
    assert [t["name"] for t in propose.next_readmes(gh, targets, 1, site())] == ["readme-formext"]
    assert "1 at a time; the next run goes on from here" in capsys.readouterr().err


def test_nothing_is_proposed_before_the_site_serves_the_scores_and_both_pictures(capsys):
    gh, fake = client({})
    targets = [named("formvis")]
    assert propose.next_readmes(gh, targets, 8, site(scores=(404, "", b""))) == [] and fake.calls == []
    assert "scores.json answered 404; none is looked at" in capsys.readouterr().err
    gh, _ = client({**readme_routes(formvis=README), pulls_at("formvis", branch_of("formvis", "FormVis", "Photoshop")): [200, []]})
    for answers, said in (({"formvis/score.svg": (404, "", b"")}, "score.svg answered 404"),
                          ({"formvis/score-dark.svg": (200, "text/html", b"<svg")}, "score-dark.svg is not a picture")):
        assert propose.next_readmes(gh, targets, 8, site(answers)) == []
        assert said in capsys.readouterr().err


@pytest.mark.parametrize("pull, said", [
    ({"state": "open"}, "#4 is open and waits for a merge"),
    ({"state": "closed", "merged_at": "2026-12-30T00:00:00Z"}, "#4 was merged and the section was taken out afterwards"),
    ({"state": "closed", "merged_at": None}, "#4 was closed without a merge"),
])
def test_an_app_is_asked_once(pull, said, capsys):
    branch = branch_of("formvis", "FormVis", "Photoshop")
    row = {"number": 4, "head": {"ref": branch}, **pull}
    gh, _ = client({**readme_routes(formvis=README), pulls_at("formvis", branch): [200, [row]],
                    f"/repos/nodemode-dev/formvis/pulls?state=closed&base=main&head=nodemode-dev:{branch}": [200, [row]],
                    "/repos/nodemode-dev/formvis/issues/4/comments": [200, []]})
    assert propose.next_readmes(gh, [named("formvis")], 8, site()) == []
    assert said in capsys.readouterr().err


def test_one_bad_readme_or_a_refused_request_does_not_stop_the_others(capsys):
    routes = {**readme_routes(formCAD="# A\n\n```\n", formvis=README), pulls_at("formvis", branch_of("formvis", "FormVis", "Photoshop")): [200, []],
              "/repos/nodemode-dev/form.ext/contents/README.md?ref=main": [403, {"message": "rate limit"}]}
    gh, _ = client(routes)
    assert [t["name"] for t in propose.next_readmes(gh, propose.load_readmes()[0], 8, site())] == ["readme-formvis"]
    said = capsys.readouterr().err
    assert "::warning::formcad: README.md has a code block that is not closed" in said and "readme-formext: GitHub did not answer as expected (403)" in said


def test_which_targets_a_run_takes(monkeypatch):
    asked = []
    monkeypatch.setattr(propose, "next_readmes", lambda gh, targets, at_once, get: asked.append(len(targets)) or targets[:1])
    usual = ["formmcp", "formskills", "formext", "formai-templates"]
    assert [t["name"] for t in propose.chosen(None)] == usual and asked == []
    assert [t["name"] for t in propose.chosen("")] == [*usual, "readme-formanything"]
    assert [t["name"] for t in propose.chosen("readme")] == ["readme-formanything"]
    assert [t["name"] for t in propose.chosen("readme-formcad")] == ["readme-formcad"] and asked == [49, 49, 1]
    assert [t["name"] for t in propose.chosen("formmcp")] == ["formmcp"] and propose.chosen("profile") == [] and asked == [49, 49, 1]
    with pytest.raises(propose.ProposeError, match="no target named 'readme-nothing'"):
        propose.chosen("readme-nothing")


def test_a_readme_goes_from_plan_to_pull_request_and_is_then_in_step(tmp_path, checkout, monkeypatch, capsys):
    remote = tmp_path / "remote" / "nodemode-dev" / "formvis.git"
    remote.parent.mkdir(parents=True)
    subprocess.run(["git", "init", "-q", "--bare", str(remote)], check=True)
    monkeypatch.setenv("FORMADAPTOR_GIT_BASE", f"file://{tmp_path / 'remote'}")
    monkeypatch.setenv("FORMADAPTOR_TARGET_TOKEN", "t")
    target = named("formvis")
    base = propose.head(checkout)
    proposal = propose.plan_readme(target, checkout, site())
    assert proposal["files"] == ["README.md"] and proposal["branch"] == branch_of("formvis", "FormVis", "Photoshop")
    propose.write_plan(target, checkout, proposal, base, tmp_path / "plans" / "plan-readme-formvis")
    git(checkout, "checkout", "-q", "--", ".")
    rows = propose.changed_plans(tmp_path / "plans", propose.every_target())
    assert rows == [{"name": "readme-formvis", "repository": "nodemode-dev/formvis", "repo": "formvis"}]
    gh, fake = client({"/repos/nodemode-dev/formvis/pulls?state=open&base=main": [200, []], ("POST", "/repos/nodemode-dev/formvis/pulls"): [201, {"number": 5}]})
    monkeypatch.setattr(propose, "GitHub", lambda token=None: gh)
    args = type("A", (), {"plan": tmp_path / "plans" / "plan-readme-formvis", "checkout": checkout})
    assert propose.apply_command(target, args) == 0
    assert "opened #5" in capsys.readouterr().out
    sent = [body for method, _, body in fake.calls if method == "POST"][0]
    assert sent["title"] == "docs(readme): FormBench scores" and sent["base"] == "main"
    assert git(remote, "show", f"{proposal['branch']}:README.md") == readmes.write(README, "formvis", "FormVis", "Photoshop")
    assert git(remote, "show", "--format=%an <%ae>", "--name-only", proposal["branch"]).split("\n\n") == ["nodemode-ai <mackin@nodemode.ai>", "README.md\n"]
    assert propose.plan_readme(target, checkout, site()) is None


def test_a_plan_that_changes_more_than_the_section_is_refused(tmp_path, checkout):
    target = named("formvis")
    base = propose.head(checkout)
    proposal = propose.plan_readme(target, checkout, site())
    (checkout / "README.md").write_text((checkout / "README.md").read_text().replace("- One", "- Two"))
    out = tmp_path / "plan"
    propose.write_plan(target, checkout, proposal, base, out)
    git(checkout, "checkout", "-q", "--", ".")
    with pytest.raises(propose.ProposeError, match="changes more of README.md than its FormBench section"):
        propose.readme_applied(target, checkout, propose.checked_plan(target, out))
    assert git(checkout, "status", "--porcelain") == ""
    doc = json.loads((out / "proposal.json").read_text())
    doc["readme"]["against"] = "Paint"
    (out / "proposal.json").write_text(json.dumps(doc))
    with pytest.raises(propose.ProposeError, match="is not the one of its README section"):
        propose.checked_plan(target, out)


def test_the_command_line_writes_checks_and_compares(tmp_path):
    (tmp_path / "scores.json").write_text(json.dumps(SCORES))
    (tmp_path / "README.md").write_text(README)
    (tmp_path / "before.md").write_text(README)
    known = ["--scores", str(tmp_path / "scores.json")]
    write = ["write", "--app", "formvis", "--file", str(tmp_path / "README.md"), *known]
    assert script("readmes.py", "apps", *known).stdout == "formcad formCAD\nformext form.ext\nformvis formvis\n"
    assert script("readmes.py", *write, "--check").returncode == 1 and (tmp_path / "README.md").read_text() == README
    assert script("readmes.py", *write).returncode == 0
    assert script("readmes.py", *write, "--check").stdout == "formvis: in step\n"
    agrees = ["agrees", "--app", "formvis", *known, "--before", str(tmp_path / "before.md"), "--after", str(tmp_path / "README.md")]
    assert script("readmes.py", *agrees).returncode == 0
    (tmp_path / "README.md").write_text((tmp_path / "README.md").read_text() + "more\n")
    assert script("readmes.py", *agrees).returncode == 1
    assert script("readmes.py", "pull", "--app", "formvis", *known, "--branch-prefix", "bot/formbench-readme-", "--out", str(tmp_path)).returncode == 0
    assert (tmp_path / "branch").read_text().strip() == branch_of("formvis", "FormVis", "Photoshop")
    assert script("readmes.py", "write", "--app", "formzip", "--file", str(tmp_path / "README.md"), *known).returncode == 2
