#!/usr/bin/env python3
"""Read and write my-search/tracker.xlsx safely.

The tracker is an ordinary Excel file that the user also edits by hand, so this
script matches columns by their header text, keeps any extra columns, reads the
file again before every change, and refuses to write while Excel has it open.

  python3 scripts/tracker.py init
  python3 scripts/tracker.py add Jobs --file rows.json      (or --data '{...}', or --file - for stdin)
  python3 scripts/tracker.py update Jobs 12 --data '{"Status": "Applied"}'
  python3 scripts/tracker.py list Jobs --status New,Applied
  python3 scripts/tracker.py find "Acme"
  python3 scripts/tracker.py who "Acme"
  python3 scripts/tracker.py due --within 0
  python3 scripts/tracker.py plan --limit 10
  python3 scripts/tracker.py stale --days 14
  python3 scripts/tracker.py archive
  python3 scripts/tracker.py connections Connections.csv --roles "recruiter,talent partner"
  python3 scripts/tracker.py summary
  python3 scripts/tracker.py check

Every command prints JSON. Exit codes: 0 ok, 1 problem with the data, 2 wrong
usage, 3 the tracker is open in Excel, 4 openpyxl is not installed.
"""
from __future__ import annotations

import argparse
import contextlib
import csv
import json
import os
import re
import shutil
import sys
import time
import unicodedata
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_TRACKER = ROOT / "my-search" / "tracker.xlsx"

JOB_COLUMNS = [
    ("ID", 6), ("Date found", 12), ("Job title", 32), ("Company", 22), ("Location", 20),
    ("Link", 40), ("Fit", 10), ("Why", 50), ("Who I know there", 28), ("Status", 15),
    ("Next step", 30), ("Next step date", 14), ("Apply by", 12), ("Live check", 22),
    ("Cover letter", 30), ("Last update", 12), ("Notes", 40),
]
OUTREACH = ["To ask", "Invited", "Asked", "Followed up", "Replied", "Introduced", "Said no", "Parked"]
FIRM_STATUS = ["To contact", "Invited", "Contacted", "Followed up", "In conversation", "On file", "Parked"]

TABS = {
    "Jobs": {
        "columns": JOB_COLUMNS,
        "status": ["New", "Applied", "Interviewing", "Offer", "Will not apply", "Closed", "Not a real job"],
        "required": ["Job title", "Company"],
    },
    "Companies": {
        "columns": [
            ("ID", 6), ("Company", 24), ("Tier", 8), ("Location", 20), ("Size or stage", 18),
            ("Why it fits", 45), ("Careers page", 40), ("Owner or investor", 24),
            ("Who I know there", 28), ("Status", 14), ("Last checked", 12), ("Notes", 40),
        ],
        "status": ["Watching", "In progress", "Dropped"],
        "required": ["Company"],
    },
    "People": {
        "columns": [
            ("ID", 6), ("Name", 24), ("Company", 22), ("Role", 28), ("Priority", 10), ("How I know them", 28),
            ("How well", 16), ("Can introduce me to", 32), ("LinkedIn", 36), ("Approach", 32), ("Status", 14),
            ("Last contact", 12), ("Next step", 30), ("Next step date", 14), ("Notes", 40),
        ],
        "status": OUTREACH,
        "required": ["Name"],
    },
    "Headhunters": {
        "columns": [
            ("ID", 6), ("Firm", 24), ("Person", 24), ("Priority", 10), ("Focus", 28), ("Region", 18), ("Link", 36),
            ("Has my CV", 11), ("Approach", 32), ("Status", 15), ("Last contact", 12), ("Next step", 30),
            ("Next step date", 14), ("Notes", 40),
        ],
        "status": FIRM_STATUS,
        "required": ["Firm"],
    },
    "Investors": {
        "columns": [
            ("ID", 6), ("Firm", 24), ("Priority", 10), ("Type", 12), ("Companies they own that fit", 40), ("Person", 24),
            ("Role", 26), ("Who can introduce me", 28), ("Link", 36), ("Approach", 32), ("Status", 15),
            ("Last contact", 12), ("Next step", 30), ("Next step date", 14), ("Notes", 40),
        ],
        "status": FIRM_STATUS,
        "required": ["Firm"],
    },
    "Archive": {
        "columns": JOB_COLUMNS + [("Archived on", 12)],
        "status": None,
        "required": ["Job title", "Company"],
    },
}
DONE_JOBS = {"Will not apply", "Closed", "Not a real job"}
DONE_CONTACTS = {"Introduced", "Said no", "Parked", "On file"}
CONTACT_TABS = ("People", "Headhunters", "Investors")
CHOICES = {
    "Fit": ["Strong", "Possible"],
    "Tier": ["1", "2", "3"],
    "Priority": ["High", "Medium", "Low"],
    "How well": ["Worked together", "Know well", "Met", "Only connected", "Not met yet"],
    "Has my CV": ["Yes", "No"],
    "Type": ["PE", "VC", "Growth", "Other"],
}
DATE_COLUMNS = {
    "Date found", "Next step date", "Apply by", "Last update", "Last checked", "Last contact", "Archived on",
}


