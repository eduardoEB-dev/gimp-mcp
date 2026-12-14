"""Context profile: turn THIS REPO's Claude skills + OpenCode (Qwen) MCP servers on/off per kind of work.
Usage: python -I G:\\Blender\\blender-mcp\\Scripts\\profile.py <wf|blender|gimp|all|status>
Repo = the folder above Scripts\\. Skills: <repo>\\.claude\\skills (loaded only in this repo) <-> <repo>\\.claude\\skills-off.
Other repos: copy this file to <repo>\\Scripts\\ and edit PROFILES. OpenCode MCP config is global (one file for all repos).
  wf      = workflow cards (Qwen runs step.py): no skills, no MCP
  blender = Blender modeling: blender-* skills, blender MCP
  gimp    = GIMP work: no skills, gimp MCP
  all     = everything on (old behaviour)
  status  = show what is on, change nothing
Takes effect in the NEXT new chat (Claude Code / OpenCode read these at chat start).
Skills are moved, never deleted. Global ~/.claude/skills and synced claude.ai skills are not touched
(synced ones: claude.ai > Settings > Capabilities)."""
import json, os, shutil, sys

H = os.path.expanduser("~")
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ON, OFF = os.path.join(REPO, ".claude", "skills"), os.path.join(REPO, ".claude", "skills-off")
GLOBAL = os.path.join(H, ".claude", "skills")
OC = os.path.join(H, ".config", "opencode", "opencode.json")
KEEP = {"synced", ".trash"}  # never moved

PROFILES = {
    "wf":      {"skills": [], "mcp": []},
    "blender": {"skills": ["blender-*", "agent-context-efficiency"], "mcp": ["blender"]},
    "gimp":    {"skills": [], "mcp": ["gimp"]},
    "all":     {"skills": ["*"], "mcp": ["*"]},
}


def match(name, pats):
    return any(p == "*" or p == name or (p.endswith("*") and name.startswith(p[:-1])) for p in pats)


def skills(where):
    return sorted(d for d in os.listdir(where) if os.path.isdir(os.path.join(where, d)) and d not in KEEP) if os.path.isdir(where) else []


def status():
    print("repo:", REPO)
    g = skills(GLOBAL)
    if g: print("global skills (every repo, not managed here):", ", ".join(g))
    print("skills ON :", ", ".join(skills(ON)) or "(none)")
    print("skills OFF:", ", ".join(skills(OFF)) or "(none)")
    d = json.load(open(OC, encoding="utf-8"))
    print("opencode MCP:", ", ".join(f"{k}={'on' if v.get('enabled', True) else 'off'}" for k, v in d.get("mcp", {}).items()))


def apply(p):
    os.makedirs(OFF, exist_ok=True)
    want = PROFILES[p]
    for n in skills(ON):
        if not match(n, want["skills"]):
            if os.path.exists(os.path.join(OFF, n)): sys.exit(f"ERROR: {n} exists in both skills and skills-off: fix by hand")
            shutil.move(os.path.join(ON, n), os.path.join(OFF, n)); print("skill off:", n)
    for n in skills(OFF):
        if match(n, want["skills"]):
            if os.path.exists(os.path.join(ON, n)): sys.exit(f"ERROR: {n} exists in both skills and skills-off: fix by hand")
            shutil.move(os.path.join(OFF, n), os.path.join(ON, n)); print("skill on :", n)
    raw = open(OC, encoding="utf-8").read(); d = json.loads(raw)
    changed = False
    for k, v in d.get("mcp", {}).items():
        en = match(k, want["mcp"])
        if v.get("enabled", True) != en:
            v["enabled"] = en; changed = True; print(f"mcp {k}: {'on' if en else 'off'}")
    if changed:
        bak = OC + ".bak-profile"
        if not os.path.exists(bak): open(bak, "w", encoding="utf-8").write(raw)
        tmp = OC + ".tmp"; open(tmp, "w", encoding="utf-8").write(json.dumps(d, indent=2) + "\n"); os.replace(tmp, OC)
    print(f"PROFILE {p} set. Start a NEW chat for it to take effect.")


if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else "status"
    if a == "status": status()
    elif a in PROFILES: apply(a); status()
    else: sys.exit(__doc__)
