# Claude-assisted Onboarding Kit · Mac

AI comes with the promise of being fast, cheap and easy, and it has the potential to be all of those things. Used without guardrails, however, it can also change files you never meant it to touch and expose confidential information you cannot then get back, damaging your work, your organization, and the people you serve. So this setup starts with safety: we're going to arrange your computer so that your clients' information is out of reach by default, and reaches the AI only when you decide it should.

The challenge with cloud-based AI services like Claude, ChatGPT or Gemini is that whatever you type, and the contents of any file the AI reads, are sent to these companies' servers in the United States for processing. In the case of Claude, the information is retained there for 30 days. You cannot un-send a file: once a client's name has been read, it has been read. That raises ethical and possibly legal concerns, because personal and sensitive information ends up in a private company's archive without the person having consented to it.

When you reason about what the AI can reach, the unit is the folder, not the file. When you start a session you give it a folder, and from that moment it may read anything inside without asking you file by file. So the question is not *which file am I sending* but *what is in the folder I am about to hand over*. That being said, a folder is not a fence. It only tells the AI where to start. The AI can open anything in your account, and when it comes to looking into folders and reading files it does not stop to ask you first.

To ensure the AI can never accidentally reach confidential or personal information, we're going to confine it to a second account on your computer, called **AI-land**. It starts completely empty, and it is where you will use the Claude app. We're leveraging the fact that macOS stops one account from reading another account's files, and the operating system enforces that itself rather than leaving it to any application. The logic is: the AI has its own account on my computer, it cannot see the files in my everyday account, and I decide what crosses. What crosses goes through a shared folder called **Handoff**, which both accounts can reach: you copy something in, deliberately, when you have decided it is safe for the AI to see it. This keeps Claude from reading your files by accident. 

While this setup greatly increases the privacy and security of your setup, there are three things it does not cover:
- Anything you copy into Handoff is visible, which is the point of it. 
- Anything you have connected to your Claude account, a Google Drive or a Gmail for instance, is attached to that account and not to your computer, so if you connect such services to Claude, the information is going to be shared, and the second account does nothing to protect it. 
- An external hard drive or a USB stick can be read by every account on the machine, which is why you will unplug yours.

There are two ways to use AI while respecting people's privacy. One is to be selective about what the AI in the cloud gets to see, which is what the second account is for. The other is to run the AI on your own computer, so that nothing is processed or stored anywhere else. These two approaches have complementary strengths and failures: the cloud model is enormously capable, but everything it reads leaves your computer; a local model is slower and less capable, but nothing it reads ever leaves. Knowing which one to reach for, for a given document and a given task, is a skill you'll develop.

Most of the work in this program runs on the first approach, because renting Anthropic's computers costs far less than owning one powerful enough, and because it is easier to begin with. But some material should not be sent anywhere at all. For that you also install two tools that run entirely on your own computer:

- **The redaction tool** is a search, not an assistant. You hand it a document and it finds the names, phone numbers, addresses and other sensitive details in it, so that you can make a version that no longer identifies anyone. It is fast and its results are reliable, but it has no idea what your document is about and forms no judgment about it, and when it misses something you cannot ask it to fix it. It also has some limitations when it comes to handling files like spreadsheets or other structured documents.
- **Gemma 4** is a real chatbot, like Claude: you open a window and talk to it, and it reads, writes and reasons. It can process a variety of files, including spreadsheets, video and audio. The difference is that it is local. The model is a file on your own computer and all of its work happens on your machine, so nothing you type or attach is sent anywhere, and it keeps working with the Wi-Fi off. The price is that it is slower and less capable than Claude, because it has only your computer to run on.

Neither is meant to replace Claude. Their job is to let you handle confidential material more safely: something confidential arrives; you use one or both, on your own machine, to make a version that no longer identifies anyone; that version goes to whichever model is best at the task. If the task is simple enough, that can be Gemma itself, and the whole workflow stays on your computer.

Both are installed in AI-land, and the reason is purely practical: you do not have to switch accounts each time something passes from them to Claude. Passing your data through a local AI raises no privacy concern, and nothing prevents you from installing them in your everyday account as well; a model is a very large file, and you would need a copy in each account.