class TrackerError(Exception):
    def __init__(self, message, code=1):
        super().__init__(message)
        self.code = code


def load_openpyxl():
    try:
        import openpyxl
    except ImportError:
        raise TrackerError(
            "openpyxl is not installed. Run: python3 -m pip install --user openpyxl "
            "(or edit the Excel file with this app's own spreadsheet tools).", 4)
    return openpyxl


# --- comparing jobs -----------------------------------------------------------

COMPANY_SUFFIX = {
    "inc", "ltd", "limited", "llc", "plc", "gmbh", "ag", "as", "asa", "ab", "aps", "oy", "oyj",
    "bv", "nv", "sa", "sas", "srl", "spa", "corp", "corporation", "co", "company",
}
TITLE_WORDS = {
    "vp": "vice president", "svp": "senior vice president", "evp": "executive vice president",
    "sr": "senior", "jr": "junior", "mgr": "manager", "dir": "director", "eng": "engineer",
    "cpo": "chief product officer", "cto": "chief technology officer", "cfo": "chief financial officer",
    "cmo": "chief marketing officer", "coo": "chief operating officer", "ceo": "chief executive officer",
}


def words(text):
    text = unicodedata.normalize("NFKD", str(text or "")).casefold()
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = text.replace("&", " and ")
    return re.findall(r"\w+", text)


def company_key(name):
    text = re.sub(r"\b([A-Za-z])\.(?=[A-Za-z]\b)", r"\1", str(name or ""))  # B.V. -> BV
    parts = words(text)
    while len(parts) > 1 and parts[-1] in COMPANY_SUFFIX:
        parts.pop()
    return " ".join(parts)


def title_key(title):
    text = re.sub(r"\((?:[a-z]\s*/\s*)+[a-z*]+\)", " ", str(title or ""), flags=re.I)  # (m/f/d)
    out = []
    for w in words(text):
        out.extend(TITLE_WORDS.get(w, w).split())
    return " ".join(w for w in out if w not in {"of", "the", "and", "for", "a", "an"})


def link_key(url):
    """A stable identity for a job link, ignoring tracking parameters."""
    url = str(url or "").strip()
    if not url.lower().startswith("http"):
        return None
    try:
        p = urlparse(url)
        query = parse_qs(p.query)
    except ValueError:
        return None
    host = (p.hostname or "").lower()
    host = host[4:] if host.startswith("www.") else host
    if host.endswith("linkedin.com"):
        m = re.search(r"/jobs/view/(?:[^/]*-)?(\d{6,})", p.path)
        ident = m.group(1) if m else (query.get("currentJobId") or [None])[0]
        return "linkedin:" + ident if ident else None
    if query.get("gh_jid"):
        return "greenhouse:" + query["gh_jid"][0]
    m = re.search(r"greenhouse\.io/.*/jobs/(\d+)", url)
    if m:
        return "greenhouse:" + m.group(1)
    if "indeed." in host and query.get("jk"):
        return "indeed:" + query["jk"][0]
    path = p.path.rstrip("/")
    if path.lower() in {"", "/jobs", "/careers", "/career", "/job"} and not p.query:
        return None  # a careers home page says nothing about which job
    keep = {k: v for k, v in query.items() if not re.match(r"(utm_|ref|src|source|trk|gclid|fbclid)", k, re.I)}
    tail = "&".join(f"{k}={v[0]}" for k, v in sorted(keep.items()))
    return host + path.lower() + ("?" + tail if tail else "")


# --- dates --------------------------------------------------------------------

def to_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    text = str(value or "").strip()
    if not text:
        return None
    try:
        return date.fromisoformat(text[:10])
    except ValueError:
        return None


# --- the workbook -------------------------------------------------------------

