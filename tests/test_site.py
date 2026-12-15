"""Check portfolio navigation without a web server or external requests."""

import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.elements = []

    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))


class SiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        page = Page()
        root = Path(__file__).resolve().parents[1]
        page.feed((root / "docs" / "index.html").read_text(encoding="utf-8"))
        page.close()
        cls.elements = page.elements
        cls.links = [attrs for tag, attrs in cls.elements if tag == "a"]

    def test_navigation_and_accessible_names_have_targets(self):
        ids = [attrs["id"] for _, attrs in self.elements if "id" in attrs]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertIn("#projects", [link["href"] for link in self.links])
        for _, attrs in self.elements:
            href = attrs.get("href", "")
            if href.startswith("#"):
                self.assertIn(href[1:], ids)
            for key in ("aria-labelledby", "aria-controls", "aria-describedby"):
                for target in attrs.get(key, "").split():
                    self.assertIn(target, ids)

    def test_external_links(self):
        for link in self.links:
            if link["href"].startswith("#"):
                continue
            url = urlsplit(link["href"])
            self.assertEqual(url.scheme, "https")
            self.assertTrue(url.hostname)
            if link.get("target") == "_blank":
                self.assertIn("noopener", link.get("rel", "").split())

    def test_featured_evidence_and_learning_index(self):
        links = [link["href"] for link in self.links]
        prefix = "https://github.com/jfrance167/"
        for target in (
            "automated-phishing-triage-toolkit/blob/main/samples/reports/credential-harvest.md",
            "siem-logging-pipeline#live-lab-evidence",
            "aws-cloudtrail-iam-detection-lab/blob/main/VALIDATION.md",
            "jfrance167/blob/main/LEARNING_INDEX.md",
        ):
            self.assertIn(prefix + target, links)
