import json
import sys
import threading
import unittest
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import job_boards as b  # noqa: E402


def posting(until):
    data = {"@context": "x", "@graph": [{"@type": "JobPosting", "title": "Head Chef", "validThrough": until}]}
    return f'<html><script type="application/ld+json">{json.dumps(data)}</script><p>Head Chef</p></html>'


PAGES = {
    "/jobs/open-role": posting((date.today() + timedelta(days=9)).isoformat() + "T00:00"),
    "/jobs/past-role": posting("2020-01-01"),
    "/jobs/filled": "<p>Sorry, this position has been filled.</p>",
    "/jobs/quiet": "<p>Head Chef. Apply now.</p>",
    "/careers": '<script src="https:\\/\\/boards.greenhouse.io\\/embed\\/job_board\\/js?for=acmefoods"></script>',
    "/plain": "<p>We love people</p>",
}


class Site(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/jobs/a-very-long-job-title-1234":
            self.send_response(302)
            self.send_header("Location", "/plain")
            self.end_headers()
            return
        body = PAGES.get(self.path)
        self.send_response(200 if body else 404)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write((body or "gone").encode())

    def log_message(self, *args):
        pass


class JobBoardsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), Site)
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def test_open_or_closed(self):
        for path, want in (("/jobs/open-role", "live"), ("/jobs/past-role", "closed"), ("/jobs/filled", "closed"),
                           ("/jobs/quiet", "unsure"), ("/jobs/missing", "closed"),
                           ("/jobs/a-very-long-job-title-1234", "closed")):
            self.assertEqual(b.check(self.base + path)[0], want, path)
        self.assertEqual(b.check("https://www.linkedin.com/jobs/view/1")[0], "unsure")
        self.assertEqual(b.check("http://127.0.0.1:1/x")[0], "unsure")
        self.assertEqual(b.check("file:///etc/hosts")[0], "unsure")

    def test_hiring_system_is_recognised(self):
        for link, want in (
            ("https://job-boards.greenhouse.io/acme/jobs/12", ("Greenhouse", "acme")),
            ("https://boards.greenhouse.io/embed/job_board?for=acme&b=1", ("Greenhouse", "acme")),
            ("https://jobs.eu.lever.co/acme/123", ("Lever", "acme")),
            ("https://jobs.ashbyhq.com/Acme%20Co", ("Ashby", "Acme%20Co")),
            ("https://careers.smartrecruiters.com/Acme1", ("SmartRecruiters", "Acme1")),
            ("https://apply.workable.com/acme/", ("Workable", "acme")),
            ("https://acme.recruitee.com/o/chef", ("Recruitee", "acme")),
            ("https://acme.teamtailor.com/jobs", ("Teamtailor", "https://acme.teamtailor.com")),
            ("https://acme.jobs.personio.de", ("Personio", "https://acme.jobs.personio.de")),
        ):
            self.assertEqual(b.detect(link)[:2], want, link)
        self.assertIsNone(b.detect("https://acme.com/careers"))

    def test_system_hidden_in_a_careers_page(self):
        original = b.READERS["Greenhouse"]
        b.READERS["Greenhouse"] = lambda name, link: [name]
        try:
            self.assertEqual(b.open_jobs(self.base + "/careers"), ("Greenhouse", ["acmefoods"]))
        finally:
            b.READERS["Greenhouse"] = original
        with self.assertRaises(b.Unreachable):
            b.open_jobs(self.base + "/plain")

    def test_titles(self):
        self.assertTrue(b.title_fits("Vice President of Product, EMEA", ["VP Product"]))
        self.assertTrue(b.title_fits("Registered Nurse (m/f/d)", ["nurse"]))
        self.assertTrue(b.title_fits("Produktdirektør", ["produktdirektør"]))
        self.assertFalse(b.title_fits("Production Lead", ["Product Lead"]))
        self.assertFalse(b.title_fits("Anything", [""]))

    def test_places(self):
        for place, remote, want in (("London, UK", None, True), ("Zürich", None, True), ("Tokyo", None, False),
                                    ("Remote - US", None, True), ("Tokyo", True, True), ("", None, True)):
            self.assertEqual(b.place_fits({"location": place, "remote": remote}, ["London", "Zurich"]), want, place)
        self.assertTrue(b.place_fits({"location": "Tokyo", "remote": None}, []))


if __name__ == "__main__":
    unittest.main()
