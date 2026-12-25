---
name: add-job
description: >-
  Add one job the person found themselves, from a link, pasted text or a screenshot. Use when they share a job ad or say "add this job". Not for searching (use search-jobs).
---

# Add a job

If you have not read `AGENTS.md` (in the top folder) in this chat, read it now: its rules apply here.

1. Read the job from the link, text or screenshot: title, company, place, deadline, what they ask for. If they gave no link, look for the ad on the company's own careers page.
2. Check it is open: `python3 scripts/job_boards.py check <link> --title "<title>"`, or open the page. If it is closed, say so and do not add it. If there is only a screenshot and you cannot find the ad, add it with Live check "Not confirmed" and tell them.
3. Compare it with the profile. If it breaks a dealbreaker or the place does not work, say so and ask whether to add it anyway.
4. Run `python3 scripts/tracker.py who "<company>"`.
5. Add it to Jobs as in `search-jobs`, step 7. If it is already there, tell them its status.
6. If it is a `Strong` fit, write the letter. If they know nobody there, run `find-new-contacts` for this company. Then give your honest view in three lines: fit, main doubt, best way in.