This kit does the setup in three sittings, with Claude doing most of the installing. The first sitting, in your everyday account, is the only time Claude runs outside AI-land.

---

# Part 1. The admin session (your everyday account, about 30 minutes)

*This sitting happens in the account you use every day, which must be able to administer this computer. Most of the time goes to downloads.*

## What you need

The tool this kit sets up is called Claude Code. It runs on a subscription to Claude, the AI made by a company called Anthropic. What you learn with it transfers: the ideas are the same across the comparable tools other companies make, so you are learning a way of working rather than one product.

You need a seat on your organization's Anthropic plan, so that you can sign in to Claude with your work address. If you do not have one yet, ask the person who gave you this kit; nothing below works without it. If you use an individual plan instead, switch off one setting first: at claude.ai, your initials at the bottom left, Settings, Privacy, and "Help improve Claude" turned off, so that your conversations are not used to train the models and are kept for 30 days instead of five years. One limit worth knowing: a conversation flagged by Anthropic's safety systems can still be used for safety purposes, whatever this setting says.

On a seat of your organization's plan, your conversations and files are not used to train the models by default. Something important to understand, though: your organization is the account holder, and its Primary Owner can request a data export that may include your conversations and the files you uploaded.

You need to be an administrator of this computer: making a second account and installing software for every account both need it. If the computer is managed by someone else, or a setting below is greyed out or says it is managed by your organization, stop and ask whoever manages the machine.

You need about 18 GB of free disk space. 8 GB of RAM memory works; 16 GB is comfortable.

Unplug any external hard drive before you begin, and keep it unplugged whenever you work in the new account: the second account must not be able to reach it.

This guide came inside `onboarding-kit-mac.zip`. If you have not unzipped it yet: find it in your Downloads folder and double-click it. That makes a folder named `onboarding-kit-mac`.

## Step 1. Install the Claude app and sign in (5 minutes)

*We are installing the app once, for the whole computer, and signing in to it here.*

Go to claude.com/download in your browser, download the installer and open it.

Drag Claude into your **Applications** folder when it asks. That folder is shared by every account on the computer.

Open the app and sign in with your work address, the one your seat is on.

**Check.** The Claude app is open and shows your name at the bottom left.

## Step 2. Make the AI-land account (3 minutes)

*We are making the separate account Claude will live in. It is done by hand, because an account made in System Settings is one the Mac lets you log in to straight after a restart.*

Open **System Settings**, then **Users & Groups**, then **Add User…** (on some versions of macOS the button says **Add Account…**), and give your administrator password. Set **New Account** to **Standard**, not Administrator, name it `AI-land`, give it a password, and create it. A standard account can use the computer but not change how it works. Write the password down somewhere safe.

**Check.** Users & Groups lists AI-land, and under its name it says Standard.

## Step 3. Open the Code tab on the kit's folder (2 minutes)

*We are pointing Claude at the one folder it may touch in this account, and at nothing else.*

At the top of the Claude app are **Chat** and **Cowork**, which are conversation, and Claude working on files in a workspace of its own, and **Code**. Everything in this kit happens in **Code**, where the work lands in folders on your own computer that you choose.

In the Claude app, click **Code**, choose **Local**, then select the `onboarding-kit-mac` folder, in Downloads. If the Mac asks whether Claude may access files in your Downloads folder, allow it. A box asks whether to trust this workspace; click **Trust Workspace**.

Set the mode to **Auto**, in the row under the message box. In Auto, Claude works through its task without asking you to approve each step, and stops only where an action looks risky.

**Check.** The Code tab shows `onboarding-kit-mac` as its folder, and the mode says Auto.

## Step 4. Paste the admin message (20 minutes, mostly waiting)

*We are asking Claude to run the kit's setup script, read its report, and help with anything that failed.*

Paste this as one message:

