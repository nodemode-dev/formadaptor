import argparse
import copy
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from github_api import ORG, ApiError

PATH = "agents/manifest.json"
FORMAT = "form-agent-manifest"
VERSION = 1
NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$")
HOST_API = re.compile(r"^(0|[1-9][0-9]*)(\.(0|[1-9][0-9]*)){0,2}$")
TRANSPORTS = {"stdio", "http"}
POSITIONS = {"left", "right", "bottom", "floating"}
TOP = {"format", "version", "app", "mcp", "skills", "dock", "extensions"}
PRESETS = ("opencode-zen", "opencode-go", "anthropic", "openai", "xai", "google", "openrouter", "ollama", "lmstudio")
DESKTOP_AGENTS = ("claude-code", "codex", "opencode", "grok-build", "cursor", "antigravity", "ollama", "providers")
ANDROID_AGENTS = ("claude-code", "codex", "opencode", "grok-build", "ollama", "providers")
FORM_FACTORS = ("desktop", "tablet", "phone")
MCP_ANDROID = ("termux", "none", "in-app")
SKILLS_ANDROID = ("termux", "none")
MENU_SYSTEMS = ("macos", "linux", "windows")
MIN_SDK = 34


class Problems(list):
    """Every problem found. `refused` is set by a wrong type or another app's manifest; the rest leaves the good parts usable."""

    refused = False

    def refuse(self, message):
        self.append(message)
        self.refused = True


def take(obj, key, check, *args):
    if key not in obj:
        return
    value = check(obj[key], *args)
    if value is None:
        del obj[key]
    else:
        obj[key] = value


def listing(value, message, problems):
    if isinstance(value, list) and all(isinstance(v, str) for v in value):
        return True
    problems.refuse(message)
    return False


def names(value, where, problems):
    if not listing(value, f"{where} must be a list of names", problems):
        return None
    good = [v for v in value if NAME.match(v)]
    if len(good) != len(value):
        problems.append(f"{where} must be a list of names")
    if len(set(good)) != len(good):
        problems.append(f"{where} lists a name twice")
    return list(dict.fromkeys(good))


def exact(value, keys, where, problems, optional=frozenset()):
    if not isinstance(value, dict):
        problems.refuse(f"{where} must be an object")
        return False
    for k in sorted(set(value) - keys - optional):
        problems.append(f"{where}.{k} is not a manifest field")
        del value[k]
    for k in sorted(keys - set(value)):
        problems.append(f"{where}.{k} is missing")
    return True


def block(value, keys, where, problems, optional=frozenset()):
    return value if exact(value, keys, where, problems, optional) else None


def dispatch_rows(dispatch, tools, problems):
    if not isinstance(dispatch, list):
        problems.refuse("mcp.dispatch must be a non-empty list, or left out")
        return None
    if not dispatch:
        problems.append("mcp.dispatch must be a non-empty list, or left out")
    seen, rows = set(), []
    for i, row in enumerate(dispatch):
        where = f"mcp.dispatch[{i}]"
        if not exact(row, {"tool", "reaches"}, where, problems) or not {"tool", "reaches"} <= set(row):
            continue
        tool, reaches = row["tool"], row["reaches"]
        good = False
        if not isinstance(tool, str):
            problems.refuse(f"{where}.tool must be a name")
        elif not NAME.match(tool):
            problems.append(f"{where}.tool must be a name")
        elif tool not in tools:
            problems.append(f"{where}.tool names {tool!r}, which is not in mcp.tools")
        elif tool in seen:
            problems.append(f"{where}.tool {tool!r} is listed twice")
        else:
            seen.add(tool)
            good = True
        if not isinstance(reaches, int) or isinstance(reaches, bool):
            problems.refuse(f"{where}.reaches must be a whole number of at least 1")
        elif reaches < 1:
            problems.append(f"{where}.reaches must be a whole number of at least 1")
        elif good:
            rows.append(row)
    return rows or None


def launch_block(launch, problems):
    """mcp.launch: how an installed copy starts its stdio MCP server, the same rules as formcompiler's agents.mcp_launch."""
    if not exact(launch, set(), "mcp.launch", problems, {"binary", "command", "args"}):
        return None
    binary, command = launch.get("binary"), launch.get("command")
    if (binary is None) == (command is None):
        problems.append("mcp.launch names exactly one of binary or command")
    for key, value in (("binary", binary), ("command", command)):
        if value is not None and not isinstance(value, str):
            problems.refuse(f"mcp.launch.{key} must be a string")
    if isinstance(binary, str) and not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9._-]{0,127}", binary):
        problems.append("mcp.launch.binary must be a plain program name, for example formcut-engine, that FormPortal finds inside the installed app")
    if isinstance(command, str) and (not command.strip() or command.startswith("/") or ".." in Path(command).parts):
        problems.append("mcp.launch.command must be a path inside the installed app, relative to form-app.json")
    take(launch, "args", lambda args: args if listing(args, "mcp.launch.args must be a list of strings", problems) else None)
    return launch


