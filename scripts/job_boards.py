#!/usr/bin/env python3
"""Read open jobs from companies' own public job feeds, and check if one job is still open.

Many careers pages run on a few hiring systems that publish their open jobs as
a public feed. Reading the feed is quicker and more reliable than reading the
page. No login, no keys, nothing to install.

  python3 scripts/job_boards.py search --titles "Head of Marketing,Marketing Director"
      looks at every company with a careers page in the tracker
  python3 scripts/job_boards.py search --titles "Nurse" --company Acme --url https://acme.com/careers
  python3 scripts/job_boards.py check https://jobs.lever.co/acme/1234

`check` answers live, closed or unsure. "unsure" means: open it in a browser.
Exit codes: 0 live or done, 1 closed, 2 unsure or wrong usage.
"""
from __future__ import annotations

import argparse
import contextlib
import html
import json
import re
import ssl
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tracker as tracker_tools  # noqa: E402

AGENT = "Mozilla/5.0 (compatible; job-search-os; personal job search)"
LOGIN_SITES = ("linkedin.com", "indeed.", "glassdoor.", "xing.com", "wellfound.com")
MAX_BYTES = 40_000_000


class Unreachable(Exception):
    def __init__(self, message, status=None):
        super().__init__(message)
        self.status = status


def ssl_context():
    # Python from python.org on a Mac has no certificates until certifi is there.
    with contextlib.suppress(Exception):
        import certifi
        context = ssl.create_default_context()
        context.load_verify_locations(certifi.where())
        return context
    return ssl.create_default_context()


def fetch(url, timeout=25):
    """Return (final url, text)."""
    if urlparse(url).scheme not in ("http", "https"):
        raise Unreachable("not a web link")
    request = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(request, timeout=timeout, context=ssl_context()) as reply:
            raw = reply.read(MAX_BYTES)
            charset = reply.headers.get_content_charset() or "utf-8"
            return reply.geturl(), raw.decode(charset, "replace")
    except urllib.error.HTTPError as err:
        raise Unreachable(f"the site answered {err.code}", err.code)
    except (urllib.error.URLError, OSError, ValueError, LookupError) as err:
        raise Unreachable(f"could not reach the site ({getattr(err, 'reason', err)})")


def fetch_json(url):
    try:
        return json.loads(fetch(url)[1])
    except json.JSONDecodeError:
        raise Unreachable("the feed did not contain a job list")


def text_of(markup, limit=400):
    text = html.unescape(html.unescape(str(markup or "")))
    text = re.sub(r"<(script|style).*?</\1>", " ", text, flags=re.S | re.I)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text)).strip()[:limit]


def job(title, link, location="", posted="", about="", remote=None):
    return {"title": (title or "").strip(), "link": link, "location": location or "",
            "posted": str(posted or "")[:10], "remote": remote, "about": text_of(about)}


def from_millis(value):
    with contextlib.suppress(TypeError, ValueError, OSError, OverflowError):
        return datetime.fromtimestamp(int(value) / 1000, timezone.utc).date().isoformat()
    return ""


# --- one reader per hiring system ---------------------------------------------

def greenhouse(name, _):
    data = fetch_json(f"https://boards-api.greenhouse.io/v1/boards/{quote(name)}/jobs?content=true")
    return [job(j.get("title"), j.get("absolute_url"), (j.get("location") or {}).get("name"),
                j.get("first_published") or j.get("updated_at"), j.get("content")) for j in data.get("jobs", [])]


def lever(name, link):
    host = "api.eu.lever.co" if "eu.lever.co" in link else "api.lever.co"
    data = fetch_json(f"https://{host}/v0/postings/{quote(name)}?mode=json")
    if not isinstance(data, list):
        raise Unreachable("the feed did not contain a job list")
    return [job(j.get("text"), j.get("hostedUrl"),
                ", ".join((j.get("categories") or {}).get("allLocations") or
                          filter(None, [(j.get("categories") or {}).get("location")])),
                from_millis(j.get("createdAt")), j.get("descriptionPlain"),
                {"remote": True, "onsite": False}.get(j.get("workplaceType"))) for j in data]


def ashby(name, _):
    data = fetch_json(f"https://api.ashbyhq.com/posting-api/job-board/{quote(name)}")
    out = []
    for j in data.get("jobs", []):
        if j.get("isListed") is False:
            continue
        places = [j.get("location")] + [s.get("location") for s in j.get("secondaryLocations") or []]
        out.append(job(j.get("title"), j.get("jobUrl"), ", ".join(p for p in places if p),
                       j.get("publishedAt"), j.get("descriptionPlain") or j.get("descriptionHtml"), j.get("isRemote")))
    return out


