"""Tests for telemetry classes, organizations, HSTS preload lookup, cookies and the schema."""
import unittest

from isurvey.analyze import is_telemetry, load_organizations, parse_set_cookie
from isurvey.fields import NAMES, json_schema
from isurvey.hstscheck import load_entries, lookup


def entry(url, rt="xhr", status=200, size=10):
    return {"request": {"url": url, "method": "GET"}, "_resourceType": rt,
            "response": {"status": status, "content": {"size": size}}}


class TelemetryTests(unittest.TestCase):
    def test_ping(self):
        self.assertTrue(is_telemetry(entry("https://a.example/x", rt="ping"))[0])

    def test_collector_path(self):
        self.assertTrue(is_telemetry(entry("https://www.google.com/gen_204?atyp=i"))[0])
        self.assertTrue(is_telemetry(entry("https://region1.google-analytics.com/g/collect?v=2"))[0])

    def test_empty_204(self):
        self.assertTrue(is_telemetry(entry("https://a.example/whatever", status=204, size=0))[0])

    def test_script_is_not_telemetry(self):
        self.assertFalse(is_telemetry(entry("https://a.example/analytics/app.js", rt="script"))[0])
        self.assertFalse(is_telemetry(entry("https://a.example/api/search?q=x"))[0])


class OrganizationTests(unittest.TestCase):
    def test_google(self):
        o = load_organizations()
        self.assertEqual(o["gstatic.com"], o["google.com"])
        self.assertEqual(o["fbcdn.net"], o["facebook.com"])


class HstsPreloadTests(unittest.TestCase):
    LIST = """// comment
{ "entries": [
  { "name": "dev", "policy": "public-suffix", "mode": "force-https", "include_subdomains": true },
  { "name": "mail.example.com", "policy": "custom", "mode": "force-https", "include_subdomains": true },
  { "name": "exact.example.org", "policy": "custom", "mode": "force-https" },
  { "name": "pinned.example.net", "policy": "custom", "pins": "x" }
]}"""

    def test_lookup(self):
        e = load_entries(self.LIST)
        self.assertTrue(lookup(e, "web.dev")["preloaded"])
        self.assertTrue(lookup(e, "a.mail.example.com")["preloaded"])
        self.assertFalse(lookup(e, "example.com")["preloaded"])
        self.assertTrue(lookup(e, "exact.example.org")["preloaded"])
        self.assertFalse(lookup(e, "sub.exact.example.org")["preloaded"])
        self.assertFalse(lookup(e, "pinned.example.net")["preloaded"])


class CookieTests(unittest.TestCase):
    def test_parse(self):
        n, a = parse_set_cookie("NID=abc; expires=Wed, 16-Jun-2027 17:51:38 GMT; path=/; domain=.google.com; HttpOnly")
        self.assertEqual(n, "NID")
        self.assertNotIn("secure", a)
        self.assertNotIn("samesite", a)
        self.assertEqual(a["domain"], ".google.com")


class SchemaTests(unittest.TestCase):
    def test_schema_covers_fields(self):
        s = json_schema()
        self.assertEqual(set(s["required"]), set(NAMES))
        for name, p in s["properties"].items():
            self.assertIn("x-unit", p, name)
            self.assertIn("x-evidence", p, name)
            self.assertTrue(p["description"], name)


class SiteFieldTests(unittest.TestCase):
    """Regression: site must be the list entry, not the domain the page redirected to."""
    def test_site_is_list_entry_after_offsite_redirect(self):
        import json, tempfile
        from pathlib import Path
        from isurvey.analyze import analyze_site, load_organizations, load_signatures
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "0004-amazonaws.com"
            d.mkdir()
            (d / "meta.json").write_text(json.dumps({"n": 4, "input_url": "https://amazonaws.com/", "ok": True, "status": 200,
                                                     "final_url": "https://aws.amazon.com/", "main_headers": {}, "page": {}}))
            (d / "site.json").write_text("{}")
            r = analyze_site(d, load_signatures(), load_organizations(), "test")
        self.assertEqual(r["site"], "amazonaws.com")
        self.assertEqual(r["final_host"], "aws.amazon.com")
        self.assertEqual(r["final_registrable_domain"], "amazon.com")
        self.assertTrue(r["offsite_redirect"])

    def test_started_time_in_chicago(self):
        from isurvey.compare import started_ct
        self.assertEqual(started_ct("2026-12-15T19:12:53+00:00"), "Dec 15, 2026 1:12 PM CST (19:12 UTC)")


class RedactTests(unittest.TestCase):
    def test_default_off(self):
        from isurvey.config import load_config
        self.assertFalse(load_config()["runner"]["redact_exit_ip"])

    def test_redaction_applied(self):
        from isurvey.config import apply_redaction
        survey = {"network_exit": {"ip": "203.0.113.9", "city": "Austin", "country": "United States", "asn": "AS7922"},
                  "host": {"hostname": "home-box", "cpus": 4}}
        apply_redaction(survey, {"runner": {"redact_exit_ip": True}})
        self.assertIsNone(survey["network_exit"]["ip"])
        self.assertIsNone(survey["network_exit"]["city"])
        self.assertEqual(survey["network_exit"]["asn"], "AS7922")
        self.assertIsNone(survey["host"]["hostname"])

    def test_redaction_off_keeps_values(self):
        from isurvey.config import apply_redaction
        survey = {"network_exit": {"ip": "203.0.113.9"}, "host": {"hostname": "x"}}
        apply_redaction(survey, {"runner": {"redact_exit_ip": False}})
        self.assertEqual(survey["network_exit"]["ip"], "203.0.113.9")


if __name__ == "__main__":
    unittest.main()