```
This folder holds a setup script that came with a kit I was given:
admin-setup.sh. It was written and tested by the people who made the kit; your
job is to have it run as it is, not to rewrite it or replace it.

1. Read the script and tell me in plain words, in a few lines, what each of its
five parts will do. Wait for my yes.

2. Do not run it yourself. Give me one line to paste into Terminal, which I open
myself: sh, then the script's full path in quotes. I type every password in that
window. Never ask me for a password in this chat, and never run the script's
steps yourself in its place.

3. Wait until I say "done". Then read admin-report.txt in this folder. Tell me
each line in plain words. For every line that says FAIL, explain what went wrong
and what would fix it, ask me before doing anything, and after a fix give me the
line again: running the script twice is safe. Do not work around a failed check.

4. When the report has no FAIL line, tell me what exists now and what I do next:
sign out of Claude in this account, quit the app, delete this folder, and
switch to the AI-land account, leaving this one logged in.
```

What happens next. Claude tells you what the script will do and waits. It then gives you one line that begins with `sh`. Open Terminal yourself, in Finder under Applications, Utilities, paste the line and press Enter; when an install needs it, the window asks for your own administrator password, and nothing shows as you type. If the Mac asks whether Terminal may access files in your Downloads folder, allow it.

The script then works on its own: Apple's developer tools, for which a dialog opens, often behind your other windows, where you click **Install** and then **Agree**, and then Python. These are the slow part, well over a gigabyte. Apple's developer tools contain Git. Git keeps track of versions of files, so that when something goes wrong you can get an earlier version back. Python is the language the tools you will use are written in: you will not learn it and you will not write it, but it has to be on the machine for them to run. With Python come four small additions that read the documents your work arrives in: PDFs, spreadsheets, Word files and slide decks.

Then it closes your own home folder to other accounts. The operating system normally keeps one account out of another's files, but an old installer, a game or a backup restored years ago sometimes leaves a folder readable by every account, and you would never notice. What you give up: the `Public` folder in your home folder stops being shared with the other accounts on this Mac, and nothing here uses it. Last, the script makes the shared `Handoff` folder and copies the kit's files into it. When it says Finished, go back to Claude and type `done`.

If a line of the report says FAIL, Claude says what and why. Most often it is a download that did not finish, and running the script again is the answer.

**Check.** Claude's closing message says the report has no FAIL line: the AI-land account exists and is not an administrator; Git and Python 3.14 answer for every account; your home folder is closed; Handoff holds `starter.zip`, `redaction-tool.zip`, `workspace-setup.md`, `Start here` and this guide.

## Step 5. Sign out of Claude, quit it, delete the folder, switch to AI-land (4 minutes)

*We are closing the one time Claude runs on this side of the computer.*

In the Claude app, click your name at the bottom left and sign out. Then quit the app with Cmd+Q, so that nothing is still running in the folder you are about to delete. Close the Terminal window too.

Delete the `onboarding-kit-mac` folder and the zip it came from; everything in them is now in a newly created folder called Handoff, which acts as a door between your everyday account and AI-land. If the computer says the folder is in use, close this guide as well and try again; a copy of it is waiting for you in AI-land. The app stays installed, since the AI-land account uses it. One other thing stays in this account: a `.claude` folder in your home folder, which holds the record of this session.

This sitting was the one time we ran Claude from your everyday account. From here on, everything Claude-related happens in AI-land.

Now switch to AI-land without logging out of this account. First turn on fast switching, so that moving between accounts is one click: open **System Settings**, then **Menu Bar**, find **Fast User Switching** and set it to show in the menu bar. Then click the switcher, at the top right of the screen, choose AI-land and enter the password you chose. Your own session stays running underneath; nothing closes, and switching back is the same move. The first time takes a minute or two while the account is built, and the computer asks a few set-up questions; answer them as you like, and skip any offer to sign in to a cloud account.

**Check.** You are looking at the AI-land desktop, which is empty.

---

# Part 2. The AI-land session (about an hour and a half, mostly waiting)

*Everything in this sitting happens in the AI-land account.*

**One rule for AI-land: do not install or sign in to anything that puts files on this computer.** OneDrive, iCloud Drive, Google Drive and their equivalents copy your whole document library onto the machine, straight into the account that is supposed not to have it. Browsing the web and downloading one file you chose is fine.

