# Weekday morning

When: Monday to Friday, 07:30 (or the time in the profile).

Run this without asking questions. Read `AGENTS.md` and `my-search/profile.md` first.

1. If there is a `my-search/waiting-*.json` file, add its rows to the tracker and delete it.
2. Check that Chrome, LinkedIn and email work. If one does not, go on with the rest, and put it first in the summary with the clicks to fix it.
3. Run the skill `search-jobs`.
4. Check email and LinkedIn for replies, as in "Keep track" in the skill `plan-outreach`, and record them.
5. Run `python3 scripts/tracker.py due` and `python3 scripts/tracker.py plan`. Draft an answer to each reply, and each follow-up that is due, with the skill `write-message`.
6. Add one line to `my-search/log.md`: the date, "weekday morning", new jobs added, and anything that did not work.
7. Finish with a summary they can read in one minute:
   - **Do today**: at most three things, most useful first. An introduction or a reply beats a new application.
   - **New jobs**: title, company, place, fit, why, and who they know there. Only the best five; the rest are in the tracker.
   - **Replies and people to chase**: who, how long it has been, and the draft, ready to copy. At most five, High first. Include messages that were drafted but not sent.
   - **Could not check**: sites or companies that failed, in one line.

If nothing is new, say so in one line. Never pad it.