class Tracker:
    def __init__(self, path):
        self.xl = load_openpyxl()
        self.path = Path(path)
        if not self.path.exists():
            raise TrackerError(f"No tracker at {self.path}. Run: python3 scripts/tracker.py init")
        try:
            self.book = self.xl.load_workbook(self.path)
        except Exception as err:
            raise TrackerError(f"Could not read {self.path.name}: {err}. A copy from before the last change "
                               f"is in {backup_path(self.path).name}.")

    def sheet(self, tab):
        if tab not in self.book.sheetnames:
            raise TrackerError(f"The tracker has no '{tab}' tab. Run: python3 scripts/tracker.py init")
        return self.book[tab]

    def headers(self, tab):
        found = {}
        for cell in self.sheet(tab)[1]:
            name = str(cell.value or "").strip()
            if name and name not in found:
                found[name] = cell.column
        return found

    def rows(self, tab):
        sheet, headers = self.sheet(tab), self.headers(tab)
        for r in range(2, sheet.max_row + 1):
            row = {name: sheet.cell(r, col).value for name, col in headers.items()}
            if any(v not in (None, "") for k, v in row.items() if k != "ID"):
                yield r, row

    def next_id(self, tab):
        tabs = ("Jobs", "Archive") if tab in ("Jobs", "Archive") else (tab,)
        top = 0
        for t in tabs:
            if t in self.book.sheetnames:
                for _, row in self.rows(t):
                    if str(row.get("ID") or "").strip().isdigit():
                        top = max(top, int(row["ID"]))
        return top + 1

    def first_empty(self, tab):
        last = 1
        for r, _ in self.rows(tab):
            last = r
        return last + 1

    def put(self, tab, r, name, value):
        col = self.headers(tab).get(name)
        if col is None:
            raise TrackerError(f"The '{tab}' tab has no column '{name}'.")
        cell = self.sheet(tab).cell(r, col)
        if value is None or value == "":
            cell.value = None
            cell.hyperlink = None
            return
        if name in DATE_COLUMNS:
            parsed = to_date(value)
            if parsed is None:
                raise TrackerError(f"'{value}' in '{name}' is not a date. Write it as 2027-01-31.")
            cell.value, cell.number_format = parsed, "yyyy-mm-dd"
        else:
            if isinstance(value, (list, tuple)):
                value = ", ".join(str(v) for v in value)
            if isinstance(value, str):
                value = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", value)[:32000]
            if name == "Tier" and str(value).isdigit():
                value = int(value)
            cell.value = value
            if isinstance(value, str) and value.startswith("="):
                cell.data_type = "s"  # text from a web page must never become a formula
            if isinstance(value, str) and re.match(r"https?://\S+$", value):
                cell.hyperlink = value
                cell.font = self.xl.styles.Font(name="Calibri", size=11, color="0563C1", underline="single")
            else:
                cell.hyperlink = None
        cell.alignment = self.xl.styles.Alignment(horizontal="left", vertical="top", wrap_text=True)

    def save(self):
        temp = self.path.with_name(".tracker-saving.xlsx")
        try:
            self.book.save(temp)
            shutil.copy2(self.path, backup_path(self.path))
            os.replace(temp, self.path)
        except PermissionError:
            raise TrackerError("The tracker is open in another program. Close it in Excel and try again.", 3)
        finally:
            with contextlib.suppress(OSError):
                temp.unlink()


def backup_path(path):
    return path.with_name(path.stem + ".backup.xlsx")


def refuse_if_open(path):
    if path.with_name("~$" + path.name).exists() or path.with_name(f".~lock.{path.name}#").exists():
        raise TrackerError("The tracker is open in Excel. Close it and try again, so no change is lost.", 3)


@contextlib.contextmanager
def writing(path):
    """One writer at a time. A lock older than two minutes is left over from a crash."""
    path = Path(path)
    refuse_if_open(path)
    lock = path.with_name(".tracker.lock")
    lock.parent.mkdir(parents=True, exist_ok=True)
    for _ in range(100):
        try:
            os.close(os.open(lock, os.O_CREAT | os.O_EXCL))
            break
        except FileExistsError:
            with contextlib.suppress(OSError):
                if time.time() - lock.stat().st_mtime > 120:
                    lock.unlink()
                    continue
            time.sleep(0.2)
    else:
        raise TrackerError("Another run is writing to the tracker. Try again in a minute.", 3)
    try:
        yield
    finally:
        with contextlib.suppress(OSError):
            lock.unlink()


