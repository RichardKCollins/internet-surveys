"""Vendor-aware challenge detection, on fixture HTML (tests/fixtures/)."""
import re
import unittest
from pathlib import Path

from isurvey.analyze import challenge_details, classify_challenge

FX = Path(__file__).resolve().parent / "fixtures"


def run(name, status, headers=None, watch=None, text=None):
    html = (FX / name).read_text()
    text = text if text is not None else re.sub(r"<[^>]+>", " ", html)
    meta = {"ok": True, "status": status, "main_headers": headers or {}}
    if watch:
        meta["challenge_watch"] = watch
    ch = classify_challenge(meta, html, len(text.strip()), {}, 3)
    return ch, challenge_details(meta, html, text, ch, headers or {})


class ChallengeVendorTests(unittest.TestCase):
    def test_cloudflare_managed_turnstile(self):
        ch, d = run("cloudflare_challenge.html", 403, {"server": "cloudflare", "cf-ray": "8f1a2b3c4d5e6f70-ORD"})
        self.assertEqual(ch["value"], "cloudflare-challenge")
        self.assertEqual(d["challenge_vendor"], "Cloudflare")
        self.assertIn("Turnstile", d["challenge_type"])
        self.assertEqual(d["challenge_ray_id"]["id"], "8f1a2b3c4d5e6f70")
        self.assertFalse(d["challenge_cleared"])
        self.assertGreater(d["vendor_branding_text_share"], 0)

    def test_cloudflare_1020(self):
        ch, d = run("cloudflare_1020.html", 403, {"server": "cloudflare"})
        self.assertEqual(d["challenge_vendor"], "Cloudflare")
        self.assertEqual(d["challenge_type"], "block-page (error 1020)")
        self.assertEqual(d["challenge_ray_id"]["id"], "8f00aa11bb22cc33")

    def test_akamai(self):
        ch, d = run("akamai_block.html", 403, {"server": "AkamaiGHost"})
        self.assertEqual(d["challenge_vendor"], "Akamai")
        self.assertEqual(d["challenge_ray_id"]["id"], "18.6f3c1b17.1765900000.2a1b3c4d")

    def test_datadome(self):
        ch, d = run("datadome.html", 403, {"server": "DataDome"})
        self.assertEqual(d["challenge_vendor"], "DataDome")
        self.assertEqual(d["challenge_ray_id"]["id"], "AHrlqAAAAAMAabc==")

    def test_cleared_interstitial(self):
        ch, d = run("cloudflare_challenge.html", 200, {"server": "cloudflare"},
                    watch={"first_seen_s": 2.1, "markers": ["cloudflare"], "cleared_s": 6.4, "polls": 4})
        self.assertTrue(d["challenge_cleared"])
        self.assertEqual(d["challenge_held_ms"], 6400)

    def test_no_challenge(self):
        meta = {"ok": True, "status": 200, "main_headers": {}}
        ch = classify_challenge(meta, "<p>news</p>", 5000, {}, 40)
        d = challenge_details(meta, "<p>news</p>", "news", ch, {})
        self.assertIsNone(d["challenge_vendor"])
        self.assertIsNone(d["challenge_cleared"])


    def test_not_loaded_no_public_dns(self):
        meta = {"ok": False, "error": "net::ERR_CONNECTION_CLOSED", "dns_public": {"has_address": False}}
        ch = classify_challenge(meta, "", 0, {}, 0)
        self.assertEqual(ch["value"], "not-loaded")
        self.assertIn("public DNS has no A/AAAA address for the host", ch["evidence"])


    def test_robots_skip_is_not_a_challenge(self):
        meta = {"ok": False, "skipped": "robots", "reason": "disallowed by robots.txt (Disallow: /)"}
        ch = classify_challenge(meta, "", 0, {}, 0)
        self.assertEqual(ch["value"], "n/a")


if __name__ == "__main__":
    unittest.main()
