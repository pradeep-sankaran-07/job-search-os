---
name: find-investors
description: >-
  Find private equity, venture capital and growth investors whose companies may need a leader like this person, and the right contact there. Use for "find investors", "PE firms", "VC talent partners". Only for a leadership search.
---

# Find investors

If you have not read `AGENTS.md` (in the top folder) in this chat, read it now: its rules apply here.

Only when the profile says "Leadership search: yes". For other roles, explain that investors rarely help below director level and suggest `find-headhunters`.

Investors fill leadership jobs in the companies they own, often before the job is public. One good contact can open several companies.

1. Take the kinds of investors from `my-search/market-map.md`. If there is no map, run `map-market` first. The two most common:
   - PE (private equity) and growth: established companies that need change, scale or a sale.
   - VC (venture capital): young companies that hire their first or second leader in an area.
2. With `run-research`, find 10 to 15 firms that own at least two companies matching the profile's industry, size and place. Check the list of companies on the firm's own site.
3. For each firm find the person who deals with hiring: titles such as talent partner, head of talent, human capital, operating partner or portfolio operations. For small firms, take the partner who sits on the board of the matching company.
4. Fill "Companies they own that fit" and "Who can introduce me". Look for a real route: `python3 scripts/tracker.py find "<firm>"`, former colleagues at a company they own, founders, or advisers. Leave it empty if there is none.
5. Rank by route first, then by fit. A firm with an introducer beats a bigger firm without one. Set Priority the same way. Fill in Approach: the introducer, or the first line of a cold note about one of their companies.
6. Also add the matching companies to the Companies tab, with the firm under "Owner or investor".
7. Recommend three introductions to ask for now. Send cold notes only when those have been tried.

In conversations: say which kind of situation they are good at, not only the job title. Ask what the firm expects from the company and by when, because that is the real job. Never ask the introducer to push for a decision.