def smartrecruiters(name, _):
    base = f"https://api.smartrecruiters.com/v1/companies/{quote(name)}/postings?limit=100&offset="
    first = fetch_json(base + "0")
    pages = [first]
    offsets = range(100, min(first.get("totalFound", 0), 5000), 100)
    if offsets:
        with ThreadPoolExecutor(max_workers=5) as pool:
            pages += pool.map(lambda offset: fetch_json(base + str(offset)), offsets)
    out = []
    for j in (j for page in pages for j in page.get("content", [])):
        place = j.get("location") or {}
        out.append(job(j.get("name"), f"https://jobs.smartrecruiters.com/{quote(name)}/{j.get('id')}",
                       place.get("fullLocation") or ", ".join(filter(None, [place.get("city"), place.get("country")])),
                       j.get("releasedDate"), "", place.get("remote")))
    return out


def workable(name, _):
    data = fetch_json(f"https://apply.workable.com/api/v1/widget/accounts/{quote(name)}?details=true")
    return [job(j.get("title"), j.get("url"), ", ".join(filter(None, [j.get("city"), j.get("country")])),
                j.get("published_on") or j.get("created_at"), j.get("description"), j.get("telecommuting"))
            for j in data.get("jobs", [])]


def recruitee(name, _):
    data = fetch_json(f"https://{name}.recruitee.com/api/offers/")
    return [job(j.get("title"), j.get("careers_url"), j.get("location"), j.get("published_at"),
                j.get("description"), j.get("remote")) for j in data.get("offers", [])]


def read_xml(text):
    if "<!DOCTYPE" in text[:2000].upper() or "<!ENTITY" in text.upper():
        raise Unreachable("the feed could not be read")
    try:
        return ET.fromstring(text.encode("utf-8"))
    except ET.ParseError:
        raise Unreachable("the feed could not be read")


def teamtailor(origin, _):
    out = []
    for item in read_xml(fetch(origin + "/jobs.rss")[1]).iter("item"):
        ns = "{https://teamtailor.com/locations}"
        places = [n.text for n in item.iter(ns + "city") if n.text] or [n.text for n in item.iter(ns + "name") if n.text]
        posted = item.findtext("pubDate") or ""
        with contextlib.suppress(ValueError):
            posted = datetime.strptime(posted, "%a, %d %b %Y %H:%M:%S %z").date().isoformat()
        out.append(job(item.findtext("title"), item.findtext("link"), ", ".join(places), posted,
                       item.findtext("description"), item.findtext("remoteStatus") == "fully" or None))
    return out


def personio(origin, _):
    out = []
    for item in read_xml(fetch(origin + "/xml")[1]).iter("position"):
        about = " ".join(n.text or "" for n in item.iter("value"))
        out.append(job(item.findtext("name"), f"{origin}/job/{item.findtext('id')}", item.findtext("office"),
                       item.findtext("createdAt"), about))
    return out


READERS = {
    "Greenhouse": greenhouse, "Lever": lever, "Ashby": ashby, "SmartRecruiters": smartrecruiters,
    "Workable": workable, "Recruitee": recruitee, "Teamtailor": teamtailor, "Personio": personio,
}
NAME = r"([A-Za-z0-9][A-Za-z0-9._%-]*)"
PATTERNS = [
    ("Greenhouse", r"greenhouse\.io/embed/job_board(?:/js)?\?(?:[^\"'\s]*&(?:amp;)?)?for=" + NAME),
    ("Greenhouse", r"boards-api\.greenhouse\.io/v1/boards/" + NAME),
    ("Greenhouse", r"(?:boards|job-boards)(?:\.eu)?\.greenhouse\.io/(?!embed|v1)" + NAME),
    ("Lever", r"(?:jobs|api)(?:\.eu)?\.lever\.co/(?:v0/postings/)?" + NAME),
    ("Ashby", r"(?:jobs\.ashbyhq\.com|api\.ashbyhq\.com/posting-api/job-board)/" + NAME),
    ("SmartRecruiters", r"(?:careers|jobs)\.smartrecruiters\.com/" + NAME),
    ("SmartRecruiters", r"api\.smartrecruiters\.com/v1/companies/" + NAME),
    ("Workable", r"apply\.workable\.com/(?:api/v\d/(?:widget/)?accounts/)?(?!api/|j/|assets|static)" + NAME),
    ("Recruitee", r"https?://(?!www\.|api\.|docs\.|careers\.)([a-z0-9-]+)\.recruitee\.com"),
    ("Teamtailor", r"(https?://(?!www\.|api\.|assets|app\.)[a-z0-9.-]+\.teamtailor\.com)"),
    ("Personio", r"(https?://[a-z0-9-]+\.jobs\.personio\.(?:de|com|es))"),
]


