---
name: find-new-contacts
description: >-
  Find people outside the person's network who could help them get this kind of job, and prepare a first email or LinkedIn message. Use for "who else should I contact", "cold email", "cold message", "I do not know anyone there", and when building the networking plan. Not for search firms (use find-headhunters) or investment firms (use find-investors).
---

# Find new contacts

If you have not read `AGENTS.md` (in the top folder) in this chat, read it now: its rules apply here.

Who is worth writing to depends on the role, so think about it first. Do not use the same list for everyone.

1. Take the kinds of people from `my-search/market-map.md`. If there is no map, run `map-market` first. For one company or job, ask again: who decides on this hire, who hears about it early, and who is asked for names? People often forgotten:
   - The person who would be their manager, or that person's manager.
   - The founder or managing director of a small company.
   - In-house recruiters at tier 1 companies.
   - People who do this job there now, or who left it recently.
   - People who see many employers: advisers, suppliers, trainers, professional associations, unions, organisers of groups.
   - For a leadership search: board members and operating partners.
2. Tell them which kinds you chose and why, in one line each.
3. Find about ten people with `run-research`. Do the whole search yourself. Give it the kinds you chose, and start with `Strong` jobs and tier 1 companies where they know nobody. If LinkedIn is `browser`, also use the company's People tab within the limits in `AGENTS.md`.
4. First look for someone in between: `python3 scripts/tracker.py who "<company>"` and shared contacts on LinkedIn. An introduction works better than a cold message.
5. Add them to People: Name, Company, Role, LinkedIn, "How well" as `Not met yet`, Priority, Approach, and in Notes the one real reason to write to this person. No real reason means leave them out.
6. Choose the approach for each one, best first:
   1. An introduction by someone they know.
   2. Email, if the address is published. Never guess one.
   3. A LinkedIn connection request with a note, if they are not connected.
   4. The phone number or name given in a job ad, a form on the site, or meeting at an event.
7. Draft with `write-message`, the parts about people they do not know and LinkedIn connection requests. Write to a few people well. Never prepare one text for many people.