def choice(value, allowed, where, problems):
    message = f"{where} must be one of {', '.join(allowed)}"
    if not isinstance(value, str):
        problems.refuse(message)
    elif value not in allowed:
        problems.append(message)
    else:
        return value
    return None


def picks(value, allowed, where, problems, message=None):
    message = message or f"{where} must list {', '.join(allowed)}, each at most once"
    if not listing(value, message, problems):
        return None
    good = list(dict.fromkeys(v for v in value if v in allowed))
    if len(good) != len(value):
        problems.append(message)
    return good


def flag(value, where, problems):
    if isinstance(value, bool):
        return value
    problems.refuse(f"{where} must be true or false")
    return None


def min_sdk(value, problems):
    message = f"platforms.android.min_sdk must be a whole number of at least {MIN_SDK}"
    if not isinstance(value, int) or isinstance(value, bool):
        problems.refuse(message)
    elif value < MIN_SDK:
        problems.append(message)
    else:
        return value
    return None


def android_block(value, problems):
    if not exact(value, {"form_factors", "min_sdk", "mcp", "skills", "agents", "formslot"}, "platforms.android", problems):
        return None
    take(value, "form_factors", picks, FORM_FACTORS, "platforms.android.form_factors", problems)
    take(value, "min_sdk", min_sdk, problems)
    take(value, "mcp", choice, MCP_ANDROID, "platforms.android.mcp", problems)
    take(value, "skills", choice, SKILLS_ANDROID, "platforms.android.skills", problems)
    take(value, "agents", picks, ANDROID_AGENTS, "platforms.android.agents", problems)
    take(value, "formslot", flag, "platforms.android.formslot", problems)
    return value


def platforms_block(platforms, problems):
    if not exact(platforms, set(), "platforms", problems, {"android", "desktop", "providers", "assistant", "menus"}):
        return None
    take(platforms, "android", android_block, problems)
    take(platforms, "desktop", block, {"agents"}, "platforms.desktop", problems)
    take(platforms.get("desktop", {}), "agents", picks, DESKTOP_AGENTS, "platforms.desktop.agents", problems)
    take(platforms, "providers", block, {"presets", "custom"}, "platforms.providers", problems)
    take(platforms.get("providers", {}), "presets", picks, PRESETS, "platforms.providers.presets", problems)
    take(platforms.get("providers", {}), "custom", flag, "platforms.providers.custom", problems)
    take(platforms, "assistant", block, {"available", "default_enabled"}, "platforms.assistant", problems)
    for key in ("available", "default_enabled"):
        take(platforms.get("assistant", {}), key, flag, f"platforms.assistant.{key}", problems)
    take(platforms, "menus", block, {*MENU_SYSTEMS, "linux_desktop_titlebar_setting"}, "platforms.menus", problems)
    menus = platforms.get("menus", {})
    take(menus, "macos", choice, ("global", "none"), "platforms.menus.macos", problems)
    take(menus, "linux", choice, ("titlebar", "native", "none"), "platforms.menus.linux", problems)
    take(menus, "windows", choice, ("titlebar", "native", "none"), "platforms.menus.windows", problems)
    take(menus, "linux_desktop_titlebar_setting", flag, "platforms.menus.linux_desktop_titlebar_setting", problems)
    return platforms


def mcp_block(mcp, problems):
    if mcp is None or not exact(mcp, {"tools", "read_only", "approval_gated", "transports"}, "mcp", problems, {"dispatch", "launch"}):
        return mcp
    take(mcp, "tools", names, "mcp.tools", problems)
    tools = set(mcp.get("tools", []))
    take(mcp, "dispatch", dispatch_rows, tools, problems)
    take(mcp, "launch", launch_block, problems)
    for key in ("read_only", "approval_gated"):
        take(mcp, key, names, f"mcp.{key}", problems)
        for name in mcp.get(key, []):
            if name not in tools:
                problems.append(f"mcp.{key} names {name!r}, which is not in mcp.tools")
        if key in mcp:
            mcp[key] = [n for n in mcp[key] if n in tools]
    take(mcp, "transports", picks, ("http", "stdio"), "mcp.transports", problems, "mcp.transports must list one or both of stdio and http")
    if mcp.get("transports") == []:
        problems.append("mcp.transports must list one or both of stdio and http")
        del mcp["transports"]
    return mcp


def skill_rows(skills, problems):
    if not isinstance(skills, list):
        problems.refuse("skills must be a list")
        return None
    seen, rows = set(), []
    for i, skill in enumerate(skills):
        if not exact(skill, {"name", "sub_skills"}, f"skills[{i}]", problems):
            continue
        name = skill.get("name")
        take(skill, "sub_skills", names, f"skills[{i}].sub_skills", problems)
        if "name" not in skill:
            continue
        if not isinstance(name, str):
            problems.refuse(f"skills[{i}].name must be a name")
        elif not NAME.match(name):
            problems.append(f"skills[{i}].name must be a name")
        elif name in seen:
            problems.append(f"skills[{i}].name {name!r} is listed twice")
        else:
            seen.add(name)
            rows.append(skill)
    return rows


