# Job Search OS

A folder that turns Claude or ChatGPT into your job search team. It finds jobs every morning, checks they are real, drafts letters in your voice, and shows you who can introduce you. You decide, and you send everything yourself.

It works for any role and any country, in **Claude Cowork**, **Claude Code**, **ChatGPT** and **Codex**.

**New here? Start with the two-page [getting started guide (PDF)](docs/Job-Search-OS-Setup-Guide.pdf).**

## Quick start

1. Get the desktop app: [Claude](https://claude.ai/download) (Pro or higher) or [ChatGPT](https://chatgpt.com/download) (Plus or higher).
2. [Download this folder](https://github.com/pradeep-sankaran-07/job-search-os/archive/refs/heads/main.zip), unzip it and move it to Documents.
3. Open the folder in the app and say: **"Read AGENTS.md in this folder, then set up my job search."** Open the same folder every time you talk about your job search: everything it remembers is saved there.

Setup takes about 20 minutes of your time. It connects Chrome, LinkedIn and your email, because without them it misses jobs, people and replies. The research then runs for a while on its own. [HOW_TO_USE.md](HOW_TO_USE.md) has the details for each app.

## What it does

| | |
|---|---|
| **Find** | Searches your target companies, LinkedIn and your local job sites. Checks each job is still open before adding it. |
| **Apply** | Adapts your CV and writes cover letters that sound like you. |
| **Use your network** | Goes through your LinkedIn and email contacts and makes one plan, ranked high, medium and low. Researches how your kind of role gets filled and who matters, then finds recruiters, investors (for leadership roles) and other people worth writing to. Drafts each message and reminds you who to chase. |
| **Follow through** | Prepares you for calls, records what was said, and tells you what is stuck. |

Three routines run on a schedule: new jobs, replies and reminders each weekday morning, the next people in your networking plan on Monday, and an honest review on Friday.

## What it will not do

- Apply, send messages or connect with people for you.
- Invent experience, numbers or contacts.
- Send, delete or change email. It is told to read only.
- Click Connect, Message or Easy Apply on LinkedIn. It reads slowly and stops at any warning. LinkedIn does not allow automated tools and could restrict your account. Setup tells you this before you connect it.

## Your information

Everything about you is in `my-search/` on your own computer. That folder is ignored by git, so it is not uploaded if you copy this project on GitHub. The AI app you choose reads the files to help you, under its own privacy terms.

## For people who want to change it

- `AGENTS.md` is the one rulebook. `CLAUDE.md` only points to it.
- `.agents/skills/` holds the 20 skills. After changing one, run `python3 scripts/sync_skills.py` to update the copy Claude reads.
- `routines/` holds what runs on a schedule, and `scripts/` the tracker and job feed tools (Python 3.9 or newer, `openpyxl`).
- Test with `python3 -m unittest discover tests`.

MIT licence.