def detect(text):
    """Find the hiring system named in a link or in a page's code."""
    for system, pattern in PATTERNS:
        found = re.search(pattern, text, re.I)
        if found:
            return system, found.group(1), found.group(0)
    return None


def open_jobs(url):
    """Return (hiring system, jobs) for a careers page. Raises Unreachable when there is no feed."""
    url = url.strip() if "://" in url else "https://" + url.strip()
    if any(site in (urlparse(url).hostname or "") for site in LOGIN_SITES):
        raise Unreachable("this site needs a browser")
    found = detect(url)
    if not found:
        final, page = fetch(url)
        found = detect(final) or detect(html.unescape(page).replace("\\/", "/"))
        if not found and "teamtailor" in page.lower():
            p = urlparse(final)
            found = ("Teamtailor", f"{p.scheme}://{p.netloc}", final)
        if not found:
            raise Unreachable("no public job feed found on this page")
    system, name, link = found
    return system, READERS[system](name, link)


# --- matching titles ----------------------------------------------------------

def title_fits(title, wanted):
    """Every word of a wanted title must be in the job title, in any order ('VP' equals 'Vice President')."""
    have = set(tracker_tools.title_key(title).split())
    return any(key and set(key.split()) <= have for key in map(tracker_tools.title_key, wanted))


def place_fits(job_, places):
    """Keep a job when a wanted place is named, when it is remote, or when no place is given."""
    text = " ".join(tracker_tools.words(job_["location"]))
    return not places or not text or bool(job_["remote"]) or "remote" in text or any(
        " ".join(tracker_tools.words(place)) in text for place in places)


def known_jobs(path):
    """Jobs already in the tracker or its archive, so they are not offered twice."""
    if not Path(path).exists():
        return set()
    book = tracker_tools.Tracker(path)
    return {key for tab in ("Jobs", "Archive") for _, row in book.rows(tab)
            for key in tracker_tools.identities(tab, row)}


def cmd_search(args):
    wanted = [t.strip() for t in args.titles.split(",") if t.strip()]
    places = [p.strip() for p in (args.places or "").split(",") if p.strip()]
    if args.url:
        companies = [{"Company": args.company or args.url, "Careers page": args.url}]
    else:
        book = tracker_tools.Tracker(args.tracker)
        companies = [row for _, row in book.rows("Companies") if row.get("Status") != "Dropped"]
        if args.tier:
            companies = [row for row in companies if str(row.get("Tier") or "") in args.tier.split(",")]
    results, browser, read = [], [], []
    known = known_jobs(args.tracker)
    oldest = (date.today() - timedelta(days=args.since)).isoformat() if args.since else ""

    def look(row):
        if not row.get("Careers page"):
            return row, None, "no careers page in the tracker"
        try:
            return row, open_jobs(str(row["Careers page"])), None
        except Unreachable as err:
            return row, None, str(err)
        except Exception as err:  # a feed in an unexpected shape must not stop the other companies
            return row, None, f"the feed could not be read ({type(err).__name__})"

    with ThreadPoolExecutor(max_workers=6) as pool:
        for row, found, problem in pool.map(look, companies):
            name = row.get("Company")
            if problem or not found[1]:
                browser.append({"company": name, "careers page": row.get("Careers page"),
                                "reason": problem or f"the {found[0]} feed is empty, which can also mean they moved"})
                continue
            system, jobs = found
            hits = [dict(company=name, **j) for j in jobs if title_fits(j["title"], wanted) and place_fits(j, places)]
            hits = [j for j in hits if not j["posted"] or j["posted"] >= oldest]
            fresh = [j for j in hits if not known & tracker_tools.identities(
                "Jobs", {"Company": name, "Job title": j["title"], "Link": j["link"]})]
            read.append({"company": name, "system": system, "open jobs": len(jobs), "matching": len(hits),
                         "already in tracker": len(hits) - len(fresh)})
            hits = fresh
            results += hits
    return {"titles": wanted, "matches": results, "companies read": read, "check in a browser": browser}, 0


# --- is this job still open? --------------------------------------------------

CLOSED = [
    "no longer accepting applications", "no longer available", "no longer active", "no longer open",
    "position has been filled", "position was filled", "role has been filled", "job has been filled",
    "job has expired", "job posting has expired", "vacancy has expired", "this posting is closed",
    "applications are closed", "applications have closed", "job not found", "page not found",
    "stillingen er ikke lenger", "annonsen er utløpt", "tjänsten är inte längre", "stillingen er besat",
    "stelle ist nicht mehr verfügbar", "stelle ist bereits besetzt", "vacature is gesloten", "offre n'est plus disponible",
    "oferta ya no está disponible",
]