def style_sheet(xl, sheet, tab):
    from openpyxl.formatting.rule import FormulaRule
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation

    spec = TABS[tab]
    headers = {str(c.value).strip(): c.column for c in sheet[1] if c.value}
    for name, width in spec["columns"]:
        col = headers[name]
        cell = sheet.cell(1, col)
        cell.font = xl.styles.Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        cell.fill = xl.styles.PatternFill("solid", start_color="1D1D1F")
        cell.alignment = xl.styles.Alignment(horizontal="left", vertical="center", wrap_text=True)
        sheet.column_dimensions[get_column_letter(col)].width = width
        choices = spec["status"] if name == "Status" else CHOICES.get(name)
        if choices and tab != "Archive":
            letter = get_column_letter(col)
            rule = DataValidation(type="list", formula1='"' + ",".join(choices) + '"', allow_blank=True)
            rule.error = "Please pick one from the list."
            rule.showErrorMessage = True
            rule.add(f"{letter}2:{letter}2000")
            sheet.add_data_validation(rule)
    sheet.row_dimensions[1].height = 30
    sheet.freeze_panes = {"Jobs": "E2", "Archive": "E2"}.get(tab, "C2")
    if tab in ("Jobs", "People", "Headhunters", "Investors"):
        letter = get_column_letter(headers["Status"])
        colours = {
            "Interviewing": "DDEBFF", "Offer": "D5F2DC", "Introduced": "D5F2DC", "Replied": "DDEBFF",
            "In conversation": "DDEBFF", "Applied": "FFF4D6", "Asked": "FFF4D6", "Contacted": "FFF4D6", "Invited": "FFF4D6",
        }
        for status, colour in colours.items():
            if status in spec["status"]:
                sheet.conditional_formatting.add(
                    f"{letter}2:{letter}2000",
                    FormulaRule(formula=[f'${letter}2="{status}"'],
                                fill=xl.styles.PatternFill("solid", start_color=colour, end_color=colour)))


# --- commands -----------------------------------------------------------------

OLD_HEADERS = {  # tracker from version 0.1
    "Date Found": "Date found", "Job Title": "Job title", "Source": "Link", "Fit Rating": "Fit",
    "Key Notes": "Why", "Apply By": "Apply by", "Cover Letter Text": "Cover letter",
}


def cmd_init(args):
    xl = load_openpyxl()
    path = Path(args.tracker)
    path.parent.mkdir(parents=True, exist_ok=True)
    with writing(path):
        existed = path.exists()
        if existed:
            book = xl.load_workbook(path)
        else:
            book = xl.Workbook()
            book.remove(book.active)
        added = []
        for tab, spec in TABS.items():
            fresh = tab not in book.sheetnames
            sheet = book.create_sheet(tab) if fresh else book[tab]
            changed = fresh
            if not fresh:
                for cell in sheet[1]:
                    if tab in ("Jobs", "Archive") and cell.value in OLD_HEADERS:
                        cell.value, changed = OLD_HEADERS[cell.value], True
            have = [str(c.value).strip() for c in sheet[1] if c.value]
            for name, _ in spec["columns"]:
                if name not in have:
                    col = 1 if sheet.cell(1, 1).value is None else len(have) + 1
                    sheet.cell(1, col, name)
                    have.append(name)
                    changed = True
                    if not fresh:
                        added.append(f"{tab}: {name}")
            if fresh:
                added.append(tab)
            if changed:
                sheet.data_validations.dataValidation = []
                style_sheet(xl, sheet, tab)
        if existed and not added:
            return {"tracker": str(path), "result": "already set up, nothing changed"}
        if existed:
            shutil.copy2(path, backup_path(path))
        temp = path.with_name(".tracker-saving.xlsx")
        book.save(temp)
        os.replace(temp, path)
    return {"tracker": str(path), "result": "updated" if existed else "created", "added": added}


def read_rows(args):
    try:
        if args.data is not None:
            data = json.loads(args.data)
        elif args.file == "-":
            data = json.loads(sys.stdin.read())
        elif args.file:
            data = json.loads(Path(args.file).read_text(encoding="utf-8-sig"))
        else:
            raise TrackerError("Give the row with --data or --file.", 2)
    except json.JSONDecodeError as err:
        raise TrackerError(f"That is not valid JSON: {err}", 2)
    except FileNotFoundError:
        raise TrackerError(f"No file called {args.file}.", 2)
    data = data if isinstance(data, list) else [data]
    if not all(isinstance(row, dict) for row in data):
        raise TrackerError("Each row must be a set of column names and values.", 2)
    return data


def validate(tab, row, new):
    spec = TABS[tab]
    allowed = {name for name, _ in spec["columns"]}
    unknown = [k for k in row if k not in allowed]
    if unknown:
        return f"unknown column(s): {', '.join(unknown)}. Columns are: {', '.join(n for n, _ in spec['columns'])}"
    if new:
        missing = [k for k in spec["required"] if not str(row.get(k) or "").strip()]
        if missing:
            return f"missing: {', '.join(missing)}"
    for name, value in row.items():
        choices = spec["status"] if name == "Status" else CHOICES.get(name)
        if choices and value not in (None, "") and str(value) not in choices:
            return f"'{value}' is not allowed in '{name}'. Use one of: {', '.join(choices)}"
        if name in DATE_COLUMNS and value not in (None, "") and to_date(value) is None:
            return f"'{value}' in '{name}' is not a date. Write it as 2027-01-31."
    return None


