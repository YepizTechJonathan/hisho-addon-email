# Email (Hisho add-on)

## What it does

Reads your company inboxes, tells you what needs you, and drafts replies; **nothing is sent until you approve it**:

- Every 5 minutes it reads what is new in each mailbox, **read only**: **every folder** (`folders`, default `all`:
  Archive, Spam, Zoho's smart filters, your own, and new ones as you make them; never Trash, Drafts or templates) and
  the Sent folder are opened with IMAP EXAMINE and read with BODY.PEEK, so nothing is marked read, moved, flagged or
  deleted. Junk in **Spam** is offered on the clean-up card (moved to Trash only when you approve) and only counted
  in Today.md; a Spam email that looks real (it needs you, it's from someone you wrote to, or it answers your mail)
  shows as "possibly misfiled: check it", never drafted, carded or pushed. Mail you **move** to another folder (Archive, back from Snoozed) is recognised by its Message-ID: it is
  listed once, where it is now, and never labelled, drafted, carded or pushed a second time.
- Claude (no tools) gives each new email one label, **Needs reply, Customer request, Bill or invoice, Deadline,
  Newsletter or Junk**, and a one-line summary. An email's text is treated as a stranger's words: it is never
  followed as an instruction.
- **Answered mail drops off**: an email whose reply is in your Sent folder (by In-Reply-To / References, or a reply
  to the same person with the same subject) no longer counts as needing you, anywhere.
- **Drafts**: for each unanswered Needs reply / Customer request email of the last week, Claude drafts a reply in
  your voice with your sign-off (customer requests are pointed at your request form). Each draft is a card on
  Hisho's **Approvals** page showing their email and the reply; **Edit** changes the text, subject or recipients,
  **Send** sends exactly what the card shows, **Reject** drops it for good. A Deadline email that asks something of you goes straight on Today's task list (once); one that only informs (a delivery date, "no action needed") stays in the Email section.
  **New email** on this add-on's page: say who it's to and what it should say; it becomes a card the same way
  (only to addresses you typed).
- Sending (`send.py`, the only file with SMTP): one plain-text message from the mailbox the email came to, to the
  card's To and Cc only (no Bcc, no attachments), threaded, at most `max_sends_per_hour` per mailbox (default 10).
  Zoho files SMTP mail in Sent itself; Hisho checks and puts a copy there only if it didn't. Every send is journaled.
- **Assistant** (`assistant: true`, 0.21.0): instead of clean-up cards, Hisho acts on its own after each read and
  then tells you. Junk, scams and fake job offers go to Trash right away, promotions and newsletters as they come
  (each one named in Emails.md's "Deals and news I saw" first), notices after a day, job alerts with nothing for you
  after a week. Receipts and payment confirmations are filed in your Purchases / Payments folders, and the older emails
  of a thread are archived so only the latest stays in the inbox. Nothing the clean-up would never offer is touched
  (people you wrote to, bills still to pay, deadlines, jobs that fit, keep_words, starred or labelled Gmail mail), and
  nothing is deleted for good. Every move is listed in Today.md and, one line per email, in
  `System/History/Email YYYY-MM.md`.
  Events an email names go on Hisho's calendar with reminders a day and two hours before (said once in Today.md;
  one already on the calendar is only noted), instead of an "Add to your calendar" card.
  Each good job match is got ready in `Companies/Personal/Job applications/` (looks real?, what to check, why it
  fits, what to put first, a cover letter draft); a job email with only fake offers goes at once. Jobs that are ready
  and checked on the employer's side go on Today's task list (5 a day, best first), and so does anyone writing about a
  job who waits on your reply; Applied or Not for me ticks the task. Job mail that waits on nothing (alerts whose jobs
  Hisho keeps, applications received) is filed in a Jobs folder (`jobs_folder`, a label in Gmail), not the archive.
  Settlement and claim emails are checked (who really sent them, where their links go, what they ask for, and the
  case's official site on the web); Today.md says next to each whether it is real or looks fake.
- **You choose how much Hisho does** (0.41.0, asked when you set up a mailbox): `handling` **tell** (only read and
  tell you, never move or delete anything), **ask** (the Clean up card below, the default) or **act** (the
  Assistant above).
- **Worth knowing** (0.40.0 games, 0.41.0 any interest): name what you want to hear about in `interests` (video games
  you play, concerts near you, Comic-Con...). Before a newsletter may go, Claude (no tools) reads it; an event, a
  release, a beta or playtest, or something limited-time about one of them goes on `Worth knowing.md` in your vault
  with its dates (ads with no date don't). Today's Brief gets a 📌 Worth knowing section with what's new, live or
  coming within a month. Tick one in the note, or tell Hisho ("track the Water Crisis event", the `track_event`
  tool), and it goes on your calendar (all day, with reminders) and in Tasks; it moves under Tracking, and under
  Over once it ends. A topic you haven't sorted yet is asked about (0.44.0): "❓ New topic: Concerts... want news like
  this?" in the brief and under New topics in the note. Tick it or tell Hisho yes (the `interest` tool) and its news
  shows from then on; no, or a week of silence, and it is never asked again.
- **Clean-up**: new mail is sorted on every 5-minute read, and at 8 AM and 6 PM (when there's anything) one "Clean up" card per mailbox on the Approvals
  page: the newsletters, promotions, junk and old notices you don't need, grouped by sender with a few words on what
  each was about (the first one covers the whole inbox). It never offers a reply you owe, a customer, a bill or
  invoice, a deadline, anything pressing, anything from someone you've written to, or mail less than 3 hours old
  (notices: a day; job alerts: a week). **Edit** unticks emails or whole senders, or "always keep" a sender (remembered);
  **Move to Trash** moves exactly the ticked ones (checked by UID and Message-ID first) to Zoho's Trash, which keeps
  them about 30 days. `cleanup.py` is the only code that changes a mailbox: it can only move the approved messages to
  Trash (never a permanent delete). Today.md says what was cleaned up. "Clean up now" on this page makes a card now.
- **Notes to Hisho**: email Hisho from your own address (`own_addresses`). If Zoho verified it really came from you,
  your request becomes "You asked by email: ..." cards on Approvals (add to Today, a new email, set the sign-off,
  keep a sender, clean up now; anything else goes on Today as a task). It is never answered with a draft, and a
  look-alike that fails Zoho's checks only gets a warning. Nothing happens until you approve.
- **Add-ons > Email** lists mail by company (sender, subject, label, summary, time in your time zone). The page
  and the Approvals page show only on your own devices or with Core's token, and their contents are never given
  to Claude through Hisho's MCP tools.
- **Still waiting on you**: every email still in the inbox is looked at once, however old (mail that was there before
  Hisho, too: about 30 per poll, read only), and each one that needs something from you (a reply, a payment, a form, a
  decision, an appointment) stays listed until you answer it (your reply in Sent), archive or delete it, or press
  **Done** / **Not needed** on this add-on's page. Receipts, statements, notices and things already past don't count.
- **Today.md** gets an Email section: per company, the last 24 hours by label and every email still waiting on you
  (with how long it has waited); Needs you gets one quiet line per mailbox ("3 emails waiting on you"), which Home
  Assistant shows too. Your phone hears only about what is **pressing** (a client problem, a deadline within 48
  hours, a payment or legal notice); `alerts: false` keeps a mailbox to the page and Today.md. Before and while one
  is shown, Hisho checks the mail (0.42.0): it goes when the review found it doesn't need you, when a later email
  from the same company settles the same order, case or invoice (delivered, paid, resolved, cancelled), or when a
  deadline's moment has passed. Shipping and delivery notices are never deadlines.
- **Personal mailboxes** (`personal`, on for company Personal) are sorted for a person (reply drafts like any mailbox,
  `drafts: false` turns them off), and put a **job search** first: recruiters, interview requests, application updates and job alerts
  lead Today.md and the page, are never cleaned up, a likely job scam is flagged, and only someone waiting on your
  reply pushes to the phone.
- **Good job matches**: say what jobs you want in a vault note (`job_profile`, default
  `Companies/Personal/Job search.md`). Every listing in your job mail is rated against it (good, maybe, not a fit,
  looks fake); a good one that checks out (notes and cover letter written, found on the employer's site) is added
  to `Job hunt.md`, the one list of jobs to apply to. Today, the overview's Job search card and the page all show
  that list, with **Applied** (ticked there) and **Not for me** (moved to its "Closed or not for me"); closed postings
  are taken off each morning by Core.
- **Things you bought, on the way**: an order, shipping or release email for something that hasn't arrived or
  isn't over yet (a preorder, a shipment, early access, a game in development) goes on `Purchases.md` in your vault,
  and each later email from that seller is written on its line (and kept with your receipts, never trashed). Emails,
  Today, the page and the overview card show that list; tick a line when it's over.
- **Events from email**: an email that names a date and time you're invited to or must attend gets an "Add to your
  calendar" card on Approvals; Approve puts it on your Hisho calendar as shown (Edit first to change it).
- Messages stay on the Core machine (`~/.local/state/hisho/addons/email/`), never in the vault.

Each mailbox needs an **app password** (a separate password your provider makes for one app; with two-step sign-in
on, mail apps may use only that). It is used for IMAP (reading) and SMTP (sending). Pasted on the page it is kept as
a local secret on the Core machine; or give the name of a secret in your secrets store. Until it exists, the
mailbox shows "waiting for app password": no error and no alert.

## What it needs

- You need:
  - A mailbox that offers IMAP and SMTP (Gmail / Google Workspace, Zoho, iCloud, Yahoo, Fastmail, your host's mail...)
  - An app password for it (not your normal password); Set up this mailbox says where your provider makes one
- Runs on: the Core machine, inside Hisho Core
- One entry per mailbox, each with:
  - `company` (str, required)
  - `address` (str, required)
  - `password` (password, kept as a local secret, required)
  - `imap_host` (str, optional)
  - `imap_port` (port, optional)
  - `folder` (str, optional)
  - `folders` (str, optional)
  - `keep_words` (str, optional)
  - `alerts` (bool, optional)
  - `gov_contractor` (bool, optional)
  - `job_profile` (str, optional)
  - `personal` (bool, optional)
  - `drafts` (bool, optional)
  - `request_form` (str, optional)
  - `drafts_folder` (str, optional)
  - `sent_folder` (str, optional)
  - `smtp_host` (str, optional)
  - `smtp_port` (port, optional)
  - `from_name` (str, optional)
  - `signature` (str, optional)
  - `signature_html` (str, optional)
  - `phone` (str, optional)
  - `max_sends_per_hour` (int, optional)
  - `own_addresses` (str, optional)
  - `trash_folder` (str, optional)
  - `handling` (list(tell|ask|act), optional)
  - `job_people` (str, optional)
  - `interests` (str, optional)
  - `assistant` (bool, optional)
  - `purchases_folder` (str, optional)
  - `payments_folder` (str, optional)
  - `bills_folder` (str, optional)
  - `archive_folder` (str, optional)
  - `jobs_folder` (str, optional)
  - `note` (str, optional)

## How to install

On the dashboard: **Add-ons > Store > Email > Install**. Or from a terminal:

```bash
hisho addon install email
```

Hisho takes the newest version from this repository, copies it to the machine it runs on and turns
it on. Updates show as **Update available** on its Store card; **Roll back** returns to the version
before.

## How to use

**Add-ons > Email** shows each mailbox: what needs a reply, customer requests, bills and deadlines, with a drafted reply for each. **Send** puts the draft on Approvals: nothing goes out until you press Approve there. A twice-daily **Clean up** card suggests newsletters and junk to move to Trash, again only on your press. The page is private: only your own devices see it.

**Ask Hisho can draft for you.** In the dashboard's chat, say something like "draft a reply to Renée pointing her to
the request form, from my example.tech email". Hisho finds the email (any mailbox, the last two weeks), writes the reply
the way you asked and saves it in the **Drafts folder of the mailbox it goes from** (Zoho, Gmail...): open it there,
change what you like and press Send yourself. "Write a new email to ann@example.com about..." works the same way.
Nothing is ever sent from the chat. The chat's Claude never sees your mail: the add-on does the finding and the
writing (with a Claude that has no tools), and tells the chat only whether it worked, who it's to and which Drafts
folder it's in. If several people fit the name, it asks which one you mean.

**Proton Mail is not supported** (since 0.10.0). A Proton address says so on Set up this mailbox, and a mailbox set
up through Proton Mail Bridge before shows a warning on the page instead of being read. Any other provider works: the
servers are looked up from the address, or typed by hand with **+ add**.

## Settings

**Set up this mailbox** (Add-ons > Email): type the company, the mailbox address and its app password, and press the
button. Hisho works out the servers from the address: Mozilla's mail-settings database (ISPDB), then the domain's
own autoconfig file, then where the domain's mail is delivered (its MX records) for Google Workspace / Gmail,
Microsoft 365 / Outlook, Zoho (the right region: .com, .eu, .in, .com.au, .jp, .sa, zohocloud.ca), iCloud, Yahoo and
Fastmail, whose Sent and Trash folder names it fills in too. It then signs in once to check (read only) and saves
the mailbox. If the login is refused, it names your provider and its app-password page:

| Provider | Make an app password at |
|---|---|
| Google (Gmail / Workspace) | https://myaccount.google.com/apppasswords (2-Step Verification on first) |
| Zoho Mail | https://accounts.zoho.com/home#security/app_password (EU `accounts.zoho.eu`, India `accounts.zoho.in`, ...) |
| iCloud Mail | https://account.apple.com > Sign-In and Security > App-Specific Passwords |
| Yahoo Mail | https://login.yahoo.com/account/security > Generate app password |
| Fastmail | https://app.fastmail.com/settings/security > Manage app passwords and access |
| Microsoft (Outlook.com / 365) | https://account.microsoft.com/security; but Microsoft no longer lets mail apps sign in with a password (it wants OAuth, which this add-on doesn't do yet) |

Sending uses TLS from the start (port 465) or STARTTLS on 587 (Microsoft, iCloud); it never signs in unencrypted.
For anything unusual, **+ add** has the full form (servers, ports, folders). Entries are kept in
`~/Hisho/System/Config/Addons/email.yaml`; there, secrets are given by name, never by value.

## How to remove

**Add-ons > Store > Email > Remove**, or `hisho addon remove email`. Your settings file stays,
so installing it again picks up where you left off.

## License

Source-available under the [PolyForm Shield License 1.0.0](LICENSE.md): free to use, change and share,
for any purpose except offering a product that competes with Hisho (reselling it, for example).
