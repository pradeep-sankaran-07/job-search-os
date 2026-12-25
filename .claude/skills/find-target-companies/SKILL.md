---
name: find-target-companies
description: >-
  Build or refresh the list of companies to aim for, in the Companies tab. Use for "which companies should I target", "add companies like X", or during setup. Not for researching one company in depth (use research-company).
---

# Find target companies

If you have not read `AGENTS.md` (in the top folder) in this chat, read it now: its rules apply here.

A good list lets the search look where jobs are published first, and tells them who to ask for introductions.

1. Read the profile and `my-search/market-map.md`. If there is no map, run `map-market` first. Check what is there already: `python3 scripts/tracker.py list Companies`.
2. With `run-research`, find 25 to 40 companies that fit on place, size, industry and level. Mix well-known names with less obvious ones: competitors of companies they liked, companies that recently raised money or opened an office near them, and companies owned by the same investors.
3. For each one confirm on the web that it is active and hires in a place that works for them. Find the real careers page and open it. If it leads to a hiring site (Greenhouse, Lever, Ashby, SmartRecruiters, Workable, Recruitee, Teamtailor, Personio), save that link instead, because it can be read automatically.
4. Set a tier: `1` they would say yes to a call tomorrow, `2` good fit, `3` worth watching. Keep tier 1 to about ten.
5. Add them to Companies with Tier, Location, Size or stage, Why it fits (one sentence about them, not a slogan), Careers page, and Owner or investor when known.
6. Show the list by tier. Ask which to drop and which are missing, and update it.

If they want a bigger list, run another round of `run-research` yourself.

A company without an open job still belongs on the list. That is where an introduction works best.