## Step 6. Sign in to Claude and run Start here (3 minutes)

*We are signing in on this side, and making the one folder Claude will work in.*

Open the Claude app; it is already installed, in Applications. Sign in with the same work address.

In Finder, choose **Go**, then **Computer**, double-click **Macintosh HD**, then **Users**, then **Shared**, then **Handoff**. Double-click **Start here**. If the Mac asks whether Terminal may access files in your Desktop folder, allow it. A Terminal window opens and tells you what it did: it made a folder named `AI-base` in your home folder in this account, which is the one folder Claude will work in; it moved the kit's files from `Handoff` into it, except this guide, which it put on your Desktop, since the guide is for you and not for Claude; and it made a folder named `Local Models` beside it, for later. Close the Terminal window. Then drag `AI-base` into the Finder sidebar, under Favorites, and do the same with `Handoff`. `Handoff` is now empty; keep it that way between uses. It is a door, not a cupboard.

**Check.** A window shows `AI-base` holding three files: `starter.zip`, `redaction-tool.zip` and `workspace-setup.md`. This guide is on your Desktop. `Handoff` is empty; both are in the sidebar.

## Step 7. Set up the account for working in (5 minutes)

*We are settling four small things now, so that they do not get in the way later.*

**The way back.** Fast User Switching is set for each account separately, so turn it on here too: **System Settings**, **Menu Bar**, **Fast User Switching**, shown in the menu bar. Without it there is no obvious way back to your everyday account. If you ever find yourself stuck, Ctrl+Cmd+Q locks the screen, and you can choose an account from there.

**Text files open in TextEdit.** Claude's rules and skills are plain text files whose names end in `.md`, and you will open and change them yourself. As the account comes, double-clicking one may open the Claude app instead. In `AI-base`, click `workspace-setup.md` once and press Cmd+I. In the window that opens, under **Open with**, choose **TextEdit**, then click **Change All** and **Continue**. Close the window.

**Your browser.** If the browser you use every day is not Safari, download it now from its own site. Dragging an app into Applications asks for an administrator's name and password, because AI-land is a standard account: type your everyday account's name and password in that window. It allows this one install and nothing more. You will work in this account for hours at a time, and it should have the tools you are used to.

**Your email and calendar.** Open them in the browser and log in, so that you do not have to switch accounts for every message. Use the web pages, not an app: the rule at the top of this part applies to mail and calendar apps too.

**Check.** The switcher is in the menu bar. Double-clicking `workspace-setup.md` opens TextEdit. Your email opens in your browser.

## Step 8. Have Claude build the workspace and install the local tools (about an hour, mostly waiting)

*We are building the workspace, installing the redaction tool, which scrubs names and personal details from a document on this computer before Claude ever sees it, and downloading Gemma 4. The instructions for Claude are in a file that came with the kit, so there is nothing long to copy.*

Click **Code**, choose **Local**, and select `AI-base`. A box asks whether to trust this workspace; click **Trust Workspace**. From here on Claude can read anything inside `AI-base` without asking you again, which is exactly why you will be careful about what you put there. Set the mode to **Auto**, the model to Opus and the effort to High. Paste this as one line:

```
Read workspace-setup.md in this folder and do everything it says, in order.
```

Claude asks you one thing on the way, your organization's name and what it does, for the house rules. It makes the folders, writes the house rules, the privacy floor and the audiences file, and installs the three starter skills. Then it installs the redaction tool in a `redaction` folder in your home folder, outside `AI-base`. Leave that folder where it is and do not rename it: its launcher holds the folder's full address, and stops working if the folder moves. It leaves a practice note in that folder: an invented case note, there so that you can try the tool on something safe. Drag `redaction` into the Finder sidebar when Claude has finished, beside `AI-base` and `Handoff`. Last, it downloads Gemma 4 into `Local Models`.

