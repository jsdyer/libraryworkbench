import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from build import ROOT, build, metadata


class LibraryPerksTests(unittest.TestCase):
    """Run section tests in their original working directory and module namespace."""
    def test_reference_edition(self):
        section = ROOT / "merged/libraryperks"
        cases = sorted((section / "tests").glob("*.test.mjs"))
        self.assertTrue(cases)
        subprocess.run(["node", "--test", *cases], cwd=section, check=True)
        subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
                       cwd=section, check=True)


class BuildTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        shutil.copytree(ROOT / "web", self.root / "web")
        shutil.copytree(ROOT / "merged", self.root / "merged",
                        ignore=shutil.ignore_patterns("dist", "browser-checks", "__pycache__"))
        shutil.copyfile(ROOT / "tool.json", self.root / "tool.json")
        shutil.copyfile(ROOT / "README.md", self.root / "README.md")

    def edit(self, **changes):
        tool = json.loads((self.root / "tool.json").read_text())
        tool.update(changes)
        (self.root / "tool.json").write_text(json.dumps(tool))

    def test_circulation_case_is_linked_to_its_real_snapshot_and_controls(self):
        from xml.etree.ElementTree import parse
        from urllib.parse import urlsplit
        build(self.root)
        output = self.root / "dist"
        url = "https://coolcode.ca/libraryworkbench/provincial-library-statistics/burnaby-vancouver-2025/"
        urls = [e.text for e in parse(output/"sitemap.xml").findall(".//{*}loc")]
        self.assertIn(url,urls)
        for loc in urls:
            body = (output/urlsplit(loc).path.removeprefix("/libraryworkbench/")/"index.html").read_text()
            self.assertIn('rel="canonical" href="'+loc+'"',body)
        case = (output/"provincial-library-statistics/burnaby-vancouver-2025/index.html").read_text()
        self.assertIn("cmp-period=2025",case)
        self.assertIn("Burnaby Public Library",case)
        self.assertIn("Vancouver Public Library",case)

    def test_toronto_branch_histories_are_linked_and_share_the_explorer_data(self):
        from xml.etree.ElementTree import parse
        build(self.root)
        output = self.root / "dist"
        base = output / "toronto-branches"
        directory = (base / "index.html").read_text()
        data = json.loads((output / "data/toronto.json").read_text())
        urls = [e.text for e in parse(output / "sitemap.xml").findall(".//{*}loc")]
        branches = {"CL": "north-york-central", "SC": "scarborough-civic-centre",
                    "PK": "parkdale", "AB": "albion"}
        self.assertEqual(len(urls), 10)
        self.assertIn("https://coolcode.ca/libraryworkbench/libraryperks/", urls)
        self.assertIn("https://coolcode.ca/libraryworkbench/edmonton-holds/", urls)
        for code, slug in branches.items():
            with self.subTest(code=code):
                url = "https://coolcode.ca/libraryworkbench/toronto-branches/" + slug + "/"
                self.assertEqual(urls.count(url), 1)
                self.assertIn(f'href="./{slug}/"', directory)
                page = (base / slug / "index.html").read_text()
                self.assertIn(f'rel="canonical" href="{url}"', page)
                self.assertIn(data["retrieved"], page)
                self.assertIn(f"https://tpl.ca/locations/{code}/", page)
                self.assertEqual(page.count("/assets/tool-metrics.js"), 1)
                self.assertEqual(page.count("<h1>"), 1)
                self.assertNotIn("17,888,424", page)
                rows = data["branches"][code]["rows"]
                self.assertEqual(page.count('<th scope="row">'), len(rows))
                for year, visits, loans in rows:
                    self.assertIn(f'../?branch={code}&amp;year={year}', page)
                    for count in (visits, loans):
                        if count is not None:
                            self.assertIn(f'<td>{count:,}<span', page)
        parkdale = (base / "parkdale/index.html").read_text()
        self.assertIn("17-parkdale-branch-closure-for-minor-renovation.pdf", parkdale)
        self.assertIn("From 2018 to ", parkdale)
        self.assertIn("From 2019 to ", parkdale)
        self.assertIn("From 2016 to 2018", (base / "albion/index.html").read_text())

    def test_toronto_trends_skip_missing_years_and_keep_zeroes(self):
        from branch_reports import change, timeline
        rows = {2015: (0, 1), 2016: (2, 3), 2017: (2, 5), 2018: (None, 3),
                2019: (3, 4), 2021: (4, 5), 2022: (5, 2)}
        html, together, pairs = timeline(rows, "SC")
        self.assertEqual((together, pairs), (1, 3))
        self.assertIn("Unreported", html)
        self.assertIn("Visits steady", html)
        self.assertIn("Visits rose, borrowing fell", html)
        self.assertIn("from zero", change(0, 2))

    def test_incomplete_toronto_history_cannot_replace_a_good_build(self):
        build(self.root)
        source = self.root / "web/data/toronto.json"
        data = json.loads(source.read_text())
        row = data["branches"]["AB"]["rows"][-1]
        data["totals"]["visits"][0] -= 1
        data["totals"]["visits"][1] -= row[1]
        row[1] = None
        source.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "missing comparison counts for AB"):
            build(self.root)
        self.assertTrue((self.root / "dist/toronto-branches/albion/index.html").exists())

    def test_build_is_scoped_to_web_and_escapes_metadata(self):
        (self.root / "private.txt").write_text("must not publish")
        self.edit(title='<img src=x onerror="bad()">')
        build(self.root)
        page = (self.root / "dist/index.html").read_text()
        self.assertIn('&lt;img', page)
        self.assertNotIn('<img src=x', page)
        self.assertIn('src="./shelf.svg"', page)
        self.assertNotIn('{{', page)
        self.assertIn('href="./style.css"', page)
        self.assertFalse((self.root / "dist/private.txt").exists())
        self.assertTrue((self.root / "dist/.nojekyll").exists())

    def test_perks_keeps_section_counter_and_original_data(self):
        build(self.root)
        output = self.root / "dist"
        perks = output / "libraryperks"
        page = (perks / "index.html").read_text()
        url = "https://coolcode.ca/libraryworkbench/libraryperks/"
        self.assertIn('rel="canonical" href="' + url + '"', page)
        self.assertIn('property="og:url" content="' + url + '"', page)
        self.assertIn('"@id": "' + url + '#application"', page)
        self.assertIn('href="https://github.com/jsdyer/libraryworkbench/tree/main/merged/libraryperks"', page)
        self.assertIn('data-tool-id="libraryperks"', page)
        self.assertEqual(page.count('/assets/tool-metrics.js'), 1)
        self.assertNotIn('https://coolcode.ca/libraryperks/', page)
        self.assertIn('href="./libraryperks/"', (output / 'index.html').read_text())
        src = self.root / 'merged/libraryperks/web/data/resources.json'
        self.assertEqual(src.read_bytes(), (perks / 'data/resources.json').read_bytes())

    def test_url_matches_tool_id(self):
        self.edit(url="/different/")
        with self.assertRaises(ValueError): metadata(self.root)

    def test_requires_a_source_sentence_and_a_guide_note(self):
        (self.root / "README.md").write_text("# A tool")
        with self.assertRaisesRegex(ValueError, "README note"):
            metadata(self.root)
        self.edit(data_info={"mode": "local", "detail": ""})
        with self.assertRaisesRegex(ValueError, "homepage card"):
            metadata(self.root)

    def test_browser_access_is_explicit(self):
        self.edit(access="install")
        with self.assertRaisesRegex(ValueError, "immediately usable"):
            metadata(self.root)

    def test_failed_build_keeps_existing_output(self):
        build(self.root)
        existing = (self.root / "dist/index.html").read_bytes()
        self.edit(source="javascript:bad()")
        with self.assertRaises(ValueError): build(self.root)
        self.assertEqual((self.root / "dist/index.html").read_bytes(), existing)


if __name__ == "__main__": unittest.main()