def identities(tab, row):
    """Keys that mean 'this is the same thing' for a row."""
    if tab in ("Jobs", "Archive"):
        keys = {("job", company_key(row.get("Company")), title_key(row.get("Job title")))}
        if link_key(row.get("Link")):
            keys.add(("link", link_key(row.get("Link"))))
        return keys
    if tab == "Companies":
        return {("company", company_key(row.get("Company")))}
    if tab == "People":
        profile = link_key(row.get("LinkedIn")) or re.sub(
            r"^https?://(\w+\.)?linkedin\.com|[?#].*$|/$", "", str(row.get("LinkedIn") or "").lower())
        keys = {("person", " ".join(words(row.get("Name"))), company_key(row.get("Company")))}
        if profile:
            keys.add(("profile", profile))
        return keys
    return {("firm", company_key(row.get("Firm")), " ".join(words(row.get("Person"))))}


def cmd_add(args):
    rows = read_rows(args)
    results = []
    with writing(args.tracker):
        tracker = Tracker(args.tracker)
        seen = {}
        for tab in (("Jobs", "Archive") if args.tab == "Jobs" else (args.tab,)):
            for _, row in tracker.rows(tab):
                for key in identities(tab, row):
                    seen.setdefault(key, (tab, row))
        number, at = tracker.next_id(args.tab), tracker.first_empty(args.tab)
        saved = False
        for row in rows:
            row = {k: v for k, v in row.items() if k != "ID"}
            label = row.get("Job title") or row.get("Name") or row.get("Firm") or row.get("Company")
            problem = validate(args.tab, row, new=True)
            if problem:
                results.append({"row": label, "result": "error", "reason": problem})
                continue
            match = next((seen[k] for k in identities(args.tab, row) if k in seen), None)
            if match and not args.allow_duplicate:
                tab, old = match
                results.append({"row": label, "company": row.get("Company"), "result": "already there", "tab": tab,
                                "id": old.get("ID"), "status": old.get("Status")})
                continue
            row["ID"] = number
            today = date.today()
            if args.tab == "Jobs":
                row.setdefault("Date found", today)
                row["Last update"] = today
            if TABS[args.tab]["status"]:
                row["Status"] = row.get("Status") or TABS[args.tab]["status"][0]
            for name, value in row.items():
                tracker.put(args.tab, at, name, value)
            for key in identities(args.tab, row):
                seen.setdefault(key, (args.tab, row))
            results.append({"row": label, "company": row.get("Company"), "result": "added", "id": number})
            number, at, saved = number + 1, at + 1, True
        if saved:
            tracker.save()
    return {"tab": args.tab, "rows": results}


def cmd_update(args):
    rows = read_rows(args)
    if len(rows) != 1:
        raise TrackerError("Update one row at a time.", 2)
    change = {k: v for k, v in rows[0].items() if k != "ID"}
    problem = validate(args.tab, change, new=False)
    if problem:
        raise TrackerError(problem)
    with writing(args.tracker):
        tracker = Tracker(args.tracker)
        for r, row in tracker.rows(args.tab):
            if str(row.get("ID")) == str(args.id):
                before = {k: plain(row.get(k)) for k in change}
                if args.tab == "Jobs":
                    change.setdefault("Last update", date.today())
                for name, value in change.items():
                    tracker.put(args.tab, r, name, value)
                tracker.save()
                return {"tab": args.tab, "id": args.id, "before": before,
                        "after": {k: plain(v) for k, v in change.items()}}
    raise TrackerError(f"No row with ID {args.id} in {args.tab}.")


def plain(value):
    if isinstance(value, datetime):
        return value.date().isoformat()
    return value.isoformat() if isinstance(value, date) else value


def tidy(row):
    return {k: plain(v) for k, v in row.items() if v not in (None, "")}


def cmd_list(args):
    tracker = Tracker(args.tracker)
    wanted = {s.strip().lower() for s in args.status.split(",")} if args.status else None
    rows = [tidy(row) for _, row in tracker.rows(args.tab)
            if wanted is None or str(row.get("Status") or "").lower() in wanted]
    return {"tab": args.tab, "count": len(rows), "rows": rows}


def cmd_find(args):
    tracker, needle, hits = Tracker(args.tracker), args.text.casefold(), []
    for tab in TABS:
        if tab in tracker.book.sheetnames:
            hits += [dict(tab=tab, **tidy(row)) for _, row in tracker.rows(tab)
                     if any(needle in str(v).casefold() for v in row.values() if v)]
    return {"count": len(hits), "rows": hits}


