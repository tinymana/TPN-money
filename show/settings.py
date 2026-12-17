"""Everything you might want to change is in settings.json. This file only reads it. Keys live in .env, never here."""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT = {
    "block_minutes": 30,            # how long one programming block runs
    "buffer_minutes": 30,           # how much unseen, fully recorded material to keep ready
    "writer": "auto",               # auto: Claude writes when there's a key. off: the scripts in this folder, and the ones the show makes by itself
    "writer_model": "claude-haiku-5-5",    # the cheap one. claude-sonnet-5-5 writes better and costs twenty times as much
    "checker_model": "claude-haiku-5-5",
    "daily_usd": 0.25,             # the most Claude can spend in a day. Hard limit
    "new_segments_per_day": 0,      # 0: Claude only answers viewers. New episodes are written in the Claude app and arrive with updates
    "rerun_rest_hours": 10,         # how long before the same segment can air again, when there's a choice
    "captions": False,
    "speed": 1.0,                   # how fast the host talks, 0.85 to 1.15
    "mode": "auto",                 # auto: the channel runs itself. emergency: only the scripts in this folder
    "viewers": "auto",              # questions from chat. auto: clean ones air. approve: you approve each one. off
    "cooldown_minutes": 20,
    "queue_limit": 40,
    "chat_channel": "https://www.youtube.com/@watchtpn",
    "web_questions": "",            # the website's question box, when it's connected
    "demo": False,
}


def load(extra=None):
    D = {**DEFAULT, **(extra or {})}; s = dict(D)
    try:
        with open(os.path.join(ROOT, "settings.json"), encoding="utf-8") as f: s.update({k: v for k, v in json.load(f).items() if k in D})
    except (OSError, ValueError) as e: print("settings.json could not be read, using the usual settings:", e, flush=True)
    try:
        with open(os.path.join(ROOT, ".env"), encoding="utf-8-sig") as f:
            for line in f:
                k, _, v = line.strip().partition("=")
                if k and not k.startswith("#") and v.strip(): os.environ.setdefault(k.strip(), v.strip().strip('"'))
    except OSError: pass
    if os.environ.get("SHOW_DEMO") == "1": s["demo"] = True
    if os.environ.get("TPN_NO_SHARED_KEYS") != "1": shared()
    return s


def shared():
    """Keys already on this PC for another show: Claude's from REDACTED, YouTube's from Omar. A line for the key in this show's own .env always wins, even an empty one."""
    home = os.path.expanduser("~"); own = ""
    try:
        with open(os.path.join(ROOT, ".env"), encoding="utf-8-sig") as f: own = f.read()
    except OSError: pass
    for name, places in (("ANTHROPIC_API_KEY", (os.path.join(home, "redacted", ".env"),)), ("YOUTUBE_KEY", (os.path.join(home, "omar-voice", "settings.txt"), "D:\\omar-voice\\settings.txt"))):
        if os.environ.get(name) or any(x.strip().startswith(name + "=") for x in own.splitlines()): continue
        for p in places:
            try:
                with open(p, encoding="utf-8-sig", errors="replace") as f: v = next((x.split("=", 1)[1].strip().strip('"') for x in f if x.strip().startswith(name + "=")), "")
            except OSError: continue
            if re.fullmatch(r"[\w-]{20,300}", v): os.environ[name] = v; break


def control_key(name):
    """A key saved once in the TPN Control Center, shared by every show that needs it."""
    try:
        with open(os.path.join(os.path.expanduser("~"), "tpn-control", "keys.json"), encoding="utf-8") as f: return str(json.load(f).get(name) or "")
    except (OSError, ValueError, AttributeError): return ""


def keep(name, value):
    """Puts a key in .env, beside the show, and nowhere else."""
    p = os.path.join(ROOT, ".env"); L = []
    try:
        with open(p, encoding="utf-8-sig") as f: L = [x for x in f.read().splitlines() if not x.startswith(name + "=")]
    except OSError: pass
    with open(p + ".tmp", "w", encoding="utf-8") as f: f.write("\n".join(L + [f"{name}={value}"]) + "\n")
    os.replace(p + ".tmp", p); os.environ[name] = value


HOME = os.environ.get("SHOW_HOME") or os.path.join(ROOT, "showdata")
