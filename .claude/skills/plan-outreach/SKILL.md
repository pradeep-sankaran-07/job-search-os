---
name: plan-outreach
description: >-
  Build the networking plan from the person's whole network, rank everyone high, medium or low, and work down it: who to contact next, who to chase, who is still missing. Use for "plan my networking", "who should I contact", "who do I chase", during setup, and in the Monday and weekday routines.
---

# The networking plan

If you have not read `AGENTS.md` (in the top folder) in this chat, read it now: its rules apply here.

This is one plan for the whole search, not a new list every week. Build it once, work down it from the top, and add to it as you learn. The names are in the tracker (People, Headhunters, Investors). The thinking and the scan progress are in `my-search/networking-plan.md`.

It has four parts: go through the people they know, have conversations, follow through, and reach useful people they do not know yet.

## Build it (first time, or when the file is missing)

1. Create `my-search/networking-plan.md` from `templates/networking-plan.md`. Read `my-search/market-map.md`. If there is no map, run `map-market` first.
2. **Their network.** Run `map-linkedin-contacts`. Search their email for people they wrote with about work in the past few years. Ask who is missing: former managers, colleagues who moved on, customers, suppliers, fellow students.
3. **People who place or influence.** Run `find-headhunters`. For a leadership search, run `find-investors`.
4. **People they do not know yet.** Run `find-new-contacts`.
5. **Rank everyone** in the Priority column:
   - `High`: likely to answer, and can help with a `Strong` job, a tier 1 company or this exact kind of role. This includes recruiters who fill such roles now and investors they can be introduced to. About ten to fifteen names.
   - `Medium`: one of the two. Knows them well but has no clear link, or has a good link but hardly knows them. The best new contacts start here.
   - `Low`: worth a friendly message later.
6. **Say how to approach each one** in the Approach column: introduction, email, LinkedIn request or another way. The market map has the best way for each kind.
7. Show the High names with one reason each, and how many are Medium and Low. Ask what to change. They know these people and you do not. Then write the first three messages.

## Work down it (every other time)

1. If the market map is missing or older than three months, run `map-market`. If the scan in the plan file is not finished, or LinkedIn or email was connected since, do the next part first. If it finished more than two months ago, offer to look again for new contacts and job changes.
2. Check for replies, as in "Keep track" below.
3. Run `python3 scripts/tracker.py plan` and go in this order:
   1. **Answer or book**: replies, thank-yous, calls to arrange. Offer `prepare-call`.
   2. **Chase**: people who have not answered. Follow up as in `write-message`. If a High contact stays silent after that, look for another way to the same company, and research it if there is none.
      For `Invited`, check whether they accepted. If yes, draft the first real message the same day. If not after two weeks, try email or another person. Never send a second request.
   3. **Contact next**: High first, then Medium, then Low. Keep to the pace in the profile.
4. Rank anyone who is "not ranked". Move people up or down when things change: a new `Strong` job at their company makes them High.
5. Ask one person for one thing at a time. Do not ask the same person again within a month, unless they offered.
6. Draft each message with `write-message`. Until they say it went out, set Next step to "Send the message" with today's date, so it comes back as a reminder.
7. When fewer than five High or Medium names are left to contact, run `find-new-contacts`, `find-headhunters` and, for a leadership search, `find-investors` again. Do it yourself and tell them what you added.

## Keep track

- **Email**: search it for the people who are waiting for an answer, and for replies about jobs they applied to.
- **LinkedIn**: read the list of messages and accepted invitations. Open only messages from people in the plan.
- **If one is not working**: help them connect it again, as in step 3 of `setup-job-search`, and ask who answered. In a scheduled run, put that question in the summary.

Record what you find with `log-update`. A reply is a fact, so you can set `Replied` without asking. If a sent message shows that they wrote to someone, set `Asked` or `Contacted` with that date. For a connection request, set `Invited`.

## Tell them

Who, why now, and the message, best first. Then one line on the plan: how many High are left, how many are waiting, how many are talking.