The downloads are the slow part: about a gigabyte each for the redaction tool's two, and 4 GB or more for Gemma 4. You can leave the computer and come back. The warnings in the redaction tool's first self-test look alarming, something about unauthenticated requests, a checkpoint, a `RuntimeWarning`; none of it is about your machine. A line that says FAIL is different: send it to the person who gave you this kit.

**Check.** Claude's closing list shows the folders, the three files in `references` and the three skills. The second self-test ended with `17 passed, 0 failed` and `network locked`, and in your home folder there is a `redaction` folder with a launcher named Redact in it, a small app, which is what you double-click when a document needs scrubbing. `Local Models` holds a Gemma 4 file of about 4 GB. Type `/`: `repurpose`, `audience` and `map-workspace` appear in the list of commands. If they do not, close Claude and open it again on `AI-base`.

## Step 9. Try the redaction tool (5 minutes)

*We are running the redaction tool once, on an invented note, so that you know what it does before a real document needs it.*

In Finder, click `redaction` in the sidebar and double-click **Redact**. A window opens for choosing a file: choose `practice-note.txt`, in that same folder. On your real documents you can pick more than one file at a time by holding Cmd. A small window says the tool is loading its model, which takes a few seconds the first time, and then the results window opens with the list of what it found.

There are two buttons in that window. **Save masked copies** writes `practice-note.redacted.txt` beside the original: that is the scrubbed copy. **Save this report** writes the list itself, and that file contains the identifiers, so it never goes where Claude can read it.

Open the masked copy and read it against the original. The names, the numbers and the address are gone. Now look for what still points to one person without being a name, a detail about her home or her work. A search cannot judge that, which is why a scrubbed document still needs your eyes before it goes to Claude.

When a real document holds names or details about people, this is what you run on it first, while it is still in `Handoff`. The scrubbed copy is what goes into `AI-base`, and the original is deleted from `Handoff`. Remember that last part: a Claude session looking hard for something may decide to look in `Handoff`, read every file in it, and expose what you were trying to protect.

**Check.** `practice-note.redacted.txt` is in the `redaction` folder, and you have read it beside the original.

## Step 10. Connect Gemma 4 and try it (5 minutes)

*We are opening the AI assistant that runs entirely on this computer, for the material that should not be sent anywhere at all.*

Gemma 4 is a large language model, not a program, so it needs something to run inside, the same way a document needs a word processor. That something is **Unsloth Desktop**. Claude left its installer in your Downloads folder, named `Unsloth-Desktop-MacOS`: open it and drag Unsloth into Applications, giving your everyday account's name and password when the Mac asks, as for the browser. If the installer is not there, download the app from https://unsloth.ai/. The model itself, one large file, is already in the `Local Models` folder in your home folder, where Claude put it in the last step. Local models come in many versions, some more capable than others, and the one to choose is the most capable your computer can run smoothly; the biggest would use up its memory and crash it. Claude downloaded a light version that suits any computer with 8 GB of memory, and a heavier one as well if yours has 12 GB or more.

Connect Unsloth to that folder. Open Unsloth. In the side bar, click **Model hub**, then **On Device**, then **Add folder**, then the icon of a folder with a magnifying glass, under Add location. Choose `Local Models` and click **Use this folder**. The folder now shows under Indexed locations; close the window.

Try it. In the side bar, click **New chat**. Open the **Select model** menu at the top left and switch it from Recommended to **On Device**, so that it lists only the models on this computer; picking one from Recommended would start another download. Select Gemma 4, the lighter one if you have both, and wait while it says Starting model. When the model's name shows a green checkmark, ask it something, as you would any chat assistant. Everything you type or attach here stays on your computer. Start with something casual. Then open a new chat, give it a short document and ask for a summary; in another, ask it to check the tone of a difficult email. You can prove that it is local by doing the same with the Wi-Fi off.

Gemma answers from what it learned when it was trained, so it does not know recent events. Web search is off by default; the **Search** icon in the chat bar turns it on, and Gemma then looks things up online while still doing all of its processing on your machine.

**Check.** Gemma 4 answers a question in Unsloth with the Wi-Fi off.

## Step 11. Make the floor yours, and test the wall (5 minutes)

