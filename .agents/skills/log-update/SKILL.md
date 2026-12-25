---
name: log-update
description: >-
  Record what happened: a call, an email, a reply, an application, a rejection or a decision. Use whenever the person mentions news, for example "I applied", "she replied", "the call went well".
---

# Log an update

If you have not read `AGENTS.md` (in the top folder) in this chat, read it now: its rules apply here.

Do this in the same turn, before anything else.

1. Find the row: `python3 scripts/tracker.py find "<name or company>"`. If a new person came up, add them.
2. Update the status and set Next step with a date.

| They say | Do |
|---|---|
| I applied | Jobs: `Applied`, next step "Follow up" in 10 days |
| I sent the message | People: `Asked`. Headhunters or Investors: `Contacted`. Last contact today, next step date in 8 days |
| I sent the connection request | `Invited`, last contact today, next step "Check if they accepted" in 7 days |
| They accepted the request | Next step "Send the first message" today, and draft it |
| They replied, or we have a call | `Replied` or `In conversation`; for a job, `Interviewing` |
| They introduced me | `Introduced`. Draft a thank-you to the introducer |
| No, or they closed the job | `Closed`, `Said no` or `Parked`, and the reason in Notes |
| I do not want it | `Will not apply`, and why. If it is a pattern, suggest changing the profile |
| It was not a real job | `Not a real job` |

3. When a job reaches a real conversation, run `research-company` without being asked, and create or update `my-search/companies/<company>.md`. Add what was said and agreed under Timeline with the date. Keep important emails word for word. Write "my read:" before anything that is a guess.
4. After a call ask four things: what went well, what did not, what was agreed, and who else was mentioned. Add those people to the plan with a Priority.
5. Confirm in one line what you recorded, and give the next step. If a message is needed, draft it.
