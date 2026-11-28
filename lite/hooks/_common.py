"""Shared helpers for Longhaul hooks. Standard library only."""
import json, os, sys, time


def read_input():
    try:
        return json.load(sys.stdin)
    except Exception:
        return {}


def state_dir(data):
    """Per-project state lives in <project>/.longhaul/ (add it to .gitignore)."""
    root = os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd()
    d = os.path.join(root, ".longhaul")
    os.makedirs(d, exist_ok=True)
    return d


def load_json(path, default):
    try:
        with open(path) as f:
            return json.load(f)
    except Exception:
        return default


def save_json(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f, indent=2)
    os.replace(tmp, path)  # atomic: a crash never leaves half a file


def emit(obj):
    sys.stdout.write(json.dumps(obj))
    sys.exit(0)


def now():
    return time.strftime("%Y-%m-%d %H:%M")
