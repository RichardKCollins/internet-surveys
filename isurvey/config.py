"""Load runner configuration (TOML). Command-line flags override it."""
import tomllib
from pathlib import Path

DEFAULTS = {
    "runner": {
        "name": "unnamed-runner",
        "machine": "",
        "network": "",
        "location": "",
        "notes": "",
    },
    "crawl": {
        "concurrency": 2,
        "nav_timeout_s": 30,
        "load_timeout_s": 20,
        "idle_timeout_s": 10,
        "settle_s": 2,
        "viewport_width": 1366,
        "viewport_height": 768,
        "retries": 1,
        "respect_robots": True,
        "robots_unreachable": "allow",
        "user_agent_suffix": "",
        "save_html": True,
        "save_text": True,
        "save_screenshot": True,
        "js_coverage": True,
        "challenge_wait_s": 20,
    },
}


def load_config(path=None) -> dict:
    cfg = {k: dict(v) for k, v in DEFAULTS.items()}
    if path:
        with open(Path(path), "rb") as f:
            user = tomllib.load(f)
        for section, values in user.items():
            cfg.setdefault(section, {}).update(values)
    return cfg
