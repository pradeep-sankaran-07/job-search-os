# How to use Job Search OS

The [two-page guide](docs/Job-Search-OS-Setup-Guide.pdf) is enough to start. This page has the details.

Buttons can move when the apps are updated. If something looks different, ask the app: "How do I open a folder here?"

## 1. Open the folder

[Download the folder](https://github.com/pradeep-sankaran-07/job-search-os/archive/refs/heads/main.zip), unzip it and move it to Documents. On a Mac, Safari may have unzipped it already. On Windows, use **Extract All**, and if you see a second folder with the same name inside, use the inner one.

| App | How |
|---|---|
| Claude Cowork | Click **Project or folder** under the message box, then **Add folder** |
| Claude Code | **Code** tab, choose **Local**, then **Open a folder** |
| ChatGPT | Click the plus next to **Projects**. If it asks for a type, choose **Local**, not Cloud: only a local project can use a folder. Choose **Use an existing folder** or **Add folder**, then start a new chat in it. If you can choose between Chat and Work, choose **Work**. On a Mac, **File**, **Open Folder** also works |
| Codex | In the ChatGPT app, choose **Codex** in the menu at the top left, then open the same folder |

Then say: **"Read AGENTS.md in this folder, then set up my job search."**

**Have this folder open every time you talk about your job search**, not only the first time. Everything it remembers is saved in the folder: your profile, tracker, people and notes. A chat without the folder knows nothing about your search and cannot save what you tell it. Start new chats whenever you like, as long as the folder is open.

You can switch between apps. They all use the same files. Just do not let two of them work at the same moment.

## 2. Schedule the routines

Setup offers to do this. To do it yourself, or if it could not:

| App | How |
|---|---|
| Claude Cowork | Type `/schedule`, or open **Scheduled** in the sidebar. Choose this folder and keep **Require this computer** on |
| Claude Code | **Scheduled**, **New task**, **Local**, and choose this folder |
| ChatGPT and Codex | Run the routine once in a chat, then say when to repeat it. See your tasks under **Scheduled** |

Make three tasks. Use these texts, and add the full path of your folder if the app asks:

- Monday to Friday, 07:30: `Read AGENTS.md and follow routines/weekday-morning.md`
- Monday, 08:30: `Read AGENTS.md and follow routines/monday-outreach.md`
- Friday, 15:00: `Read AGENTS.md and follow routines/friday-review.md`

Run each one once by hand first and allow the websites it asks for. Otherwise a scheduled run can stop and wait for you.

Your computer must be on, awake and with the app open. If you would rather not schedule anything, say "run my weekday morning" when it suits you.

## 3. Connect Chrome, LinkedIn and email

Setup does this with you and tests each one. All three are needed. Without them it misses jobs on sites that need a sign-in, people you know, and replies.

**Chrome** is for LinkedIn and job sites.

- **Claude**: install **Claude in Chrome** from the Chrome Web Store and sign in. Then turn it on in the desktop app under **Settings**, **Connectors**.
- **ChatGPT and Codex**: **Settings**, **Computer Use**, then **Install** next to Chrome. If Chrome is not in the list, open **More browsers**.
- Sign in to LinkedIn and your local job sites in Chrome, such as FINN in Norway.

**Email** shows who you really know and who has answered, so it can remind you who to chase. The instructions in this folder tell it to read only, never to send. Use your private email, not one from an employer.

- **Claude**: **Settings**, **Connectors**, then Gmail, or Microsoft 365 for Outlook. If it is not there, add it on claude.ai.
- **ChatGPT and Codex**: **Plugins** in the sidebar, then Gmail or Outlook.

## 4. How it uses LinkedIn

It reads LinkedIn in your Chrome: slowly, a few companies at a time until your network is done, never clicking Connect or Message.

LinkedIn's rules do not allow automated tools, and it could restrict your account. It stops at the first warning. After a warning, it works from your downloaded contact list instead. Say "Stop using LinkedIn in my browser" to switch yourself.

Download that list during setup. It has your whole network in one file. On LinkedIn: **Settings & Privacy**, **Data privacy**, **Get a copy of your data**, Connections. Save the `Connections.csv` you receive in `my-search`.

## 5. The tracker

`my-search/tracker.xlsx` is an ordinary Excel file.

| Tab | What is in it |
|---|---|
| Jobs | Open jobs, with fit, link, who you know there, status and next step |
| Companies | Where you would like to work, by priority |
| People | Who can help, their priority, how well you know them, and what you asked |
| Headhunters | Recruiters for your kind of role |
| Investors | Private equity and venture capital firms, for leadership roles |
| Archive | Jobs you said no to, or that closed. Kept so they are not offered again |

You can edit everything and add your own columns. Please keep the column names, and choose the status from the list. Close the file before a routine runs, because it cannot save while Excel has it open.

No Excel? You can look at the file in Numbers, but Numbers saves your changes in a copy of its own, and the job search never sees them. Tell the app what to change instead, for example "Mark job 12 as Will not apply, too far away".

The status that helps most is **Will not apply** with a short reason. It learns what to leave out.

## 6. Your networking plan

Setup makes one plan for the whole search. You work down it, and it grows as you go.

1. **Go through your network.** It looks through your LinkedIn and email contacts and ranks who can help: high, medium or low.
2. **Have conversations.** It writes each message and prepares you for each call.
3. **Follow through.** It looks for replies and reminds you who to chase.
4. **Reach new people.** It first researches how your kind of role gets filled and who matters. Then it finds recruiters, investors for leadership roles, and others who matter for your kind of job, with a reason to write to each one and the best way to do it. If you are not connected on LinkedIn, it writes the note for the connection request, and reminds you to follow up when they accept. You do not have to ask for any of this.

For every good job, it also looks for someone who can introduce you. Ask "Who should I contact next?" at any time. To change a priority, edit it in the tracker or just say so.

## 7. Tips that make the difference

- Contact people before you apply. Ask someone who has worked with you, not everyone you are connected to.
- Follow up once, after a week or so. Then let it go.
- Tell the person who introduced you how it went. They will do it again.
- Keep new conversations going until you have signed.

## 8. If something does not work

Say: **"Something is not working. Check my setup."**

| Problem | What to do |
|---|---|
| It does not seem to know the job search | Check that you opened the right folder, then say "Read AGENTS.md in this folder" |
| A routine did not run | The computer was off or asleep, or the app was closed. Open **Scheduled** and run it now |
| "The tracker is open" | Close Excel and ask again |
| It cannot open websites | Allow web access in the app's settings, or say yes when it asks |
| It asks to install something | It needs a small free tool called openpyxl to edit Excel files. You can say yes |

## 9. Get a newer version

Download the folder again and copy your `my-search` folder into the new one. Then say "Check my setup".
