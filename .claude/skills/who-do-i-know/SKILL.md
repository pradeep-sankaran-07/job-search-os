---
name: who-do-i-know
description: >-
  Find who could introduce the person at a company, and the best way in. Use for "who do I know at X", "how do I get in at X", and before applying to a job that matters.
---

# Who do I know there?

If you have not read `AGENTS.md` (in the top folder) in this chat, read it now: its rules apply here.

1. Run `python3 scripts/tracker.py who "<company>"`. It shows people who work there, people who can introduce them, and investors who own it.
2. Ask who else comes to mind: former colleagues, customers, suppliers, fellow students, neighbours.
3. If LinkedIn is `browser`, open the company's page, then People, and read who is a direct contact and who is known through a shared contact. If it is `export`, use `map-linkedin-contacts`.
4. Rank the routes:
   1. Someone who worked with them and works there now.
   2. Someone who worked with them and knows the hiring manager well.
   3. The owner's talent team or a recruiter who runs this search.
   4. Someone who works there and knows them a little.
   5. A direct note to the hiring manager. Few people answer these, so use it last and make it specific.
5. Test each name: "Would this person answer you within a week, and speak well of you?" If not, they are a contact, not a way in. Being connected on LinkedIn is not enough. If email is connected, check when they last wrote to each other.
6. Recommend one route, save the people to the tracker with a Priority, and offer the message with `write-message`. If there is no route, run `find-new-contacts` for this company.