def mentions(text, company):
    a, b = f" {' '.join(words(text))} ", company_key(company)
    return bool(b) and f" {b} " in a


def cmd_who(args):
    """People at a company, people who can introduce the user there, and the firms that own or recruit for it."""
    tracker, out = Tracker(args.tracker), {"company": args.company, "works there": [], "can introduce": [], "investors": []}
    for _, row in tracker.rows("People"):
        if company_key(row.get("Company")) == company_key(args.company):
            out["works there"].append(tidy(row))
        elif mentions(row.get("Can introduce me to"), args.company):
            out["can introduce"].append(tidy(row))
    for _, row in tracker.rows("Investors"):
        if mentions(row.get("Companies they own that fit"), args.company):
            out["investors"].append(tidy(row))
    return out


def cmd_due(args):
    """Next steps that are due, deadlines close by, and messages with no follow-up yet."""
    tracker, today = Tracker(args.tracker), date.today()
    limit, out = today + timedelta(days=args.within), {"today": today.isoformat(), "due": [], "deadlines": [], "no reply yet": []}
    for tab in ("Jobs", "People", "Headhunters", "Investors"):
        done = DONE_JOBS if tab == "Jobs" else DONE_CONTACTS
        for _, row in tracker.rows(tab):
            status = str(row.get("Status") or "")
            step = to_date(row.get("Next step date"))
            if step and step <= limit and (status not in done or row.get("Next step")):
                out["due"].append(dict(tab=tab, days_late=max(0, (today - step).days), **tidy(row)))
                continue
            closes = to_date(row.get("Apply by"))
            if tab == "Jobs" and status == "New" and closes and today <= closes <= today + timedelta(days=7):
                out["deadlines"].append(dict(tab=tab, **tidy(row)))
            last = to_date(row.get("Last contact"))
            if tab != "Jobs" and status in ("Invited", "Asked", "Contacted") and not step and last and (today - last).days >= 7:
                out["no reply yet"].append(dict(tab=tab, days=(today - last).days, **tidy(row)))
    out["due"].sort(key=lambda row: -row["days_late"])
    return out


def cmd_plan(args):
    """The networking plan in working order: who to answer, who to chase, and who to contact next."""
    tracker, today = Tracker(args.tracker), date.today()
    answer, chase, fresh, progress, unranked = [], [], [], {}, 0
    for tab in CONTACT_TABS:
        for _, row in tracker.rows(tab):
            status, level = str(row.get("Status") or ""), str(row.get("Priority") or "")
            step, last = to_date(row.get("Next step date")), to_date(row.get("Last contact"))
            count = progress.setdefault(level or "Not ranked", {"not contacted": 0, "waiting": 0, "talking": 0, "finished": 0})
            to_start = status in ("", "To ask", "To contact")
            count["finished" if status in DONE_CONTACTS else "not contacted" if to_start
                  else "talking" if status in ("Replied", "In conversation") else "waiting"] += 1
            if status in DONE_CONTACTS and not (step and step <= today and row.get("Next step")):
                continue
            unranked += not level
            if step and step > today:
                continue
            item = dict(tab=tab, **tidy(row))
            rank = CHOICES["Priority"].index(level) if level in CHOICES["Priority"] else len(CHOICES["Priority"])
            close = str(row.get("How well") or "")
            tie = CHOICES["How well"].index(close) if close in CHOICES["How well"] else len(CHOICES["How well"])
            waited = (today - last).days if last else 0
            if to_start:
                fresh.append(((rank, not step, tie), item))
            elif status in ("Replied", "In conversation") or status in DONE_CONTACTS:
                answer.append(((rank, -waited), item))
            elif step or not last or waited >= 7:
                chase.append(((rank, -waited), dict(item, days_since_contact=waited if last else None)))

    def ordered(found):
        return [item for _, item in sorted(found, key=lambda pair: pair[0])]
    return {"today": today.isoformat(), "answer or book": ordered(answer), "chase": ordered(chase),
            "contact next": ordered(fresh)[:args.limit], "still to contact": len(fresh),
            "not ranked": unranked, "progress": progress}


