---
name: check-setup
description: >-
  Check that the job search is set up and working, and fix what is not. Use for "something is wrong", "is everything working", "the routine did not run", or an error.
---

# Check the setup

If you have not read `AGENTS.md` (in the top folder) in this chat, read it now: its rules apply here.

Go through this quietly and fix what you can. Then report in plain words, one line each: works, or what to do.

1. **Profile**: `my-search/profile.md` exists and has titles, places and how LinkedIn is used.
2. **CV**: there is one in `my-search/cv/`.
3. **Tracker**: run `python3 scripts/tracker.py check --fix`. If a tab or column is missing, run `init`; it never removes anything. If the file is damaged, `my-search/tracker.backup.xlsx` is the version before the last change. Ask before using it.
4. **Job feeds**: `python3 scripts/job_boards.py search --titles "<their title>"`. If every company fails, this app may block websites: tell them to allow web access in its settings.
5. **Chrome, LinkedIn and email**: test each one as in step 3 of `setup-job-search`: open a job site, open LinkedIn signed in, find one email about a job. Check they are signed in to their local job sites. Fix what fails with them.
6. **Market map**: `my-search/market-map.md` exists and is less than three months old. If not, run `map-market`.
7. **Networking plan**: `my-search/networking-plan.md` exists and the scan is finished or moving. If not, run `plan-outreach`.
8. **Routines**: look at the last lines of `my-search/log.md`, and at your app's list of scheduled tasks.

| Problem | What helps |
|---|---|
| A routine did not run | The computer was off or asleep, or the app was closed. Open **Scheduled** and run it now |
| A routine stopped halfway | It was waiting for permission. Run it once by hand and choose "always allow" for the websites it uses |
| The tracker cannot be saved | It is open in Excel. Close it |
| The app does not know the skills | Say "Read AGENTS.md in this folder" |
| LinkedIn shows a warning | Stop using it in the browser, and change the profile to `export`. Use the downloaded contact list |