def posting_data(page):
    """JobPosting details that sites embed for search engines."""
    def walk(node):
        if isinstance(node, list):
            for item in node:
                yield from walk(item)
        elif isinstance(node, dict):
            kind = node.get("@type")
            if kind == "JobPosting" or (isinstance(kind, list) and "JobPosting" in kind):
                yield node
            for value in node.values():
                if isinstance(value, (list, dict)):
                    yield from walk(value)
    for block in re.findall(r"<script[^>]*application/ld\+json[^>]*>(.*?)</script>", page, re.S | re.I):
        with contextlib.suppress(json.JSONDecodeError):
            yield from walk(json.loads(block, strict=False))


def check(url, title=""):
    host, path = (urlparse(url).hostname or "").lower(), urlparse(url).path.strip("/").split("/")
    if any(site in host for site in LOGIN_SITES):
        return "unsure", "this site needs a browser with you signed in"
    try:
        if host.endswith("greenhouse.io") and "jobs" in path:
            name, ident = path[path.index("jobs") - 1], path[path.index("jobs") + 1]
            data = fetch_json(f"https://boards-api.greenhouse.io/v1/boards/{quote(name)}/jobs/{quote(ident)}")
            return "live", f"in the company's own feed: {data.get('title')}"
        if host.endswith("lever.co") and len(path) >= 2:
            api = "api.eu.lever.co" if ".eu." in host else "api.lever.co"
            data = fetch_json(f"https://{api}/v0/postings/{quote(path[0])}/{quote(path[1])}")
            return "live", f"in the company's own feed: {data.get('text')}"
        if host == "jobs.ashbyhq.com" and len(path) >= 2:
            for item in ashby(path[0], url):
                if path[1] in (item["link"] or ""):
                    return "live", f"in the company's own feed: {item['title']}"
            return "closed", "not in the company's own feed any more"
        if host.endswith("smartrecruiters.com") and len(path) >= 2:
            ident = re.match(r"\d+", path[1])
            if ident:
                data = fetch_json(f"https://api.smartrecruiters.com/v1/companies/{quote(path[0])}/postings/{ident.group()}")
                return ("closed", "the feed says it is not active") if data.get("active") is False else (
                    "live", f"in the company's own feed: {data.get('name')}")
        final, page = fetch(url)
    except Unreachable as err:
        if err.status in (404, 410):
            return "closed", str(err)
        return "unsure", str(err)
    except (IndexError, AttributeError):
        return "unsure", "this link does not point to one job"
    visible = text_of(page, 200_000).casefold()
    for phrase in CLOSED:
        if phrase in visible:
            return "closed", f"the page says '{phrase}'"
    for posting in posting_data(page):
        until = tracker_tools.to_date(posting.get("validThrough"))
        if until and until < date.today():
            return "closed", f"the deadline was {until}"
        if not title or title_fits(posting.get("title") or "", [title]):
            return "live", f"published as an open job: {posting.get('title')}"
    if len(urlparse(final).path.strip("/")) < len(urlparse(url).path.strip("/")) * 0.6:
        return "closed", "the link now leads to a general page"
    return "unsure", "the page does not say; open it in a browser and look for a working Apply button"


def cmd_check(args):
    status, reason = check(args.url, args.title or "")
    return {"status": status, "reason": reason, "link": args.url, "checked": date.today().isoformat()}, {
        "live": 0, "closed": 1}.get(status, 2)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Read companies' public job feeds.")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("search")
    p.add_argument("--titles", required=True, help="wanted job titles, separated by commas")
    p.add_argument("--places", help="wanted places, separated by commas; remote jobs are always kept")
    p.add_argument("--company")
    p.add_argument("--url", help="one careers page, instead of the Companies tab")
    p.add_argument("--tier", help="only these tiers, for example 1 or 1,2")
    p.add_argument("--since", type=int, help="only jobs posted in the last N days")
    p.add_argument("--tracker", type=Path, default=tracker_tools.DEFAULT_TRACKER)
    p = sub.add_parser("check")
    p.add_argument("url")
    p.add_argument("--title", help="the job title you expect")
    args = parser.parse_args(argv)
    with contextlib.suppress(AttributeError, ValueError):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        result, code = {"search": cmd_search, "check": cmd_check}[args.command](args)
    except tracker_tools.TrackerError as err:
        result, code = {"error": str(err)}, 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main())
