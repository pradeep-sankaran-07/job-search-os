---
name: map-linkedin-contacts
description: >-
  Turn the person's LinkedIn network into a list of people who can help, in the People tab. Use for "go through my LinkedIn", "import my connections", and during setup.
---

# Map LinkedIn contacts

If you have not read `AGENTS.md` (in the top folder) in this chat, read it now: its rules apply here.

Check the LinkedIn choice in the profile. If there is none, explain the risk as in `setup-job-search`, step 4, and record their answer.

## With their downloaded contact list (`export`)

1. Ask them to download it: on LinkedIn, **Settings & Privacy**, **Data privacy**, **Get a copy of your data**, choose Connections. LinkedIn emails a link when it is ready. They save `Connections.csv` in `my-search/`.
2. Run `python3 scripts/tracker.py connections my-search/Connections.csv`. It adds only people who work at companies in the tracker.

## In their browser (`browser`)

Follow the LinkedIn rules in `AGENTS.md`: read only, at most 5 companies in a run, stop at any warning.

1. Take the tier 1 companies with nobody under People. Do the rest on other days.
2. Open the company page, then **People**. Read the direct contacts first, then people who share a contact with them.
3. For each useful person note the name, role, profile link and the shared contact. Save only these. Do not collect whole profiles or email addresses.
4. Add direct contacts to People. For someone known through a shared contact, add the shared contact, with the company under "Can introduce me to".

## Then ask them

You cannot see how well they know someone. Show the names in one list and ask for each: worked together, know well, met, or only connected? Save it in "How well". Then ask the most useful question of all: "Who have I missed? Think of former managers, colleagues who moved on, customers and partners."

Finish with the five best people to talk to first, and why.
