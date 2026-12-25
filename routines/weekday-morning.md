# Weekday morning

When: Monday to Friday, 07:30 (or the time in the profile).

Run this without asking questions. Read `AGENTS.md` and `my-search/profile.md` first.

1. If there is a `my-search/waiting-*.json` file, add its rows to the tracker and delete it.
2. Run the skill `search-jobs`.
3. Run `python3 scripts/tracker.py due` and draft each follow-up that is due with the skill `write-message`.
4. Add one line to `my-search/log.md`: the date, "weekday morning", new jobs added, and anything that did not work.
5. Finish with a summary they can read in one minute:
   - **Do today**: at most three things, most useful first. An introduction or a reply beats a new application.
   - **New jobs**: title, company, place, fit, why, and who they know there. Only the best five; the rest are in the tracker.
   - **Follow-ups**: each draft, ready to copy.
   - **Could not check**: sites or companies that failed, in one line.

If nothing is new, say so in one line. Never pad it.
