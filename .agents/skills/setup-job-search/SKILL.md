---
name: setup-job-search
description: >-
  Set up a new job search, or change the profile. Use when someone opens this folder for the first time, says "set up my job search", shares a CV to start, or wants different roles, places, sites or schedule.
---

# Set up the job search

If you have not read `AGENTS.md` (in the top folder) in this chat, read it now: its rules apply here.

Goal: with about 20 minutes of their time they have a profile, a tracker, a first list of companies, a networking plan, and three routines on a schedule. If part of it exists, continue from there.

## 1. Say what will happen

Two sentences: you will read their CV, ask some questions, connect Chrome, LinkedIn and email, and build their list of companies and their networking plan. Everything stays in this folder on their computer.

## 2. Prepare quietly

1. Make `my-search/cv`, `my-search/letters` and `my-search/companies`.
2. Run `python3 scripts/tracker.py init`. If it says openpyxl is missing, run `python3 -m pip install --user openpyxl certifi` and try again. If that answers "externally-managed-environment", add `--break-system-packages` to the same command: with `--user` it only adds these two packages for this person. On a Mac without Python, a box can appear asking to install "command line developer tools". Tell them it comes from Apple, is free and takes a few minutes, and that they can choose Install or Cancel. If they cancel, installing is not allowed or there is no Python, create `my-search/tracker.xlsx` with your own spreadsheet tools, using the tabs, columns and choices in `scripts/tracker.py`.
3. If they used an older version, copy their old `tracker.xlsx` to `my-search/` first. `init` adds what is missing and keeps their rows.

## 3. Connect Chrome, LinkedIn and email

This is part of the setup, not a choice. Say why in one line: "Without these I miss jobs on sites that need a sign-in, people you know, and replies." Do them one at a time. Give the clicks, wait, then test it yourself.

1. **Chrome.** Claude: add **Claude in Chrome** from the Chrome Web Store, sign in, and turn it on in the app under **Settings**, **Connectors**. ChatGPT: **Settings**, **Computer Use**, **Install** next to Chrome. Test: open a job site.
2. **LinkedIn.** Say this first: "I read LinkedIn in your own Chrome, slowly, and never click Connect or Message. LinkedIn does not allow automated tools and could restrict your account. I stop at the first warning. OK to connect it?" They sign in themselves. Test: open their connections page. Record `browser`. Also ask them to request their contact list, as in `map-linkedin-contacts`. It has the whole network in one file.
3. **Email.** Their private one, not from an employer. Say: "I look only for messages about your job search. I read, and never send." Claude: **Settings**, **Connectors**, then Gmail or Microsoft 365. ChatGPT: **Plugins** in the sidebar. Test: search for one recent message about a job.
4. **Job sites.** Once you know the country, ask them to sign in to the main local sites in Chrome, such as FINN in Norway. Test each one.

Do not go on to companies and people until all three work. If one fails, solve it with them. Never type a password for them.

Only if it is impossible, for example on a locked work computer, or if they refuse, go on without it. Use the LinkedIn contact list as `export`. Write what is missing and why in the profile, tell them what they will miss, and bring it up again on Mondays.

## 4. The CV

Ask for their CV (PDF or Word) and save it in `my-search/cv/`. Read it. If they have none, ask about their last three jobs and results, and offer to write one.

## 5. Ask, in two rounds

Suggest answers from the CV so they can correct instead of write.

Round 1, what they want: job titles, level, places and office days, remote, industries, dealbreakers, companies to leave out, start date.

Round 2, how it runs:
- Two or three short texts they wrote, so letters sound like them.
- Three results they are proud of, with numbers.
- Which job sites. Suggest LinkedIn, Indeed and Glassdoor, plus the main local sites for their country and trade.
- How many messages they can send in a week. This is only the pace: the plan covers their whole network. Suggest five to ten.

Write `my-search/profile.md` from `templates/profile.md`. Set "Leadership search" to yes for director, head and executive roles.

## 6. CV advice

Give two to four concrete improvements. If they agree, save a new version next to the original. Never change the original and never add facts.

## 7. Companies and people

1. Run `map-market`. It finds out how these jobs are filled and who matters. Everything after this builds on it. Do not ask whether to do it.
2. Run `find-target-companies`.
3. Run `plan-outreach` to build the networking plan. It goes through their network, adds headhunters, investors and new people who could help, and ranks everyone. Also ask: "Who are ten people who have worked with you and would answer within a week?"

Tell them the research takes a while, that they can leave it running, and that they do not need to do anything. If time is short, do the market map, the tier 1 companies and the High names now. The routines finish the scan over the next days.

## 8. Schedule the three routines

Offer the times in `routines/` and let them change them. Then create one scheduled task per file with your app's own scheduling:

- Claude Cowork: `/schedule`, with this folder selected and "Require this computer" on.
- Claude Code in the Claude desktop app: a local scheduled task on this folder.
- ChatGPT or Codex in the ChatGPT desktop app: a scheduled task on this project.

Use this as the task: "In the job search folder at <full path>, read AGENTS.md and follow routines/<file>."

If you cannot create the task yourself, give them that text and tell them where to click: **Scheduled** in the sidebar, then new task. Tell them the computer must be on and the app open at that time, and that every routine also works by asking, for example "run my weekday morning". Record the times in the profile.

## 9. First run

Run `routines/weekday-morning.md` once now, while they are there to approve access to websites. Then finish with what is set up, their three best next steps, and one sentence: "Each morning, open the summary, pick what to do, and tell me what happened. Always open this folder first, because everything I remember about your search is saved in it."
