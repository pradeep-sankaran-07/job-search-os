---
name: map-linkedin-contacts
description: >-
  Go through the person's whole LinkedIn network, find who can help, and add them to the People tab. Continues where the last scan stopped. Use for "go through my LinkedIn", "import my connections", and during setup.
---

# Map LinkedIn contacts

If you have not read `AGENTS.md` (in the top folder) in this chat, read it now: its rules apply here.

Check LinkedIn in the profile. If it is not connected, do step 3 of `setup-job-search` first. Use both ways below when you can: the file has everyone, and the browser shows who can introduce them.

Read "Scan progress" in `my-search/networking-plan.md` and continue from there. Update it when you stop.

## With their downloaded contact list

1. Ask them to download it: on LinkedIn, **Settings & Privacy**, **Data privacy**, **Get a copy of your data**, choose Connections. LinkedIn emails a link when it is ready. They save `Connections.csv` in `my-search/`.
2. Run `python3 scripts/tracker.py connections my-search/Connections.csv`. It adds the people who work at companies in the tracker.
3. Then look at the rest of the network. Run it again with `--roles` and the job titles that matter for this search: people who could hire them, recruiters, talent partners, founders, and people in the same job. It lists those people without adding them. Add the useful ones.

## In their browser (`browser`)

Not when the profile says `export`. Follow the LinkedIn rules in `AGENTS.md`: read only, at most 5 companies in a run, stop at any warning.

1. Look through their own connections, with the search and filters on LinkedIn's connections page: the job titles that matter for this search, then recruiters. Then take the companies one by one, tier 1 and companies with a `Strong` job first. Do the rest on the next runs until the scan is finished.
2. Open the company page, then **People**. Read the direct contacts first, then people who share a contact with them.
3. For each useful person note the name, role, profile link and the shared contact. Save only these. Do not collect whole profiles or email addresses.
4. Add direct contacts to People. For someone known through a shared contact, add the shared contact, with the company under "Can introduce me to".

## Then ask them

You cannot see how well they know someone. Show the names in one list and ask for each: worked together, know well, met, or only connected? Save it in "How well". Then ask the most useful question of all: "Who have I missed? Think of former managers, colleagues who moved on, customers and partners."

Set a Priority for each, as in `plan-outreach`. Finish with the High names and why.
