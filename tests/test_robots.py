"""Robots.txt matching (RFC 9309)."""
import unittest

from isurvey.sitefetch import robots_decision

GOOGLE_LIKE = """User-agent: *
User-agent: Yandex
Disallow: /search
Allow: /search/about
Disallow: /?
Allow: /?hl=
Disallow: /*.pdf$

User-agent: InternetSurveys
Disallow: /private
"""


class RobotsTests(unittest.TestCase):
    def test_root_allowed_despite_query_rule(self):
        self.assertTrue(robots_decision(GOOGLE_LIKE, "https://g.example/", "Other")[0])

    def test_query_rule(self):
        self.assertFalse(robots_decision(GOOGLE_LIKE, "https://g.example/?q=1", "Other")[0])
        self.assertTrue(robots_decision(GOOGLE_LIKE, "https://g.example/?hl=en", "Other")[0])

    def test_longest_match(self):
        self.assertTrue(robots_decision(GOOGLE_LIKE, "https://g.example/search/about", "Other")[0])
        self.assertFalse(robots_decision(GOOGLE_LIKE, "https://g.example/search?q=x", "Other")[0])

    def test_wildcard_and_end(self):
        self.assertFalse(robots_decision(GOOGLE_LIKE, "https://g.example/a/b.pdf", "Other")[0])
        self.assertTrue(robots_decision(GOOGLE_LIKE, "https://g.example/a/b.pdf?x", "Other")[0])

    def test_own_group_used(self):
        self.assertTrue(robots_decision(GOOGLE_LIKE, "https://g.example/search", "InternetSurveys")[0])
        self.assertFalse(robots_decision(GOOGLE_LIKE, "https://g.example/private/x", "InternetSurveys")[0])

    def test_disallow_all(self):
        self.assertFalse(robots_decision("User-agent: *\nDisallow: /\n", "https://x.example/", "A")[0])


if __name__ == "__main__":
    unittest.main()
