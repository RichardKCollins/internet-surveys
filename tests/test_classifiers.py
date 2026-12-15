"""Unit tests for the rule-based classifiers. Run: python -m pytest -q  (or python -m unittest)"""
import unittest

from isurvey.analyze import (classify_challenge, classify_consent, classify_wall, detect_technologies,
                             is_accessible_for_free_false, load_signatures)

SIGS = load_signatures()


def techs(urls=(), headers=None, cookies=(), html="", globals_=(), meta=None):
    return detect_technologies(SIGS, list(urls), headers or {}, list(cookies), html, set(globals_), meta or {})


class TechTests(unittest.TestCase):
    def test_wordpress_generator(self):
        t = techs(meta={"generator": "WordPress 6.5"})
        self.assertIn("WordPress", t)

    def test_onetrust_by_url(self):
        t = techs(urls=["https://cdn.cookielaw.org/scripttemplates/otSDKStub.js"])
        self.assertIn("OneTrust", t)
        self.assertEqual(t["OneTrust"]["confidence"], "high")

    def test_cloudflare_header(self):
        self.assertIn("Cloudflare", techs(headers={"server": "cloudflare", "cf-ray": "x"}))

    def test_nothing(self):
        self.assertEqual(techs(html="<p>hello</p>"), {})


class ConsentTests(unittest.TestCase):
    def test_banner_with_vendor(self):
        t = techs(urls=["https://cdn.cookielaw.org/x.js"])
        r = classify_consent("We use cookies to improve your experience. Accept all cookies", t, False)
        self.assertEqual((r["value"], r["confidence"]), ("banner", "high"))

    def test_vendor_without_text_is_unclear(self):
        t = techs(urls=["https://consent.cookiebot.com/uc.js"])
        self.assertEqual(classify_consent("Welcome to our shop", t, False)["value"], "unclear")

    def test_none(self):
        r = classify_consent("A plain page about rivers.", {}, False)
        self.assertEqual((r["value"], r["confidence"]), ("none", "high"))


class ChallengeTests(unittest.TestCase):
    def test_cloudflare(self):
        meta = {"ok": True, "status": 403, "main_headers": {"server": "cloudflare"}}
        r = classify_challenge(meta, "<html><title>Just a moment...</title>", 40, {}, 5)
        self.assertEqual((r["value"], r["confidence"]), ("cloudflare-challenge", "high"))

    def test_datadome(self):
        meta = {"ok": True, "status": 403}
        r = classify_challenge(meta, "<script>var dd={'host':'geo.captcha-delivery.com'}<\/script>", 0, {}, 3)
        self.assertEqual(r["value"], "datadome-captcha")

    def test_unknown_403(self):
        r = classify_challenge({"ok": True, "status": 403, "main_headers": {}}, "<html>Forbidden</html>", 9, {}, 1)
        self.assertEqual(r["value"], "blocked-unknown")

    def test_normal(self):
        r = classify_challenge({"ok": True, "status": 200}, "<html><p>news</p></html>", 5000, {}, 50)
        self.assertEqual(r["value"], "none")


class WallTests(unittest.TestCase):
    def test_login_redirect(self):
        meta = {"input_url": "https://example.com/", "final_url": "https://example.com/login?next=/",
                "page": {"text_chars": 400, "password_inputs_visible": 1}}
        self.assertEqual(classify_wall(meta, "Email Password Log in", {}, False)["value"], "login-wall")

    def test_paywall_jsonld(self):
        self.assertTrue(is_accessible_for_free_false(['{"@type":"NewsArticle","isAccessibleForFree":false}']))
        meta = {"input_url": "https://n.example/a", "final_url": "https://n.example/a",
                "page": {"text_chars": 3000, "jsonld": ['{"isAccessibleForFree": "False"}']}}
        self.assertEqual(classify_wall(meta, "story text", {}, False)["value"], "paywall")

    def test_open(self):
        meta = {"input_url": "https://e.org/", "final_url": "https://e.org/", "page": {"text_chars": 9000}}
        self.assertEqual(classify_wall(meta, "Articles and data", {}, False)["value"], "open")


if __name__ == "__main__":
    unittest.main()