def dock_block(dock, problems):
    if not exact(dock, {"present", "positions", "tabs"}, "dock", problems):
        return None
    take(dock, "present", flag, "dock.present", problems)
    take(dock, "positions", picks, POSITIONS, "dock.positions", problems, "dock.positions must list left, right, bottom or floating, each once")
    take(dock, "tabs", names, "dock.tabs", problems)
    return dock


def host_api(value, problems):
    message = "extensions.host_api must be a version such as 1 or 1.2"
    if not isinstance(value, str):
        problems.refuse(message)
    elif not HOST_API.match(value):
        problems.append(message)
    else:
        return value
    return None


def reading(doc, app=None):
    """What a manifest gives and every problem in it: (the good parts, or None when it is refused, problems)."""
    problems = Problems()
    doc = copy.deepcopy(doc)
    if not exact(doc, TOP, "manifest", problems, {"platforms"}):
        return None, list(problems)
    take(doc, "platforms", platforms_block, problems)
    if "format" in doc and doc["format"] != FORMAT:
        problems.refuse(f"format must be {FORMAT!r}")
    if "version" in doc and (doc["version"] != VERSION or isinstance(doc["version"], bool)):
        problems.refuse(f"version must be {VERSION}")
    if app is not None and "app" in doc and doc["app"] != app:
        message = f"app is {doc['app']!r}, the registry name is {app!r}"
        if isinstance(doc["app"], str) and doc["app"].lower() == app.lower():
            problems.append(message)
        else:
            problems.refuse(message)
    if "mcp" in doc:
        doc["mcp"] = mcp_block(doc["mcp"], problems)
    take(doc, "skills", skill_rows, problems)
    take(doc, "dock", dock_block, problems)
    if doc.get("extensions") is not None:
        take(doc, "extensions", block, {"host_api"}, "extensions", problems)
        take(doc.get("extensions", {}), "host_api", host_api, problems)
        if doc.get("extensions") == {}:
            del doc["extensions"]
    return None if problems.refused else doc, list(problems)


def problems_of(doc, app=None):
    return reading(doc, app)[1]


def mcp_counts(mcp):
    found = {"tools": len(mcp["tools"])}
    for key in ("read_only", "approval_gated"):
        if key in mcp:
            found[key] = len(mcp[key])
    if "transports" in mcp:
        found["transports"] = sorted(mcp["transports"])
    if "dispatch" in mcp:
        found["dispatch"] = [{"tool": row["tool"], "reaches": row["reaches"]} for row in mcp["dispatch"]]
    return found


def counts(doc):
    found = {}
    if "mcp" in doc and (doc["mcp"] is None or "tools" in doc["mcp"]):
        found["mcp"] = None if doc["mcp"] is None else mcp_counts(doc["mcp"])
    if "skills" in doc:
        found["skills"] = {
            "count": len(doc["skills"]),
            "sub_skills": sum(len(s.get("sub_skills", [])) for s in doc["skills"]),
            "names": [s["name"] for s in doc["skills"]],
        }
    if "dock" in doc:
        dock = doc["dock"]
        found["dock"] = {k: dock[k] for k in ("present", "positions") if k in dock}
        if "tabs" in dock:
            found["dock"]["tabs"] = len(dock["tabs"])
    if "extensions" in doc:
        found["extensions"] = None if doc["extensions"] is None else {"host_api": doc["extensions"]["host_api"]}
    return found


def read(gh, repo, tag, app):
    doc = read_doc(gh, repo, tag, app)
    return None if doc is None else counts(doc)


def read_doc(gh, repo, tag, app):
    try:
        text = gh.file_at(f"{ORG}/{repo}", PATH, tag)
    except ApiError as error:
        if error.status in (0, 403, 429) or error.status >= 500:
            raise
        print(f"::warning::{app} {tag}: {PATH} could not be read ({error.status}); its counts are left out")
        return None
    if text is None:
        return None
    try:
        doc = json.loads(text)
    except ValueError:
        print(f"::warning::{app} {tag}: {PATH} is not JSON; its counts are left out")
        return None
    good, found = reading(doc, app)
    if found:
        kept = "its counts are left out" if good is None else "what is right in it is used"
        print(f"::warning::{app} {tag}: {PATH} does not follow the schema ({'; '.join(found)}); {kept}")
    return good


def main():
    parser = argparse.ArgumentParser(description="check an app's agents/manifest.json against formadaptor's schema")
    parser.add_argument("command", choices=["check", "counts"])
    parser.add_argument("file")
    parser.add_argument("--app", help="the registry name the manifest must carry")
    args = parser.parse_args()
    try:
        doc = json.loads(Path(args.file).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        sys.exit(f"manifest: {args.file}: {error}")
    good, found = reading(doc, args.app)
    refused = good is None or (args.command == "check" and found)
    for problem in found:
        print(f"::{'error' if refused else 'warning'}::{args.file}: {problem}", file=sys.stdout if refused else sys.stderr)
    if refused:
        return 1
    if args.command == "counts":
        print(json.dumps(counts(good), indent=2))
    else:
        print(f"manifest: {args.file} follows {FORMAT} version {VERSION}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
