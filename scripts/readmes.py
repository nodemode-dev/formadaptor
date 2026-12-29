import argparse
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import registry
from github_api import USER_AGENT

SITE = "https://formai.tools"
START = "<!-- formbench:start -->"
END = "<!-- formbench:end -->"
TITLE = "## FormBench"
PLACES = ("## Download", "## Run it from source")
SCORES_FORMAT = "formai-scores"
SCORES_LIMIT = 1_000_000
PICTURE_LIMIT = 300_000
BLOCK_LINES = 40
ID = re.compile(r"^[a-z0-9]{2,40}$")
LABEL_MARKS = " .,+'()/-"
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
ANCHOR = re.compile(r"^<a (?:id|name)=\"[^\"]*\">(?:</a>)?$")
BLOCK = """{start}
{title}

<p>
  <a href="{site}/benchmarks/{app}/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="{site}/benchmarks/{app}/score-dark.svg">
      <img src="{site}/benchmarks/{app}/score.svg" alt="{name}'s current FormBench scores: Parity against {against} and Beyond" width="720">
    </picture>
  </a>
</p>

How {name} compares with {rivals}, check by check: [formai.tools/benchmarks/{app}]({site}/benchmarks/{app}/). The picture always shows the newest scores.
{end}"""


class ReadmeError(ValueError):
    pass


def label(value):
    return (isinstance(value, str) and 0 < len(value) <= 80 and value == value.strip() and value[0].isalnum()
            and all(c.isalnum() or c in LABEL_MARKS for c in value))


def block(app, name, against):
    if not (isinstance(app, str) and ID.match(app)):
        raise ReadmeError(f"{str(app)[:60]!r} is not an app id")
    if not label(name):
        raise ReadmeError(f"{app}: the app's name {str(name)[:100]!r} is not plain text")
    if against is not None and not label(against):
        raise ReadmeError(f"{app}: the compared product {str(against)[:100]!r} is not plain text")
    return BLOCK.format(start=START, end=END, title=TITLE, site=SITE, app=app, name=name, against=against or "its open rivals",
                        rivals=f"{against} and its open rivals" if against else "its open rivals")


def digest(app, name, against):
    return hashlib.sha256(f"README.md\0{block(app, name, against)}".encode("utf-8")).hexdigest()


def lines_of(text):
    return re.findall(r"[^\n]*\n|[^\n]+", text)


def survey(app, lines):
    plain = []
    fence = None
    comment = False
    details = 0
    for i, raw in enumerate(lines):
        line = raw.rstrip("\r\n")
        found = FENCE.match(line)
        if fence:
            if found and found.group(1)[0] == fence[0] and len(found.group(1)) >= len(fence) and not found.group(2).strip():
                fence = None
            continue
        if not comment and found and not (found.group(1)[0] == "`" and "`" in found.group(2)):
            fence = found.group(1)
            continue
        inside = comment
        rest = line
        while rest:
            mark = "-->" if comment else "<!--"
            at = rest.find(mark)
            if at < 0:
                break
            comment = not comment
            rest = rest[at + len(mark):]
        if not inside:
            details += len(re.findall(r"<details\b", line, re.I)) - len(re.findall(r"</details>", line, re.I))
            plain.append((i, line.rstrip(), details > 0))
    if fence or comment or details != 0:
        what = "a code block" if fence else "a comment" if comment else "a details section"
        raise ReadmeError(f"{app}: README.md has {what} that is not closed, so there is no safe place for the scores")
    return plain


def write(text, app, name, against):
    wanted = block(app, name, against)
    lines = lines_of(text)
    plain = survey(app, lines)
    newline = "\r\n" if "\r\n" in text else "\n"
    if newline == "\r\n" and text.count("\n") != text.count("\r\n"):
        raise ReadmeError(f"{app}: README.md mixes two kinds of line ending")
    wanted = wanted.replace("\n", newline)
    starts, ends = text.count(START), text.count(END)
    if starts or ends:
        at = [i for i, line, _ in plain if line == START]
        to = [i for i, line, _ in plain if line == END]
        if (starts, ends, len(at), len(to)) != (1, 1, 1, 1) or at[0] > to[0]:
            raise ReadmeError(f"{app}: README.md's formbench markers are not one start and one end, each on its own line")
        held = [line for i, line, _ in plain if at[0] < i < to[0]]
        if to[0] - at[0] > BLOCK_LINES or any(re.match(r"^#{1,2} ", line) and line != TITLE for line in held):
            raise ReadmeError(f"{app}: README.md has another section between the formbench markers")
        tail = lines[to[0]][len(lines[to[0]].rstrip("\r\n")):]
        return "".join(lines[:at[0]]) + wanted + tail + "".join(lines[to[0] + 1:])
    if any(line == TITLE for _, line, _ in plain):
        raise ReadmeError(f"{app}: README.md already has a FormBench section without the markers")
    if not any(re.match(r"^#{1,2} \S", line) or re.search(r"<h1\b", line, re.I) for _, line, _ in plain):
        raise ReadmeError(f"{app}: README.md has no heading")
    for place in PLACES:
        rows = [(i, folded) for i, line, folded in plain if line == place]
        if len(rows) > 1:
            raise ReadmeError(f"{app}: README.md has the heading {place!r} {len(rows)} times")
        if rows:
            at, folded = rows[0]
            if folded:
                raise ReadmeError(f"{app}: README.md's heading {place!r} is inside a details section")
            while at and ANCHOR.match(lines[at - 1].strip()):
                at -= 1
            gap = newline if at and lines[at - 1].strip() else ""
            return "".join(lines[:at]) + gap + wanted + newline * 2 + "".join(lines[at:])
    gap = newline if text.endswith(newline) else newline * 2
    return text + gap + wanted + newline


