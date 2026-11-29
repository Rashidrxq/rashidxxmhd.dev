import json
import unittest
from pathlib import Path
from html.parser import HTMLParser
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1] / "dist"
BASE = "https://rashidxxmhd-dev.vercel.app"
class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = []
        self.feed(path.read_text(encoding="utf-8"))
    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

class SEO(unittest.TestCase):
    def test_pages(self):
        for route in ("/", "/site/", "/profile/"):
            with self.subTest(route=route):
                p = ROOT / route.strip("/") / "index.html"
                html = p.read_text(encoding="utf-8")
                tags = Page(p).tags
                self.assertIn("Muhammed Rashid P P", html)
                self.assertEqual([a.get("href") for t,a in tags if t=="link" and a.get("rel")=="canonical"], [BASE+route])
                self.assertEqual(sum(t=="title" for t,a in tags), 1)
                self.assertTrue(any(t=="meta" and a.get("name")=="description" and a.get("content") for t,a in tags))
                self.assertFalse(any(t=="meta" and a.get("name","").lower() in ("robots","googlebot") and "noindex" in a.get("content","").lower() for t,a in tags))
                if route != "/profile/":
                    schema = json.loads(html.split('<script type="application/ld+json">')[1].split("</script>")[0])
                    self.assertEqual(schema["mainEntity"]["name"], "Muhammed Rashid P P")
    def test_verification_files(self):
        for name in ("google46556ef5a2f9f247.html", "google93c784f9a40c5fd6.html"):
            with self.subTest(name=name):
                self.assertEqual((ROOT/name).read_text(encoding="utf-8"), "google-site-verification: "+name)
    def test_discovery(self):
        robots = (ROOT/"robots.txt").read_text()
        self.assertIn("Sitemap: "+BASE+"/sitemap.xml", robots)
        self.assertNotIn("Disallow: /", robots)
        urls = ET.parse(ROOT/"sitemap.xml").findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")
        self.assertEqual({x.text for x in urls}, {BASE+r for r in ("/","/site/","/profile/")})
    def test_profile(self):
        html = (ROOT/"profile/index.html").read_text()
        cfg = json.loads((ROOT.parent/"portfolio.config.json").read_text())
        for project in cfg["projects"]:
            self.assertIn(project["name"], html)
            self.assertIn(project["url"], html)

if __name__ == "__main__":
    unittest.main()
