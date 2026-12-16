import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from github_api import ORG, ApiError
from manifest import MIN_SDK, PRESETS

ANDROID_MARKER = "android/build.gradle.kts"
FORM_FACTORS = ["desktop", "tablet", "phone"]
DESKTOP_AGENTS = ["claude-code", "codex", "opencode", "grok-build", "cursor", "antigravity", "ollama"]
ANDROID_AGENTS = ["providers", "ollama"]
MENUS = {"macos": "global", "linux": "titlebar", "windows": "titlebar", "linux_desktop_titlebar_setting": True}


def android_extra(entry):
    return any(isinstance(x, dict) and x.get("name") == "android" and x.get("android") is not False for x in entry.get("extras") or [])


def android_tree(gh, repo, tag):
    try:
        return gh.file_at(f"{ORG}/{repo}", ANDROID_MARKER, tag) is not None
    except ApiError as error:
        if error.status == 0 or error.status >= 500:
            raise
        return False


def mcp_command(declared, launch, launcher):
    for source in (declared, launch):
        program = source.get("command") or source.get("binary")
        args = source.get("args") or []
        if isinstance(program, list) and program and all(isinstance(p, str) for p in program):
            return list(program)
        if isinstance(program, str) and program and isinstance(args, list) and all(isinstance(a, str) for a in args):
            return [program, *args]
    return [launcher, "mcp"]


def transport(doc):
    found = ((doc or {}).get("mcp") or {}).get("transports") or []
    return "http" if found and "stdio" not in found else "stdio"


def obj(value, key):
    found = value.get(key) if isinstance(value, dict) else None
    return found if isinstance(found, dict) else {}


def of(entry, launcher, release, form_app, doc, on_android):
    registry_agents = entry.get("agents") or {}
    app_agents = obj(form_app, "agents")
    app_mcp = obj(app_agents, "mcp")
    app_skills = obj(app_agents, "skills")
    launch = obj(registry_agents, "mcp_launch")
    platforms = (doc or {}).get("platforms") or {}
    android = platforms.get("android") if on_android else None
    available = app_mcp["available"] if isinstance(app_mcp.get("available"), bool) else bool(registry_agents.get("mcp"))
    providers = platforms.get("providers") or {"presets": list(PRESETS), "custom": True}
    return {
        "android": {
            "available": on_android,
            "apk": f"{entry['app']}-{release['version']}-android-arm64.apk" if on_android else None,
            "package": entry["catalog"].get("identifier") or None,
            "min_sdk": android["min_sdk"] if android else MIN_SDK,
            "form_factors": [f for f in FORM_FACTORS if f in android["form_factors"]] if android else (list(FORM_FACTORS) if on_android else []),
        },
        "mcp": {
            "available": available,
            "command": mcp_command(app_mcp, launch, launcher) if available else [],
            "transport": transport(doc),
            "android": android["mcp"] if android and available else "none",
        },
        "skills": {
            "path": str(app_skills.get("root") or registry_agents.get("skills") or ""),
            "android": android["skills"] if android else "none",
        },
        "providers": {"presets": [p for p in PRESETS if p in providers["presets"]], "custom": providers["custom"]},
        "assistant": dict(platforms.get("assistant") or {"available": True, "default_enabled": False}),
        "dock": {
            "desktop": list(platforms["desktop"]["agents"] if "desktop" in platforms else DESKTOP_AGENTS),
            "android": list(android["agents"]) if android else (list(ANDROID_AGENTS) if on_android else []),
        },
        "menus": dict(platforms.get("menus") or MENUS),
        "formslot": {"bundled_on_android": bool(android and android["formslot"])},
    }