def fetch(url, limit):
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return response.status, response.headers.get("Content-Type", ""), response.read(limit + 1)
    except urllib.error.HTTPError as error:
        return error.code, "", b""
    except (OSError, ValueError) as error:
        raise ReadmeError(f"{url} did not answer: {str(error)[:200]}") from None


def base():
    return (os.environ.get("FORMADAPTOR_SITE_BASE") or SITE).rstrip("/")


def read_scores(payload):
    try:
        doc = json.loads(payload)
    except ValueError:
        raise ReadmeError("scores.json does not load") from None
    apps = doc.get("apps") if isinstance(doc, dict) else None
    if not isinstance(apps, list) or doc.get("format") != SCORES_FORMAT or doc.get("format_version") != 1:
        raise ReadmeError(f"scores.json is not a {SCORES_FORMAT} version 1 file")
    found = {}
    for row in apps:
        if isinstance(row, dict) and isinstance(row.get("id"), str) and ID.match(row["id"]):
            found[row["id"]] = (row.get("name"), row.get("against"))
    return found


def scores(get=fetch):
    url = f"{base()}/benchmarks/data/scores.json"
    status, _, payload = get(url, SCORES_LIMIT)
    if status != 200 or len(payload) > SCORES_LIMIT:
        raise ReadmeError(f"{url} answered {status}" if status != 200 else f"{url} is larger than {SCORES_LIMIT} bytes")
    return read_scores(payload)


def pictures(app, get=fetch):
    for name in ("score.svg", "score-dark.svg"):
        url = f"{base()}/benchmarks/{app}/{name}"
        status, kind, payload = get(url, PICTURE_LIMIT)
        if status != 200:
            return f"{url} answered {status}"
        if kind.split(";")[0].strip().lower() != "image/svg+xml" or b"<svg" not in payload[:2000] or len(payload) > PICTURE_LIMIT:
            return f"{url} is not a picture"
    return None


def facts(known, app):
    if app not in known:
        raise ReadmeError(f"{app}: scores.json has no such app")
    name, against = known[app]
    block(app, name, against)
    return name, against


def pull_text(app, name, against):
    title = "docs(readme): FormBench scores"
    body = "\n".join([
        f"Adds a FormBench section to `README.md`: a picture of {name}'s current scores, parity against {against or 'its open rivals'} and Beyond, with a link to {SITE}/benchmarks/{app}/.",
        "",
        f"The picture is made by the website from the newest scores and has a light and a dark version, so this section holds no number and does not need another change when the scores move. Only the lines between `{START}` and `{END}` are added.",
        "",
    ])
    return title, body


def read_text(path):
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        raise ReadmeError(f"{path.name} is not a plain file")
    try:
        return path.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        raise ReadmeError(f"{path.name} is not UTF-8 text") from None


def rows():
    return sorted(({"app": r["app"], "repo": r["repo"], "site": r["site"]} for r in registry.load_ids().values()), key=lambda r: r["site"])


def main():
    parser = argparse.ArgumentParser(description="the FormBench section of an app's README")
    sub = parser.add_subparsers(dest="command", required=True)
    apps = sub.add_parser("apps", help="each app scores.json knows, as its id and its repository")
    apps.add_argument("--scores", required=True)
    put = sub.add_parser("write", help="put the section into a README; exits 0, or with --check 1 when it would change")
    put.add_argument("--app", required=True, help="the app's id on formai.tools")
    put.add_argument("--file", required=True)
    put.add_argument("--scores", required=True, help="a copy of scores.json")
    put.add_argument("--check", action="store_true")
    pull = sub.add_parser("pull", help="write the branch, title and body of the pull request into a folder")
    pull.add_argument("--app", required=True)
    pull.add_argument("--scores", required=True)
    pull.add_argument("--branch-prefix", required=True)
    pull.add_argument("--out", required=True)
    same = sub.add_parser("agrees", help="exits 0 when --after is --before with the section and nothing else")
    same.add_argument("--app", required=True)
    same.add_argument("--scores", required=True)
    same.add_argument("--before", required=True)
    same.add_argument("--after", required=True)
    args = parser.parse_args()
    try:
        known = read_scores(Path(args.scores).read_bytes())
        if args.command == "apps":
            for row in rows():
                if row["site"] in known:
                    print(row["site"], row["repo"])
            return 0
        name, against = facts(known, args.app)
        if args.command == "pull":
            out = Path(args.out)
            title, body = pull_text(args.app, name, against)
            for file, text in (("branch", args.branch_prefix + digest(args.app, name, against)[:10] + "\n"), ("title", title + "\n"), ("body.md", body)):
                (out / file).write_text(text, encoding="utf-8")
            return 0
        if args.command == "agrees":
            before, after = read_text(args.before), read_text(args.after)
            if before != after and write(before, args.app, name, against) == after:
                return 0
            print(f"{args.app}: the change is not exactly the FormBench section")
            return 1
        text = read_text(args.file)
        new = write(text, args.app, name, against)
        if new == text:
            print(f"{args.app}: in step")
            return 0
        if args.check:
            print(f"{args.app}: README.md would change")
            return 1
        Path(args.file).write_bytes(new.encode("utf-8"))
        print(f"{args.app}: written")
        return 0
    except (ReadmeError, OSError) as error:
        print(f"::error::{error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
