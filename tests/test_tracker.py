import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import tracker as t  # noqa: E402
import openpyxl  # noqa: E402


def days(n):
    return (date.today() + timedelta(days=n)).isoformat()


class TrackerTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = Path(self.dir.name) / "my search" / "tracker.xlsx"
        self.run_ok("init")

    def tearDown(self):
        self.dir.cleanup()

    def run_raw(self, *args, stdin=None):
        done = subprocess.run([sys.executable, str(ROOT / "scripts" / "tracker.py"), "--tracker", str(self.path), *args],
                              capture_output=True, text=True, encoding="utf-8", input=stdin)
        self.assertEqual(done.stderr.replace(done.stderr, "") if done.returncode in (0, 1, 3) else "", "")
        self.assertNotIn("Traceback", done.stderr)
        return done.returncode, json.loads(done.stdout) if done.stdout else None

    def run_ok(self, *args, **kw):
        code, out = self.run_raw(*args, **kw)
        self.assertEqual(code, 0, out)
        return out

    def add(self, tab, **row):
        return self.run_ok("add", tab, "--data", json.dumps({k.replace("_", " "): v for k, v in row.items()}))["rows"][0]

    def edit(self, change):
        book = openpyxl.load_workbook(self.path)
        change(book)
        book.save(self.path)

    def test_same_job_is_added_once(self):
        first = self.add("Jobs", Job_title="VP Product", Company="Acme AS", Link="https://www.linkedin.com/jobs/view/4012345678/?trk=x")
        self.assertEqual(first["result"], "added")
        same_link = self.add("Jobs", Job_title="Product lead", Company="Other", Link="https://no.linkedin.com/jobs/view/vp-product-at-acme-4012345678")
        same_name = self.add("Jobs", Job_title="Vice President, Product (m/f/d)", Company="ACME", Link="https://acme.com/jobs/9")
        self.assertEqual([same_link["result"], same_name["result"]], ["already there"] * 2)
        self.assertEqual(same_name["id"], first["id"])

    def test_archived_job_does_not_come_back(self):
        self.add("Jobs", Job_title="Nurse", Company="City Hospital", Link="https://example.com/jobs/1")
        self.add("Jobs", Job_title="Head Nurse", Company="City Hospital", Link="https://example.com/jobs/2")
        self.run_ok("update", "Jobs", "1", "--data", '{"Status": "Will not apply"}')
        self.assertEqual([r["id"] for r in self.run_ok("archive")["archived"]], [1])
        self.assertEqual(self.add("Jobs", Job_title="Nurse", Company="City Hospital")["tab"], "Archive")
        left = self.run_ok("list", "Jobs")["rows"]
        self.assertEqual([r["Job title"] for r in left], ["Head Nurse"])
        cell = openpyxl.load_workbook(self.path)["Jobs"]["F2"]
        self.assertEqual((cell.value, cell.hyperlink.target), ("https://example.com/jobs/2",) * 2)
        self.assertEqual(self.add("Jobs", Job_title="Porter", Company="City Hospital")["id"], 3)

    def test_applied_jobs_stay_visible(self):
        self.add("Jobs", Job_title="Chef", Company="Bistro", Status="Applied")
        self.assertEqual(self.run_ok("archive")["archived"], [])

    def test_hand_edits_survive(self):
        self.add("Jobs", Job_title="Chef", Company="Bistro")

        def change(book):
            sheet = book["Jobs"]
            sheet.insert_cols(3)
            sheet["C1"], sheet["C2"] = "My rating", "great"
            sheet["D3"], sheet["E3"] = "Baker", "Bistro"  # typed in below, with no ID
        self.edit(change)
        out = self.run_ok("check", "--fix")
        self.assertTrue(out["ok"], out)
        self.run_ok("update", "Jobs", "1", "--data", '{"Status": "Not a real job"}')
        self.run_ok("archive")
        self.assertEqual(self.run_ok("list", "Archive")["rows"][0]["My rating"], "great")
        baker = self.run_ok("list", "Jobs")["rows"][0]
        self.assertEqual((baker["Job title"], baker["ID"], baker["Status"]), ("Baker", 2, "New"))

    def test_excel_open_stops_the_save(self):
        lock = self.path.with_name("~$tracker.xlsx")
        lock.write_text("x")
        before = self.path.read_bytes()
        code, out = self.run_raw("add", "People", "--data", '{"Name": "Sam"}')
        self.assertEqual(code, 3)
        self.assertIn("Excel", out["error"])
        self.assertEqual(before, self.path.read_bytes())
        lock.unlink()
        self.assertEqual(self.add("People", Name="Sam")["result"], "added")

    def test_bad_input_is_explained(self):
        for row, word in (({"Company": "X"}, "Job title"), ({"Job title": "A", "Company": "B", "Status": "Maybe"}, "Maybe"),
                          ({"Job title": "A", "Company": "B", "Apply by": "soon"}, "date"),
                          ({"Job title": "A", "Company": "B", "Salary": 1}, "Salary")):
            code, out = self.run_raw("add", "Jobs", "--data", json.dumps(row))
            self.assertEqual(code, 1)
            self.assertIn(word, out["rows"][0]["reason"])
        self.assertEqual(self.run_raw("add", "Jobs", "--data", "{oops")[0], 2)
        self.assertEqual(self.run_raw("update", "Jobs", "99", "--data", '{"Status": "New"}')[0], 1)

    def test_text_from_the_web_is_never_a_formula(self):
        self.add("Jobs", Job_title='=HYPERLINK("http://x","y")', Company="Bad\x07Co")
        cell = openpyxl.load_workbook(self.path)["Jobs"]["C2"]
        self.assertEqual(cell.data_type, "s")

    def test_due_and_stale(self):
        self.add("People", Name="Late", Status="Asked", Last_contact=days(-20), Next_step="Follow up", Next_step_date=days(-3))
        self.add("People", Name="Silent", Status="Asked", Last_contact=days(-9))
        self.add("People", Name="Later", Status="Asked", Last_contact=days(-1), Next_step_date=days(5))
        self.add("People", Name="Done", Status="Said no", Next_step_date=days(-3))
        self.add("Jobs", Job_title="Chef", Company="Bistro", Apply_by=days(2))
        out = self.run_ok("due")
        self.assertEqual([r["Name"] for r in out["due"]], ["Late"])
        self.assertEqual([r["Name"] for r in out["no reply yet"]], ["Silent"])
        self.assertEqual(len(out["deadlines"]), 1)
        self.assertEqual({r["Name"] for r in self.run_ok("due", "--within", "6")["due"]}, {"Late", "Later"})
        self.assertEqual([r["Name"] for r in self.run_ok("stale", "--days", "14")["rows"]], ["Late"])

    def test_who_finds_every_route(self):
        self.add("People", Name="Inside", Company="Northwind Ltd")
        self.add("People", Name="Bridge", Company="Else", Can_introduce_me_to="Priya at Northwind, Contoso")
        self.add("Investors", Firm="Big Fund", Companies_they_own_that_fit="Contoso, Northwind")
        self.add("People", Name="Nobody", Can_introduce_me_to="Northwinds Bakery")
        out = self.run_ok("who", "Northwind")
        self.assertEqual([r["Name"] for r in out["works there"]], ["Inside"])
        self.assertEqual([r["Name"] for r in out["can introduce"]], ["Bridge"])
        self.assertEqual([r["Firm"] for r in out["investors"]], ["Big Fund"])

    def test_linkedin_export(self):
        self.add("Companies", Company="Northwind AB")
        export = Path(self.dir.name) / "Connections.csv"
        export.write_text(
            'Notes:\n"When exporting your connection data, you may notice..."\n\n'
            "First Name,Last Name,URL,Email Address,Company,Position,Connected On\n"
            "Åse,Berg,https://www.linkedin.com/in/ase-berg,,Northwind,\"Head, Sales\",01 Jan 2024\n"
            "Joe,Else,https://www.linkedin.com/in/joe,,Elsewhere,Clerk,01 Jan 2024\n", encoding="utf-8")
        out = self.run_ok("connections", str(export))
        self.assertEqual([p["name"] for p in out["added"]], ["Åse Berg"])
        self.assertEqual(self.run_ok("connections", str(export))["added"], [])

    def test_the_rest_of_the_network_is_shown_by_role(self):
        export = Path(self.dir.name) / "Connections.csv"
        export.write_text(
            "First Name,Last Name,URL,Email Address,Company,Position,Connected On\n"
            "Ana,Ruiz,https://www.linkedin.com/in/ana,,Search Co,Senior Recruiter,01 Jan 2024\n"
            "Joe,Else,https://www.linkedin.com/in/joe,,Elsewhere,Clerk,01 Jan 2024\n", encoding="utf-8")
        out = self.run_ok("connections", str(export), "--roles", "recruiter,talent partner")
        self.assertEqual([p["Name"] for p in out["not added yet"]], ["Ana Ruiz"])
        self.assertEqual(self.run_ok("list", "People")["count"], 0)
        self.assertEqual(self.run_ok("connections", str(export))["not added yet"], [])

    def test_plan_is_in_working_order(self):
        self.add("People", Name="Low", Priority="Low", How_well="Worked together")
        self.add("People", Name="Cold", Priority="High", How_well="Not met yet")
        self.add("People", Name="Friend", Priority="High", How_well="Worked together")
        self.add("People", Name="Unranked")
        self.add("Headhunters", Firm="Search Co", Priority="Medium")
        self.add("People", Name="Snoozed", Priority="High", Next_step_date=days(5))
        self.add("People", Name="Quiet", Priority="High", Status="Asked", Last_contact=days(-9))
        self.add("People", Name="Recent", Priority="High", Status="Asked", Last_contact=days(-2))
        self.add("Investors", Firm="Fund", Priority="High", Status="In conversation", Last_contact=days(-1))
        self.add("People", Name="Finished", Priority="High", Status="Parked")
        out = self.run_ok("plan")
        self.assertEqual([r.get("Name") or r["Firm"] for r in out["contact next"]],
                         ["Friend", "Cold", "Search Co", "Low", "Unranked"])
        self.assertEqual([r["Name"] for r in out["chase"]], ["Quiet"])
        self.assertEqual([r["Firm"] for r in out["answer or book"]], ["Fund"])
        self.assertEqual((out["still to contact"], out["not ranked"]), (5, 1))
        self.assertEqual(out["progress"]["High"], {"not contacted": 3, "waiting": 2, "talking": 1, "finished": 1})
        self.assertEqual(len(self.run_ok("plan", "--limit", "2")["contact next"]), 2)

    def test_connection_requests_come_back(self):
        self.add("People", Name="Waiting", Priority="High", Approach="LinkedIn request", Status="Invited",
                 Last_contact=days(-2), Next_step="Check if they accepted", Next_step_date=days(5))
        self.add("People", Name="No answer", Priority="High", Status="Invited", Last_contact=days(-9))
        self.add("Headhunters", Firm="Search Co", Status="Invited", Last_contact=days(-8), Next_step_date=days(-1))
        out = self.run_ok("plan")
        self.assertEqual([r.get("Name") or r["Firm"] for r in out["chase"]], ["No answer", "Search Co"])
        self.assertEqual([r["Name"] for r in self.run_ok("due")["no reply yet"]], ["No answer"])

    def test_older_people_tab_gets_priority(self):
        self.add("People", Name="Sam", How_well="Met")
        self.edit(lambda book: book["People"].delete_cols(5))
        self.assertIn("People: Priority", self.run_ok("init")["added"])
        self.run_ok("update", "People", "1", "--data", '{"Priority": "High"}')
        row = self.run_ok("list", "People")["rows"][0]
        self.assertEqual((row["Name"], row["How well"], row["Priority"]), ("Sam", "Met", "High"))

    def test_old_tracker_is_upgraded(self):
        self.path.unlink()
        book = openpyxl.Workbook()
        jobs = book.active
        jobs.title = "Jobs"
        head = ["ID", "Date Found", "Job Title", "Company", "Location", "Source", "Fit Rating", "Recommendation",
                "Key Notes", "Cover Letter Text", "Apply By", "Status"]
        jobs.append(head)
        jobs.append([1, "2026-04-20", "Chef", "Bistro", "Leeds", "https://example.com/1", "Strong", "Apply Now", "ok", "Dear", "", "Applied"])
        book.create_sheet("Archive").append(head)
        book.save(self.path)
        self.run_ok("init")
        row = self.run_ok("list", "Jobs")["rows"][0]
        self.assertEqual((row["Job title"], row["Link"], row["Recommendation"]), ("Chef", "https://example.com/1", "Apply Now"))
        self.assertTrue(self.run_ok("check")["ok"])

    def test_two_runs_at_once(self):
        cmd = [sys.executable, str(ROOT / "scripts" / "tracker.py"), "--tracker", str(self.path), "add", "People", "--data"]
        runs = [subprocess.Popen(cmd + [json.dumps({"Name": f"Person {i}"})], stdout=subprocess.PIPE) for i in range(6)]
        for r in runs:
            r.communicate()
        rows = self.run_ok("list", "People")["rows"]
        self.assertEqual(sorted(r["ID"] for r in rows), [1, 2, 3, 4, 5, 6])

    def test_company_names(self):
        for a, b in (("Acme B.V.", "acme"), ("Müller GmbH", "Muller"), ("H&M", "H and M"), ("AS", "as")):
            self.assertEqual(t.company_key(a), t.company_key(b))
        self.assertNotEqual(t.company_key("Delta"), t.company_key("Delta Electronics"))


if __name__ == "__main__":
    unittest.main()