def cmd_stale(args):
    tracker, today, out = Tracker(args.tracker), date.today(), []
    for tab in ("Jobs", "People", "Headhunters", "Investors"):
        active = {"Applied", "Interviewing", "Offer"} if tab == "Jobs" else {
            "Invited", "Asked", "Contacted", "Followed up", "Replied", "In conversation"}
        for _, row in tracker.rows(tab):
            moved = to_date(row.get("Last update")) or to_date(row.get("Last contact")) or to_date(row.get("Date found"))
            step = to_date(row.get("Next step date"))
            if str(row.get("Status") or "") in active and not (step and step >= today):
                if moved is None or (today - moved).days >= args.days:
                    out.append(dict(tab=tab, days_quiet=(today - moved).days if moved else None, **tidy(row)))
    return {"older_than_days": args.days, "count": len(out), "rows": out}


def cmd_archive(args):
    """Move finished jobs out of the way. They stay in Archive so the search never offers them again."""
    with writing(args.tracker):
        tracker = Tracker(args.tracker)
        moving = [(r, row) for r, row in tracker.rows("Jobs") if row.get("Status") in DONE_JOBS]
        if not moving:
            return {"archived": []}
        known = set(tracker.headers("Archive"))
        extra = [name for name in tracker.headers("Jobs") if name not in known]
        for name in extra:  # keep columns the user added
            tracker.sheet("Archive").cell(1, len(known) + 1, name)
            known.add(name)
        at = tracker.first_empty("Archive")
        for _, row in moving:
            for name, value in row.items():
                if name in DATE_COLUMNS and to_date(value) is None:
                    value = None
                tracker.put("Archive", at, name, value)
            tracker.put("Archive", at, "Archived on", date.today())
            at += 1
        for r, _ in reversed(moving):
            tracker.sheet("Jobs").delete_rows(r)
        relink(tracker.sheet("Jobs"))
        tracker.save()
    return {"archived": [{"id": row.get("ID"), "job": row.get("Job title"), "company": row.get("Company"),
                          "status": row.get("Status")} for _, row in moving]}


def relink(sheet):
    """Deleting rows moves the text but not the links, so point each link at its own cell again."""
    for line in sheet.iter_rows(min_row=2):
        for cell in line:
            value = cell.value
            cell.hyperlink = value if isinstance(value, str) and re.match(r"https?://\S+$", value) else None


def cmd_connections(args):
    """Match LinkedIn's own export (Connections.csv) against the companies in the tracker."""
    try:
        text = Path(args.csv).read_text(encoding="utf-8-sig")
    except (FileNotFoundError, UnicodeDecodeError) as err:
        raise TrackerError(f"Could not read {args.csv}: {err}", 2)
    lines = text.splitlines()
    start = next((i for i, line in enumerate(lines) if line.startswith("First Name,")), None)
    if start is None:
        raise TrackerError("This does not look like LinkedIn's Connections.csv (no 'First Name' row).")
    people = list(csv.DictReader(lines[start:]))
    with writing(args.tracker):
        tracker = Tracker(args.tracker)
        targets = {}
        for tab in ("Companies", "Jobs"):
            for _, row in tracker.rows(tab):
                if company_key(row.get("Company")) and row.get("Status") not in DONE_JOBS | {"Dropped"}:
                    targets.setdefault(company_key(row["Company"]), row["Company"])
        seen = set()
        for _, row in tracker.rows("People"):
            seen |= identities("People", row)
        number, at, added = tracker.next_id("People"), tracker.first_empty("People"), []
        wanted, others = [words(r) for r in (args.roles or "").split(",") if words(r)], []
        for person in people:
            company = targets.get(company_key(person.get("Company")))
            name = f"{person.get('First Name') or ''} {person.get('Last Name') or ''}".strip()
            if not name:
                continue
            if not company:  # the rest of the network: show the ones whose job makes them useful
                role = f" {' '.join(words(person.get('Position')))} "
                other = {"Name": name, "Company": person.get("Company"), "LinkedIn": person.get("URL")}
                if any(f" {' '.join(r)} " in role for r in wanted) and not identities("People", other) & seen:
                    others.append(dict(tidy(other), Role=person.get("Position")))
                continue
            row = {"Name": name, "Company": company, "Role": person.get("Position"),
                   "How I know them": "LinkedIn connection", "How well": "Only connected",
                   "LinkedIn": person.get("URL"), "Status": "To ask"}
            if identities("People", row) & seen:
                continue
            seen |= identities("People", row)
            for key, value in dict(row, ID=number).items():
                tracker.put("People", at, key, value)
            added.append({"id": number, "name": name, "company": company, "role": person.get("Position")})
            number, at = number + 1, at + 1
        if added:
            tracker.save()
    return {"connections read": len(people), "companies compared": len(targets), "added": added,
            "others with these roles": len(others), "not added yet": others[:200]}


