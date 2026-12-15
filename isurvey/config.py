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
        # Home runners: set true to drop the exact exit IP, city and machine hostname
        # from survey.json. Country, region and network (ASN) are kept because they
        # matter for reading results.
        "redact_exit_ip": False,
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


def redact_exit(exit_info: dict) -> dict:
    """Copy of an exit lookup with the IP address and city removed (for redact_exit_ip)."""
    out = dict(exit_info or {})
    for k in ("ip", "city"):
        if out.get(k) is not None:
            out[k] = None
    out["redacted"] = ["ip", "city"]
    return out


def apply_redaction(survey: dict, cfg: dict) -> dict:
    """Apply runner.redact_exit_ip to a survey record (in place) and return it."""
    if cfg.get("runner", {}).get("redact_exit_ip"):
        survey["network_exit"] = redact_exit(survey.get("network_exit"))
        survey.setdefault("host", {})["hostname"] = None
        for r in survey.get("resumed", []):
            r.pop("ip", None)
    return survey
