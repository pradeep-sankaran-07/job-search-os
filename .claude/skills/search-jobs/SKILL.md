---
name: search-jobs
description: >-
  Search for new jobs across company career pages, LinkedIn and job sites, confirm they are open, rate the fit and add them to the tracker. Use for "find jobs", "run my search", "anything new", and in the weekday morning routine. Not for one job they already have (use add-job).
---

# Search for jobs

If you have not read `AGENTS.md` (in the top folder) in this chat, read it now: its rules apply here.

Aim for a few jobs worth their time, not a long list. In a scheduled run do not ask questions.

## 1. Tidy

Run `python3 scripts/tracker.py archive`. If jobs were marked "Not a real job", note in `my-search/log.md` which site they came from and be stricter with it.

## 2. Look

Use all their titles, including local-language ones. Go through the sources in this order:

1. **Their companies.** `python3 scripts/job_boards.py search --titles "<title>,<title>" --places "<city>,<country>"`. It leaves out jobs that are already in the tracker. Then run it once more with one or two broad words for their field, such as "Sales" or "Nurse", because companies use other titles for the same job. Judge those by the ad, not the title. For companies listed under "check in a browser", open the careers page: tier 1 every day, tier 2 on Mondays.
2. **LinkedIn**, unless the profile says `export`. Follow the LinkedIn rules in `AGENTS.md`. Read their saved jobs (linkedin.com/my-items/saved-jobs), then search each title and place for the past week.
3. **Job sites in the profile**, in their signed-in Chrome. Sort by newest.
4. **Job alert emails** in their email, from the past week.
5. **Investors' job pages**, for a leadership search: the "jobs" page of firms in the Investors tab lists openings across the companies they own.
6. **Web search** for the title, the place and "careers". This only gives leads: search engines show filled jobs for months.

If a source fails, go on and mention it at the end. If Chrome, LinkedIn or email is not working, say that first, with how to fix it.

## 3. Filter

Drop anything that breaks a dealbreaker, is below their level, or is in a place that does not work. Read the location text in the ad itself. "Remote" often means one country, and "hybrid" means living nearby. If the ad does not say, do not call it remote.

## 4. Confirm it is open

Run `python3 scripts/job_boards.py check <link> --title "<title>"` for each one. For `unsure`, open the page and look for a working Apply button. Prefer the company's own link to a job site's. Leave out what you cannot confirm.

## 5. Rate

- `Strong`: level, work, industry and place all fit.
- `Possible`: one real question mark. Say which.
- Anything weaker: leave it out.

## 6. Who do they know there?

Run `python3 scripts/tracker.py who "<company>"` for each job. A contact makes a job more important than its rating suggests. For a `Strong` job, look for someone who can introduce them, with `who-do-i-know`, and set that person's Priority to High. If there is nobody, look for one person to write to with `find-new-contacts`.

## 7. Add

Add to Jobs: Job title, Company, Location, Link, Fit, Why (two short reasons and the main doubt), Who I know there, Apply by, and Live check ("Open on 2027-01-31, company feed"). Set Next step to "Ask <name> before applying" when there is a contact, otherwise "Apply".

For each `Strong` job, at most five in a run, write the letter with `write-cover-letter`.

## 8. Tell them

New jobs, best first, with the reason and the doubt. Then what you could not check. Do not list everything you rejected.