def cmd_summary(args):
    tracker, week, out = Tracker(args.tracker), date.today() - timedelta(days=7), {}
    for tab in TABS:
        counts, total = {}, 0
        for _, row in tracker.rows(tab):
            total += 1
            status = str(row.get("Status") or "no status")
            counts[status] = counts.get(status, 0) + 1
        out[tab] = {"total": total, "by status": counts}
    jobs = [row for tab in ("Jobs", "Archive") for _, row in tracker.rows(tab)]
    contacts = [row for tab in CONTACT_TABS for _, row in tracker.rows(tab)]
    out["last 7 days"] = {
        "jobs found": sum(1 for r in jobs if (to_date(r.get("Date found")) or date.min) >= week),
        "people contacted": sum(1 for r in contacts if (to_date(r.get("Last contact")) or date.min) >= week),
    }
    return out


def cmd_check(args):
    tracker, problems = Tracker(args.tracker), []
    for tab, spec in TABS.items():
        if tab not in tracker.book.sheetnames:
            problems.append(f"The '{tab}' tab is missing. Run init to add it.")
            continue
        headers, ids = tracker.headers(tab), set()
        for name, _ in spec["columns"]:
            if name not in headers:
                problems.append(f"{tab}: column '{name}' is missing. Run init to add it.")
        for r, row in tracker.rows(tab):
            where = f"{tab} row {r}"
            if row.get("ID") in (None, ""):
                problems.append(f"{where}: no ID (added by hand). Run: check --fix")
            elif row["ID"] in ids:
                problems.append(f"{where}: ID {row['ID']} is used twice.")
            ids.add(row.get("ID"))
            if spec["status"] and row.get("Status") not in spec["status"]:
                problems.append(f"{where}: status '{row.get('Status') or ''}' is not one of the choices.")
            for name in DATE_COLUMNS & set(headers):
                if row.get(name) not in (None, "") and to_date(row[name]) is None:
                    problems.append(f"{where}: '{row[name]}' in '{name}' is not a date.")
    fixed = 0
    if args.fix:
        with writing(args.tracker):
            tracker = Tracker(args.tracker)
            for tab in TABS:
                if tab in tracker.book.sheetnames and "ID" in tracker.headers(tab):
                    for r, row in tracker.rows(tab):
                        if row.get("ID") in (None, ""):
                            tracker.put(tab, r, "ID", tracker.next_id(tab))
                            fixed += 1
                        if TABS[tab]["status"] and not row.get("Status") and "Status" in tracker.headers(tab):
                            tracker.put(tab, r, "Status", TABS[tab]["status"][0])
                            fixed += 1
            if fixed:
                tracker.save()
        args.fix = False
        return dict(cmd_check(args), fixed=fixed)
    return {"ok": not problems, "problems": problems}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Read and write the job search tracker.")
    parser.add_argument("--tracker", default=str(DEFAULT_TRACKER), help="path to tracker.xlsx")
    sub = parser.add_subparsers(dest="command", required=True)
    tabs = [t for t in TABS if t != "Archive"]
    sub.add_parser("init")
    p = sub.add_parser("add")
    p.add_argument("tab", choices=tabs)
    p.add_argument("--data")
    p.add_argument("--file")
    p.add_argument("--allow-duplicate", action="store_true")
    p = sub.add_parser("update")
    p.add_argument("tab", choices=tabs)
    p.add_argument("id")
    p.add_argument("--data")
    p.add_argument("--file")
    p = sub.add_parser("list")
    p.add_argument("tab", choices=list(TABS))
    p.add_argument("--status")
    sub.add_parser("find").add_argument("text")
    sub.add_parser("who").add_argument("company")
    sub.add_parser("due").add_argument("--within", type=int, default=0, help="days ahead")
    sub.add_parser("stale").add_argument("--days", type=int, default=14)
    sub.add_parser("archive")
    p = sub.add_parser("plan")
    p.add_argument("--limit", type=int, default=10, help="how many new people to show")
    p = sub.add_parser("connections")
    p.add_argument("csv")
    p.add_argument("--roles", help="also show other connections with these words in their job title, separated by commas")
    sub.add_parser("summary")
    sub.add_parser("check").add_argument("--fix", action="store_true")
    args = parser.parse_args(argv)
    args.tracker = Path(args.tracker)
    with contextlib.suppress(AttributeError, ValueError):
        sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles
    try:
        result = globals()["cmd_" + args.command](args)
    except TrackerError as err:
        print(json.dumps({"error": str(err)}, ensure_ascii=False, indent=2))
        return err.code
    print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
    if args.command == "add" and any(r["result"] == "error" for r in result["rows"]):
        return 1
    return 0 if result.get("ok", True) else 1


if __name__ == "__main__":
    sys.exit(main())