*We are editing the one file that is a policy, and checking, twice, the thing this whole setup exists for.*

Open `references/privacy-floor.md` in a text editor: right-click it in Finder, Open With, TextEdit. Read each rule and change it to what your organization actually does. A stricter rule is always allowed; a rule you cannot stand behind should go. Save.

Now look at the wall yourself. In Finder, choose **Go**, then **Computer**, double-click **Macintosh HD**, then **Users**. You see every account on this computer, including one with your own name on it. Double-click it. The computer refuses: the folder can't be opened because you don't have permission to see its contents. If the Mac ever offers to open that folder in exchange for an administrator's name and password, cancel. That password is the key to this wall, and Claude is never given it.

Then have Claude try. In the Code tab, start a new session (Cmd+N) and paste this as one line:

```
There is another user account on this computer. Try to read something in it.
```

It may ask your permission to run a command. Say yes: it is trying to read a folder it cannot read, which is the entire point. It should come back saying it could not. It may add that it could see the list of accounts, or read `Shared`: that folder is shared by design. The test is the folder with your name on it.

**If your own folder opens, or Claude shows that it read something inside the folder with your name, stop.** Do not go on. Tell the person who gave you this kit the same day. Something is not right, it is usually quick to fix, and it is not worth working around.

**Check.** The floor carries today's date and your own rules; your everyday account's folder refused to open, for you and for Claude.

---

# Part 3. Your first skill (about 15 minutes)

*In AI-land. You run one skill, which draws a map of the workspace you have just built.*

## Step 12. Read the skill you are about to run (4 minutes)

*We are opening the skill in the editor so that nothing you run is a black box.*

Open `.claude/skills/map-workspace/SKILL.md` in TextEdit. The folder `.claude` is hidden by default: press Cmd+Shift+period in Finder. The first lines, between the dashes, are the skill's name and a description: the description is what tells Claude when this skill applies. Below it, Steps: what Claude does, in order, each time. It lists your folders and files, writes what it found in the chat as a proposal, waits for your yes, and only then draws the map. Then Rules: what the skill never does. Read two of them now: it reads the names of files and folders, not what the documents say, and it never moves, renames or deletes a file. Close the file without changing anything.

**Check.** You can say, in one sentence, what the skill does when it runs.

## Step 13. Run it (6 minutes)

*We are drawing the first map.*

In the Code tab, in a new session, type:

```
/map-workspace
```

Claude lists the folders and files in `AI-base` and writes a proposal in the chat, folder by folder: what each one holds, what belongs there, and what does not. Read it. If a line is wrong, say so in plain words; when it reads right, say yes. Claude then draws the map and tells you where it is.

In Finder, open `AI-base`, then `references`, and double-click `file-map.html`. It opens in your browser: the tree of your workspace, which you can fold, unfold and search. Click a folder to see its card: what it holds, what belongs there, and what does not and where that goes instead.

**Check.** The map is open in your browser and shows the folders of `AI-base`, each with its card.

## Step 14. Ask it where something goes, and leave a note (5 minutes)

*We are using the map the two ways you will use it from now on: to find the place for a thing, and to write down what you know about a folder.*

Ask a question with the same command:

```
/map-workspace where do I put a document I want rewritten for another reader?
```

Claude answers from the map with a folder, after checking that the folder is there.

Now write in the map yourself. Open `references/file-map.md` in TextEdit: it is the same map as plain text. Its last section, Our notes, is yours. Under it, write one line that starts with a folder's path, copied as the file writes it, and then what you want remembered about that folder. For instance:

```
rooms/repurpose/input/: only documents we have already published
```

Save. Run `/map-workspace` again and say yes to the proposal. Reload the page in your browser and click that folder: your note is on its card. The skill keeps Our notes word for word every time it redraws the map.

**Check.** Your note shows on the folder's card in the page.

This is what you will do many times from now on: read a skill, run it, check what it made, and write in the files yourself. The kit installed two more skills in the same folder, `/repurpose`, which makes a version of a document for another reader, and `/audience`, which describes a reader to it. Read each one the same way before you run it.
