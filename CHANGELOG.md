# Changelog

## 0.45.0

- A job sent by someone he knows always alerts him (the owner, 12-28, about his dad's forwarded job: "alerts me no
  matter the job just so I know even if it is to let him know why it isnt a fit"). Known = anyone he has written to
  from any mailbox, plus `job_people`. Hisho opens the posting in the enclosed browser, rates the job again with what
  the page says, and makes it a Needs you item: the verdict and why, place, pay, whether the sender works there and
  could vouch for him, and "Hisho, reply for me". It stays until he answers, deletes the email, or 3 days pass; the
  email isn't filed meanwhile. Before, such a job was rated from the email alone and only listed in Emails.md.
- A link pasted twice in a row in an email is read as one link (it was kept as one broken address).

## 0.44.0

- New topics are asked about (the owner, 12-28: "on every topic it appears it asks how do I feel about it and we sort
  them that way and see what needs to be announced to me and what doesn't"). Time-bound news (an event, a release, a
  presale...) about a topic that is neither one of his interests nor turned down becomes a question in the daily
  brief, "❓ New topic: Concerts, e.g. ... Want news like this?", and a line under "New topics" in Worth knowing.md
  (3 new questions a day at most). Yes (tick it, or tell Hisho: assistant tool `interest`) puts it under "You want
  news about": its news shows from then on, its example too. No, or a week without an answer, puts it under "Not for
  me": never asked or shown again. Ticking a Not for me line, or unticking a wanted one, changes it.
- Every bulk email is read for this (before, with games as the only interest, only game-like mail was).

## 0.43.0

- Reply drafts for every mailbox (the owner, 12-28: "the rule is for all emails, not just for the business emails"):
  `drafts` is on unless set to false; personal mailboxes had none by default before.
- Each reply draft on Approvals is a phone notification, once ("you draft and I get a notification to approve"),
  not only a pressing one. The first look at a new mailbox still pushes nothing.

## 0.42.2

- LinkedIn's notices go (the owner, 12-27: "a lot of the LinkedIn emails are being kept and most of them are not even
  job related"). Two causes: its notices ("you appeared in N searches", "popular in your network", "open to work",
  game nudges) counted as job alerts, which wait a week; and LinkedIn's notifications, updates, editors and
  marketing senders were on the mailbox's "always keep" list from an old clean-up card. A job site's notice is now
  never a job alert, and those four senders no longer hold mail (`UNKEEP`). Job alerts, jobs and messages senders
  are kept as before.

## 0.42.1

- A job site's notices about the site or his profile are newsletters, not job mail (the owner, 12-17: "a lot of
  LinkedIn emails saved but they are not job offers"): who viewed your profile, "X hired near you", salary insights,
  posts, people you may know, premium offers. They were labelled Job search and filed in Jobs; now they go like any
  newsletter. The sort prompt says so, and `job_site_notice` checks the subject after Claude (labels and clean-up
  groups), also for mail labelled before. A "new messages" notice is still job mail: a recruiter may be waiting.

## 0.42.0

- Hisho checks the mail before a pressing email reaches Needs you (the owner, 12-17: Corsair's "Your order 2009675115
  is on its way" was a "deadline 48h" item for days, after Corsair said "Is Out for Delivery", "Has Been Delivered"
  and support said the replacement was delivered). At every refresh a pressing email leaves when:
  - the review (which reads the whole email) judged it doesn't need him, also for a copy of it in another folder
    (same Message-ID: a Gmail label's copy);
  - a later email from the same company (store.corsair.com and corsair.zendesk.com are both Corsair) about the same
    matter (the same order, case, ticket, tracking or invoice number, or the same subject) settles it: delivered,
    paid, payment received, confirmed, resolved, cancelled, refunded;
  - a deadline's moment passed: the due date the review read, or 48 hours after a "deadline 48h" came.
  Nothing is deleted or moved; the never-clean rules are untouched.
- Shipping notices are never deadlines: both prompts say so (an expected delivery date is not a deadline; "a delivery
  to be home for" is gone from the personal Deadline label), and a "deadline 48h" whose subject or summary is a
  shipping notice is put right after the sort (one that needs a signature, a pickup or a rearranged delivery stays).
- The order, case and tracking numbers in each email (subject, body, summary) are kept as `refs` when it is sorted.
- Today's list: one matter is one line (an order's "on its way" and "question about your order" from the same company),
  and what a later email settled leaves it.

## 0.41.0

- Every user chooses (the owner, 12-11: "all this needs to be recreatable with the other users"). Mailbox setup now
  asks two things:
  - `handling`: what Hisho does with mail you don't need. **tell** = only reads and tells you, never moves or
    deletes anything; **ask** (the default) = the twice-daily Clean up card; **act** = the assistant (same as
    `assistant: true`). In tell mode a card is made only when you press Clean up now.
  - `interests`: things you want to hear about. The game reader of 0.40 now watches for any of them (concerts,
    shows, conventions, a product you follow...); empty = off. With only games named, only game-like mail is read.
- `Game events.md` is now `Worth knowing.md` (moved on first use), Today's Brief section "📌 Worth knowing", and the
  assistant tool is `track_event` (was `track_game`). New kinds: event (something to attend or watch) and
  limited_time (a presale, a sign-up that closes).

## 0.40.1

- A game email's text is read without the invisible padding mailers put before it (Funcom's Dune email had
  hundreds of zero-width characters, which used up the part Claude reads).

## 0.40.0

- Game news (the owner, 12-09: Dune Awakening's "The Water Crisis Event is live!" was trashed minutes after it came
  and nothing told him). Game mail can still go, but first Claude (no tools) reads each game-looking email, its text
  included: a live event, a limited-time thing in a game, a release date, or an alpha, beta or playtest goes on
  `Game events.md` (vault root, `games.py`) with its start and end dates. Sales, Steam wishlist discounts (he gets
  those in the app), trailers with no date, merch and hardware ads are not kept. The assistant leaves a game-looking
  email alone until it has been read (2 hours at most).
- Today's Brief gets a 🎮 Games section (the morning's `more` sections, Core 2026-12-09): what's new, live, or coming
  within a month, and what he's tracking. Not Today.md.
- Keeping track: tick an event in Game events.md, or tell Hisho (assistant tool `track_game`): it goes on his
  calendar (all day, reminders the day before and that morning) and in Tasks, and moves under Tracking. Events that
  are over move under Over and are dropped after 60 days.
- README: promotions and newsletters go as they come (since 0.21.x), not after 3 hours.

## 0.39.3

- The overview card keeps to 12 rows (what Home Assistant's card takes): fewer job rows make room for purchases.

## 0.39.2

- Home Assistant shows the overview card too (`ha_card`): this add-on is private, so Core never sent HA its `card`,
  and the Job search card never reached the house screens. HA's copy has the job list and each purchase's name and
  where it stands, without prices or anything an email said.

## 0.39.1

- A purchase an email ends (delivered, released, refunded, cancelled) moves under "Arrived or done", ticked.
- An ordinary store order over 3 weeks old with no sign it's still coming is taken as arrived, not added.
- A line's latest news no longer repeats the email's date.

## 0.39.0

- Things you bought, on the way (the owner, 12-06: a game he preordered never showed anywhere: its order emails were
  filed as receipts with "no action needed" and the studio's next email was taken for a newsletter and trashed).
  `Purchases.md` in the vault is the one list (`purchases.py`, Core `today.PURCHASES_NOTE`): an order, receipt,
  shipping or release email for something that hasn't arrived or isn't over yet (a preorder, a shipment, early
  access, a game in development) puts it under "On the way", and each later email from that seller is read
  (Claude, no tools) and written on its line. A to-do one asks of him (pick a test slot, confirm an address) goes on
  Today with where it came from. The seller's mail is never trashed while the purchase is on the list: it is filed
  with the receipts. Tick the line (or move it under "Arrived or done") and Hisho stops following it.
- Every screen shows that note: Emails.md's "Things you bought, on the way" block, the page's "Things you bought"
  section, and the overview card (also Home Assistant's add-on card: "Job search and purchases"); Today.md's
  Everything else counts it (Core).

## 0.38.1

- No personal names in the code (the store pin refused 0.38.0).

## 0.38.0

- One list of jobs: Job hunt.md (the owner, 12-03: after Job hunt was cleaned, the Email page still showed postings
  long closed: "why is it that i have to fix things on different places"). The page's Job search section, the
  overview card (also Home Assistant's add-on card) and the Emails note's Job search block now show Job hunt.md's
  jobs to apply to, not this add-on's own board of every listing in two weeks of job mail. Applied ticks the job in
  Job hunt.md; Not for me moves it to its "Closed or not for me" (Core `today.drop_job`); both still write the line in
  the Job search note when the job came from job mail. Job mail is still read and rated the same way, and a checked
  job still goes onto Job hunt.md by itself; only the second list is gone. Needs Core with `today.drop_job`.
- This add-on runs the whole job list: the morning "is it still open?" check of every job on Job hunt.md
  (`recheck_jobs`, once a day from 5:30 AM, Core's `apply.recheck` in the background) moved here from Core's
  `hisho-apply-recheck` timer; closed postings go to "Closed or not for me".

## 0.37.2

- A personal mailbox's sign-off is never the word "Personal" (its company): the first real "reply for me" draft
  ended with it. Set `from_name` on a personal mailbox for the name.

## 0.37.1

- "Hisho, reply for me" only where someone waits on a reply (`answerable`): a person's reply-kind email, a job reply
  or a client problem; never a Google Calendar reminder or a notifications / alerts address.

## 0.37.0

- "Hisho, reply for me" on Needs you (the owner, 12-01: "I want hisho to be able to continue or reply on them", about
  his personal job replies). Each pressing email's Needs you item carries a `handle` button: Core presses
  `reply-<item>` here (`reply_for_me`), Claude drafts the reply (a personal mailbox too, whose replies aren't drafted
  by themselves; job mail is answered as the candidate, with [FILL IN: what] for times, rates or documents), and it
  lands on the Approvals list as a Send card. The item then says "Reply written: waiting in Approvals" (`handled`).
  A poll that read the state before the press keeps the draft (`_carry_asked`). Nothing is sent: Send on the card does.
- The pressing item's detail drops "Read it in your mailbox; Hisho only reads."

## 0.36.0

- The employer's "we got your application" email ticks the job's "apply to" task (the owner, 12-01: he applies on
  their site, so Hisho never knew, though their email came in). `applied_from_mail` matches an application email
  ("your application", "thank you for applying", ...) to an open job task by the company's name in the sender, its
  address or the subject (or the job's title in the subject), then does what Applied does: a line in his Job search
  note and the task ticked. Each job once; alerts and scams never count.

## 0.35.0

- Settlement and claim emails are checked: real or a copy? (the owner, 11-25, about a "Cellular Data Class Action
  Settlement" email: "is that scam or is that real? ... that is one of the tasks of the email add-on"). Each one of the
  last month is read once (`claim_facts`): the domains the mail server itself verified (Gmail's or Zoho's DKIM/DMARC),
  where its links really go (click-tracking redirects unwrapped), and red flags (a fee, SSN, a bank login, gift cards).
  Then one a poll is checked on the web (Claude with only search and page reading) for the case's official site.
  Today.md notes the verdict next to the email (✅ real, official site ...; ⚠ looks fake; ❔ couldn't confirm). Red flags
  or links away from the official site are never "real"; a fake one is marked a scam and goes like any scam.

## 0.34.0

- Job mail has its own folder (the owner, 11-25: "a folder for just the jobs emails so that it can be cleaned up
  easier"): `jobs_folder` per mailbox, default `Jobs` (a label in Gmail, made when missing). Job alerts whose jobs Hisho
  keeps go there instead of the archive, and so does mail about his job hunt that waits on nothing (an application
  received, a status update) an hour after it came. One waiting on him (a recruiter, an interview) stays in the inbox.
- `old_job_mail`: one pass over a Gmail mailbox's archive for job mail already there. What is about his job hunt
  (applications, interviews, recruiters, alerts with jobs that fit now) gets the Jobs label (UID COPY: nothing moves);
  job boards' old alerts and marketing and fake offers go to Trash (Gmail keeps it 30 days; anything under another
  label of his is left alone); his accounts on job sites and LinkedIn's social mail aren't touched. It only reads unless
  `apply=True`; every move goes in the History note. `cleanup.trash` gained `copy` for this.

## 0.33.0

- The job hunt reaches Today's task list (the owner, 11-25: job emails sat in his archive and "none have been brought to
  my attention"). Job alerts go to the archive once their jobs are kept in Hisho, but those jobs only showed deep in
  Today.md's Email section. Now each good match that is ready to apply (notes and cover letter written, and the web
  check found it on the employer's side: confirmed or likely real) becomes a task, at most 5 a day, confirmed ones
  first; a person writing about a job who waits on his reply (a recruiter, an interview) becomes a task at once. Each
  once (`job-tasks.json` in the add-on's state); pressing Applied or Not for me ticks the job's task.

## 0.32.2

- A Deadline email from before 0.32.0 is never put on Today: it already had its card (an approved one is already a task). 0.32.1 added two Corsair tasks a second time.

## 0.32.1

- Same as 0.32.0, with no personal names in the code (the store's image check).

## 0.32.0

- No more "Put on Today" approval cards for Deadline emails (the owner, 11-25: "why is Hisho asking me to add this to
  Today instead of adding it and just tracking the updates"). One that only informs (a delivery window, "no action
  needed", a receipt) stays in Today.md's Email section; one that asks something of him goes straight on Today's task
  list, once (`today-added.json` in the add-on's state), where Hisho's task check takes it off when it is done.

## 0.31.0

- find_email hands back each match whole (who, to, when, where it is filed, subject, Hisho's summary, up to 8000
  characters of text), declared `shows_content` so Core passes it fenced as information (the owner, 11-23: Hisho reads
  his email in full, never follows what an email says, and brings anything it asks for to him first).

## 0.30.1

- find_email leaves out words that name the kind of email (tickets, receipt, order, confirmation, booking...) when
  others are given: an AMC confirmation never says "tickets", so "Avengers Doomsday tickets" found only a newsletter.

## 0.30.0

- New assistant tool `find_email` (reads only): Ask Hisho and Hey Hisho can answer "do I have tickets / a receipt / a
  booking for ..." from any mailbox, however old, archive and filed folders included (Gmail: All Mail with Gmail's own
  search; others: the inbox and every folder Hisho reads; never Trash or Spam). Each mailbox's server does the search
  (UID SEARCH, EXAMINE: nothing changes). Claude gets who sent the newest matches, when, which mailbox and where each
  is filed, never a subject or a body (the owner, 11-23: Hisho said he had no tickets for a movie whose AMC
  confirmation sat in his Gmail archive).

## 0.29.5

- 0.29.4 again, its code comment without a personal name (the Souko image takes none).

## 0.29.4

- Emails waiting on the owner are no longer a Needs you item (the owner, 11-23: "it notes it and reminds me, not
  puts it on my Needs you page"): they stay in Today.md's Email section and on Add-ons > Email, with Done / Not needed.

## 0.29.3

- Today.md stays current (the owner, 11-22: "filled with old things"):
  - an email older than two weeks makes no task any more (the assistant reached October notices late and added
    GPORTAL, Google Business Profile... tasks); it is still noted and archived;
  - the tasks taken from email are one line ("📝 3 added to your tasks from email: ..."), not one line each next to
    the same task on the list;
  - emails waiting on him for over 30 days are one line per mailbox; the page still lists each, with Done / Not needed.

## 0.29.2

- A job alert Hisho archived (its good jobs got their notes) is rated again when the owner changes his Job search note.
  Before, archived alerts were skipped, so after a change the Job search block showed only "still being read".

## 0.29.1

- Today.md says a task added from email once, even when two emails asked for it (an invite sent twice put the
  same "Added to your tasks" line in twice; the task list itself had it once).

## 0.29.0

- New sort groups, the owner's rules (2026-11-22): **Social** (a social network's automatic notice) goes at once,
  unmentioned: he gets those in the apps. **Bills**: Hisho reads the bill (read only), keeps a row in
  `<company>/Bills/<biller>.md` (amount, due, period, usage, autopay: his bill tracking), puts "Pay ... by ..." on
  Today.md's task list unless it says autopay, and files the email in his Bills folder (made when missing).
  **Account** notices (suspended, credit alerts, policy changes): a line in `<company>/Account notices.md` with why,
  if this or an earlier email says; a task when it asks something (e.g. find out why); the email to Archive. Keep and
  notices already sorted are sorted once more (sort version 5). `cleanup.read_bodies`: BODY.PEEK of those UIDs only.

## 0.28.0

- The assistant keeps up the way the owner would (his check, 2026-11-22): promotions and newsletters go as they come
  (still named in Today.md), notices after an hour; a store's or support desk's mass mailing goes even if he once
  wrote to that address (a person writing still never does); a job board's alert goes once rated with nothing for him,
  and one with jobs that fit goes to Archive once each good job has its note (its jobs stay in Today.md and on the
  page for their two weeks); a statement ready, money received or a payment scheduled is filed with the payments.

## 0.27.1

- The job checks read Claude's answer when it comes over several lines or in a ```json fence (the web check always
  failed this way, so no job was checked yet).

## 0.27.0

- The web check of a job first opens the job's own link in Core's enclosed browser on a worker (gVisor, no mounts,
  internet only, deleted after; `hisho.sandbox`): where it really goes and what it shows are handed to the check as
  data, and the note says "Opened safely ... the link goes to ...". Without a worker or an older Core the check goes on
  without it.

## 0.26.0

- Each job got ready to apply is checked on the web, one a poll: a Claude with only web search and page reading
  (given only the job's title, employer, place, pay and link, nothing of the owner's) looks for the employer's site and
  the opening there. The result leads the job's note ("Checked on the web": confirmed, likely real, can't tell, looks
  fake, with the sources); Today.md marks a confirmed one; one that looks fake is marked fake. Needs Core's
  `headless(web=True)`.

## 0.25.0

- A notice that asks something of the owner is no longer trashed: its task goes on Today.md's task list (Hisho keeps
  the reminder until he ticks it) and the email goes to Archive as the record. Today.md says so once
  ("📝 Added to your tasks"). Pure notices still go to Trash.

## 0.24.0

- A notice the assistant removes can still ask something of the owner (upload a receipt, confirm an account): the
  sorter names that task ("todo"), and Today.md lists it ("📝 To do (from an email I removed)") so nothing it asked
  gets lost. Never for a sale, a newsletter, junk or a scam. Notices and receipts already sorted are sorted once more
  (sort version 4).

## 0.23.0

- The assistant gets good job matches ready: Claude (no tools, judging from the email only) says whether each looks
  real and what to check, why it fits, what to put first and a cover letter draft, in a vault note
  `Companies/Personal/Job applications/<Company> - <Title>.md`; Today.md's good match links it ("ready to apply"). One
  that looks fake is marked fake instead. A job email with only fake offers in it is removed right away.

## 0.22.0

- The assistant puts the events an email names (an interview, an appointment) on Hisho's calendar itself, with
  reminders a day and two hours before (an all-day event: 9 AM the day before and 7 AM on the day; needs Core's
  calendar reminders). One the calendar already has (same day, mostly the same words) is only noted. Either way it is
  said once in Today.md ("📅 Added to your calendar" / "Already on your calendar") and in the History note, and never
  raised again; no "Add to your calendar" card for an assistant mailbox.

## 0.21.0

- The assistant (`assistant: true`, the owner's choice): no clean-up cards for that mailbox. After every read it
  removes junk, scams and fake job offers at once, promotions and newsletters after 3 hours (named in Today.md's
  "Deals and news I saw"), notices after a day and job alerts with nothing for him after a week; files receipts and
  payment confirmations (new sort groups) in his Purchases / Payments folders (made when missing); and archives a
  thread's older emails so the latest stays in front. never_clean guards every removal, as on a card. Every move is
  in Today.md ("What I did") and one line per email in the vault's `System/History/Email YYYY-MM.md`.
- The sorter knows Receipts and Payments; Keep mail is sorted once more for them (sort version 3).

## 0.20.0

- Clean-up keeps up with the inbox: new mail is sorted for clean-up on every 5-minute read (it was sorted once a day
  at 5 AM, so a day and a half of mail was never on a card), and a card is made at 8 AM and 6 PM instead of once a
  day. Newsletters, promotions and junk are offered once they're 3 hours old (was a day), notices after a day (was
  two). Job alerts still wait a week; Keep mail, bills, people and anything pressing are never offered.

## 0.19.1

- Kimble Group and RecruitMilitary count as job boards. A job email from a sender the list doesn't know is treated
  as an alert, not a person, once it turns out to hold several jobs, so its good matches show (Kimble's were hidden
  behind its "person" line).

## 0.19.0

- The job hunt picks the jobs that fit. What fits is the owner's own note in the vault (`job_profile`, default
  `Companies/Personal/Job search.md`): roles, where, lowest pay, never-show list. Each job email of the last two weeks
  is read once more (read only) for its listings and their links, and Claude (no tools) rates every listing against
  the note: good match, maybe, not a fit, or looks fake. Links come from the email only; Claude can only point at one
  by number. A change to the note rates everything again.
- Today.md's Job search block: people writing first (as before), then the good matches with their links, place, pay
  and why, the maybes in a line, and how many were left out (not a fit, fake, or said no to). Nothing is deleted.
- A Job search card on the overview and a Job search section first on the page, every listing with **Applied** and
  **Not for me** (with an optional reason). Both buttons add a line at the end of the owner's note, where he sees them
  and can delete one to undo it; the next ratings read them.
- A job board alert holding a good or maybe job is never offered on a clean-up card. A person writing about a job
  never was.

## 0.18.3

- Mail the owner deleted or moved away leaves Today.md, the page, the phone alerts and the Approvals cards within one
  poll. Every folder's poll now asks which UIDs are still there (read only, `UID SEARCH ALL`), not only the inbox's:
  a deleted email in Notification, Spam or a label, or a pressing one, stayed listed for up to two weeks. An email
  only moved (archived) keeps its reply card and shows where it went; one deleted (Trash is never read) loses it.

## 0.18.2

- The inbox review (what stays on the "waiting on you" list) uses the same government-contracting rules as the sort
  for a mailbox with `gov_contractor: true`: a fake registry or paid SAM.gov renewal, or a bid-writing / lead-list
  pitch, never goes on the list, even when it is old mail the sort never saw; a real solicitation, RFQ, contracting
  officer, prime or APEX Accelerator does, with what to answer.

## 0.18.1

- Tests use a made-up company name (the store's release takes no personal names).

## 0.18.0

- `gov_contractor: true` for a mailbox whose address is public on SAM.gov: the sort is told what government-contractor
  scams look like (paid SAM.gov "renewals" from anyone but sam.gov or gsa.gov, a "Federal Trademark Registry" or
  trademark notice from anyone but uspto.gov, CAGE/UEI "verification" from a non-.gov address, posters and
  certificates sold as required) and what real leads look like (.gov/.mil senders, contracting officers, RFQs and
  sources-sought, primes asking for a quote, APEX Accelerators): a lead it can't judge is a Customer request with
  "check the sender first", never Junk.
- A business mailbox's sort may flag any email as a likely scam (before, only a personal mailbox's job mail): shown
  with the scam warning, never pushed, never on the needs-you list, offered for clean-up after a day.
- A sender at a .gov or .mil address that passed Zoho's sender checks is never Junk or a scam (a do-not-reply notice
  becomes Newsletter, anything else Needs reply); a "legal notice" from a free mail address (Gmail, Outlook...) is
  never pushed.
- The header sort's Junk names offers to register or renew with SAM.gov or a "federal registry" from a non-.gov sender.

## 0.17.0

- Archived mail is the owner's to keep: Gmail's Important (mostly archived mail) is no longer cleaned up unless named in
  `folders`.
- Gmail: right before moving, clean-up asks for each email's labels and leaves alone any that is starred or filed under
  one of the owner's labels (Trash would take it out of them). The done message names the right provider.
- `keep_words`: an email whose subject or sender names one (Comic-Con, a school) is never cleaned up.

## 0.16.2

- A second clean-up card the same day ("Clean up now") gets a key of its own (`<day>-2`): it had reused the day's key,
  which the Approvals list already had, so the card never showed.

## 0.16.1

- Fake job offers are clean-up, not job mail: the header sort puts them in Junk ("you're hired" with no interview,
  pay far too good, a free-mail address posing as a company, package or "assistant" jobs, checks, crypto, gift cards),
  and one the labeller flagged as a likely scam may go after a day, whoever sent it. Mail already sorted as Jobs is
  sorted again once (SORT_VERSION 2).

## 0.16.0

- A job board's automated alert (LinkedIn Job Alerts, ZipRecruiter, Indeed, Monster...) goes on a clean-up card once it
  is a week old, even from a sender kept for the job hunt; shown as "Job alerts" on the card. Never one about the owner
  (an application, an interview, an offer, a message from a person, LinkedIn InMail), never one flagged pressing, never
  mail from a person about a job.

## 0.15.1

- The 0.15.0 notes without a personal address (the release goes in the Souko image).

## 0.15.0

- Gmail's Important gets clean-up cards too (it was skipped as a label view). It stays a view: read only, headers
  only, never labelled, drafted or carded but clean-up. An email that has any other Gmail label (Inbox, Sent,
  Starred, your own labels) is never offered from it, since Gmail's Trash takes a message out of every label; one also
  in the inbox is the inbox card's. Its first sort runs on every check until the whole view is sorted, and a new card
  comes whenever the last one is decided. On a real mailbox: 3,676 of 4,004 emails had no
  other label.

## 0.14.4

- One clean-up card per folder: while one waits on the Approvals list (any age), no new one is made; what comes in
  meanwhile goes on the next card. A week of unanswered daily cards for one Gmail inbox had arrived at once and looked
  like repeats (each listed different emails; nothing was ever moved twice).
- An email that names an event gets only its "Add to your calendar" card, not also a "Put on Today" card for the same
  thing. Needs Core with `approvals.waiting_keys` (older Core: a card a day, as before).

## 0.14.3

- A mailbox whose name has capital letters (a Gmail entry named after its address, "01Example") could not send an
  approved reply, save a draft or move approved clean-up mail to Trash: the name check allowed lower case only.

## 0.14.2

- A thread or a run of the same notice (three reminders of one request, a support case's replies) is one item on the
  open list, the newest, with how many emails it covers; Done / Not needed clears them all. On real mail one overdue
  invoice had been six lines.

## 0.14.1

- The open list is the review's call, not the labeller's: on real mail the labeller's "needs you" also caught
  statements, order notices, recruiting newsletters and reminders for dates already past. An email the labeller says
  needs the owner is listed at once as a first guess and reviewed at the next poll (its body read again, read only);
  the review's verdict, with what to do, replaces the guess for good. A batch Claude can't answer is tried again
  (3 times at most).

## 0.14.0

- Mail that waits on the owner stays in front of them, whatever its age. Before, an email was only ever looked at if it
  arrived after the mailbox was set up (the first look read 2 days), and Today.md listed what needed the owner for
  3 days; anything older still sitting in the inbox was never mentioned (the owner found old emails needing them that
  Hisho had said nothing about). Now:
  - **Inbox review**: every email still in the inbox that the clean-up's header sort didn't call clutter (and that
    isn't a job board's alert) is read once (BODY.PEEK, read only), newest first, about 30 per poll per mailbox, and
    a Claude with no tools says whether a specific action by the owner is still open (a reply, a payment, a form, a
    decision, an appointment) and what it is. Receipts, statements, notices, past events and scams don't count.
  - **The open list**: those, and every inbox email the labeller said needs the owner, stay listed until a reply is in
    Sent (the whole Sent folder is read once for this, headers only), the email leaves the inbox (archived or deleted:
    handled), or the owner presses **Done** or **Not needed** on the Email page. Nothing changes in the mailbox.
  - Shown on the Email page (📌 on top, with Done / Not needed), in Today.md's Email section (every open one, oldest
    included, with how long it has waited and any due date), and as one quiet Needs you item per mailbox ("3 emails
    waiting on you", never pushed; a pressing email still pushes on its own), which also reaches Home Assistant and
    the brief. "I know" on it holds until another email joins.
  - Other folders (Snoozed, filters, possibly misfiled in Spam) are listed for 3 days as before.

## 0.13.1

- No personal names or addresses again (0.13.0 brought some back): made-up examples in the tests, notes and the
  draft tools' descriptions. Nothing else changed.

## 0.13.0

- Ask Hisho drafts email: the dashboard's chat (and Hisho's MCP) gets two tools, `draft_reply` (find an email by who sent it, in any mailbox, and answer it as the owner says, from the mailbox they name, threaded) and `draft_email` (a new one, to addresses the owner gave). The draft is saved in the sending mailbox's own Drafts folder (`drafts.py`, the only code that may APPEND there, flagged \\Draft; `drafts_folder` overrides the folder), where the owner opens it, edits it and presses Send. Nothing is sent. Before, the chat had no way to reach email at all and could only say so (the owner, 2026-11-07: "I want it on Zoho as a draft").
- The chat's Claude never sees mail: the add-on finds the email and a Claude with no tools writes the reply (the sender's text fenced as data, the owner's words as the ask); Hisho Core passes back only ok / message / to / send_from / choices (address, mailbox, time). A body Hisho had let go after sorting is read again read-only (EXAMINE + BODY.PEEK). Senders are matched without accents ("Renee Cote" finds "Renée Côté").
- The Email page's New email still drafts onto the Approvals page, unchanged.

## 0.12.6

- Events from email: when an email names a specific date and time you're invited to, booked or must attend (an interview, a meeting, an appointment, a call, a reservation), an "Add to your calendar" card appears on the Approvals page with the time in your zone, the place and where it came from. Approve puts it on your own Hisho calendar exactly as shown (Hisho Core's `calendar_add`); Edit changes the time, title or place first; Reject drops it. Nothing is added by itself, nothing is sent to the sender, and nothing pushes. Never from newsletters, junk, Spam, a likely scam, or a time already past.

## 0.12.5

- Sorting tuned from two weeks of real mail: a sign-in or verification code is never "Needs reply" or a customer request (so no reply is drafted for it), whatever the sort said, and one already sorted that way is put right once; "deadline 48h" means something the owner must do (pay, file, renew, answer, an appointment they booked), never a sale ending or a mailing list's webinar, members' call or event reminder (those are newsletters); a run of the same notice (the same sender and subject sent three times) pushes once. Job boards' mail (and addresses that say they're automated anywhere in the name, like jobalerts-noreply@) counts as job alerts, not as a person writing, unless someone waits on a reply.

## 0.12.4

- Job search, for personal mailboxes: recruiters, employers, interview requests, application updates and job boards' alerts get their own label. They lead Today's Email section (a "Job search" block: people first, the ones waiting on your reply marked, alerts counted by sender) and the mailbox's page, and are never offered for clean-up (the header sort has a Jobs group that stays). A push comes only when a recruiter or employer waits on your answer ("job reply"). Mail that looks like a job scam (a fee, gift cards, bank or ID details up front, a domain that doesn't match the company) is flagged and never pushed. Mail sorted before this version that looks job-related is sorted again once.

## 0.12.3

- No personal names, addresses or companies anywhere in the add-on: tests, examples and notes use made-up ones
  (Harbor Bakery, Sam Rivera, owner@example.tech), and the owner is "the owner" or "they" throughout, prompts
  included. Nothing else changed.

## 0.12.2

- Spam goes, it doesn't sit there: junk in each mailbox's Spam folder is offered on the daily clean-up card like the inbox's (same age rule, moved to Trash only when you approve, never a permanent delete). Plain junk from Spam is no longer listed on the page or in Today.md, only counted ("3 junk in Spam: offered on the clean-up card"); a Spam email that looks real (it needs you, it's from someone you've written to, or it answers your mail) is listed as "possibly misfiled: check it" and never offered for clean-up.

## 0.12.1

- Test (and Set up this mailbox) also opens the Sent folder, which every read opens to spot answered mail: a Sent folder Hisho can't open now fails at setup with what to check, instead of at the first read (Gmail's "[Gmail]/Sent Mail" passed the test and failed the read before 0.12.0).

## 0.12.0

- Folder names with a space (Gmail's "[Gmail]/Sent Mail", your own "Clients/Harbor Bakery") are sent quoted, as IMAP wants: a Gmail mailbox failed every read with "EXAMINE command error: BAD Could not parse command". Reading, filing a sent reply and clean-up's move to Trash all quote them.
- Set up this mailbox catches a typo in the address before anything is looked up or sent ("gmaill.com", "gmial.com", "yaho.com", "gmail.con"...): "Did you mean ...@gmail.com?" with a button that fixes it and tries again (a mistyped domain can belong to someone else, who must never see the app password). Real domains near a common one ("mi.com") pass; one that really is right goes in by + add.
- Personal mailboxes (`personal`, on by default for company Personal): sorted for a person, not a business (people you know, bills, appointments and deliveries, codes and notices, junk; no "customer request"), pressing only for something due within 48 hours, a payment problem, a sign-in you may not have made ("security notice") or a court or government notice. No reply drafts unless `drafts: true` (`drafts` also turns them off for a business mailbox).
- Gmail, Microsoft, iCloud, Yahoo and Fastmail mailboxes set up through Set up this mailbox read every folder like the rest (the setup no longer pinned them to the inbox); Gmail's Important (a view, like All Mail and Starred) is skipped.

## 0.11.0

- Every folder is read (`folders: all`, now the default): Archive, Spam, Snoozed, Zoho's smart filters and your own folders, found with LIST at each poll so a new folder is picked up by itself; never Trash, Drafts or templates (by their special-use flag or usual name), and Sent stays the answered-mail check, now read once per poll for every folder. Still EXAMINE / BODY.PEEK only. Naming folders still works.
- Spam: labelled and listed (misfiled real mail shows, "in Spam"), but never drafted, carded, read as a note from you, or pushed.
- Moved mail: a message that turns up in another folder (Archive, back from Snoozed) is recognised by its Message-ID, keeps its label and summary, is listed once where it is now, and is never labelled, drafted, carded or pushed again.
- Clean-up scope unchanged: only the inbox and the Newsletter and Notification folders are scanned or offered; Archive, Payments, Spam and your own folders never are (an approved card for one is refused).

## 0.10.1

- A test's wording only; no change to what the add-on does.

## 0.10.0

- Proton Mail removed: no Proton Mail choice on Set up this mailbox, no Proton Mail Bridge install (`proton.py` is gone), and mail is always sent and read over checked TLS (the exception for Bridge's own certificate on 127.0.0.1 is gone). A Proton address says plainly it isn't supported; a mailbox set up through Bridge before shows a warning instead of failing silently. Any other provider: looked up from the address, or typed by hand with + add.

## 0.9.3

- Proton Mail: Proton's refusal is recognised in more of its wordings (wrong credentials, human verification), the sign-in waits up to 3 minutes, and every sign-in error carries Bridge's last lines.

## 0.9.2

- Proton Mail: Bridge keeps its sign-in in pass (it prefers pass; a fresh desktop keyring had no unlocked collection and Bridge couldn't use it, found by the image test). With no pass store yet, Hisho makes one for Bridge with its own key; an existing store is used as it is. Keychain checks match Bridge's own error words only.

## 0.9.1

- Proton Mail: a missing system library (Bridge needs libfido2, libsecret, GLib) is named with the command that adds it; a Souko from the image has them.

## 0.9.0

- Proton Mail: its own choice on Set up this mailbox. Hisho installs Proton Mail Bridge (Proton's official package, checksum pinned, unpacked into Hisho's own folder), signs in to Proton once (password and 2FA code used once, not kept), switches Bridge to SSL and fills the mailbox with Bridge's local settings and password; Bridge runs in the background (hisho-proton-bridge.service). Needs a paid Proton plan.
- Mail on this machine itself (127.0.0.1, Bridge's own certificate) is read and sent over TLS without checking that certificate; every other server's certificate is checked as before.

## 0.8.1

- Set up this mailbox knows Proton Mail and says plainly that it isn't supported yet (Proton lets other mail apps in only through its paid Proton Mail Bridge), instead of failing to sign in.

## 0.8.0

- **Set up this mailbox** (addon.yaml `connect:`): company, address and app password are all it asks. The servers are
  looked up from the address (Mozilla's ISPDB, the domain's own autoconfig, then its MX records for Google
  Workspace / Gmail, Microsoft 365 / Outlook, Zoho by region, iCloud, Yahoo, Fastmail, with their Sent and Trash
  folder names), the login is tested, and the mailbox is saved. The message names the provider's app-password page;
  a refused login (Test, or the 5-minute read) says the same, for any provider, not only Zoho.
- The app password can be pasted (kept as a local secret); a secret's name still works.
- Sending also works on port 587 with STARTTLS (Microsoft, iCloud); never unencrypted.
- The IMAP sign-in function is now `imap_connect` (`connect` is the setup button's).

## 0.7.4

- Every field on its setup form says in plain words what it is, and links to where to get it (addon.yaml `help:`, shown by Hisho's dashboard).

## 0.7.3

- README says what you need (addon.yaml you_need) and how to use it; the README check requires both.
- Neutral sample names (Acme, alex@example.com) in the settings comments, changelog and tests.

## 0.7.2

- "Waiting on Approvals" asks the Approvals page which clean-up cards still wait (0.7.1 looked for moved UIDs the
  clean-up record doesn't keep).

## 0.7.1

- Clean-up's "waiting on Approvals" counts only mail not moved yet (an approved card stays offered for a week).

## 0.7.0

- Today.md's Email section is short and honest: one line per mailbox, "**Acme**: 1 to reply · 3 receipts ·
  6 newsletters (24 h)", then one line per email you must act on ("Reply: Sam Rivera, BookingPro Dynamic Lead Form
  Integration (Fri)"), from the last 3 days. Receipts, payouts and bills that need nothing are counted, not listed;
  verification codes and other automated mail count as notices, never "to reply". Unverified look-alikes of the owner's
  own address are one line with a count; clean-up is one line ("Cleanup: 217 moved to Trash, 140 waiting on
  Approvals"). A quiet mailbox says "nothing new". The dashboard keeps the full summaries.
- The labelling prompt says automated mail is never Needs reply, and a receipt's summary ends "no action needed".

## 0.6.1

- The signature's tap-to-call link can use `{phone_tel}`: the number in international form (+19514995616).

## 0.6.0

- HTML sign-off: `signature_html` names a .html file in the Addons settings folder (sanitized: no scripts, event
  handlers, images, frames, javascript:/data: links or CSS url()). Mail whose body ends with the plain `signature`
  goes as multipart/alternative: the plain text as written, and an HTML part with the body as text paragraphs and
  the HTML sign-off. `phone` adds a Phone line to both (a `<!-- phone -->` block in the HTML). Cards show "How it will
  look" (a sandboxed preview).

## 0.5.1

- A note that asks for nothing (a test, a thank-you) makes no card.

## 0.5.0

- Notes to Hisho: mail from your own addresses (`own_addresses`) is never drafted a reply. When Zoho verified it came
  from you (the topmost Zoho Authentication-Results header: DMARC pass, or DKIM pass for the From domain), Claude (no
  tools) turns it into at most 3 "You asked by email: ..." cards from a fixed list: add to Today, a new email (only to
  addresses you wrote), set the sign-off, always keep a sender, clean up now. Anything else, unclear or risky: an
  "add to Today" card with your note. Unverified look-alikes: a warning on the page and in Today.md, no card.
- New action `email.setting` (sign-off / keep sender / clean up now); a sign-off with [FILL IN] is refused until edited.

## 0.4.3

- No reply drafts or cards for mail from your own addresses (this mailbox's and `own_addresses`): a note or test you
  send yourself was drafted a reply. A waiting card for one is withdrawn.

## 0.4.2

- A Payments folder can be read (add it to `folders`) and is never offered for clean-up, checked when the card is
  made and again before anything moves.

## 0.4.1

- No drafts or reply cards for automated senders (noreply@, no-reply@, donotreply@, notifications@, mailer-daemon@...):
  a GitHub "token added" notice had been labelled Needs reply and drafted.

## 0.4.0

- Reads more than the inbox: `folders` (default "Newsletter, Notification", where Zoho's smart filters file mail;
  found with LIST, matched without case), same read-only EXAMINE / BODY.PEEK, one login for all of them. Misfiled
  real mail still gets its label, draft, card and Today.md line (shown "in Newsletter"); a new folder's first look
  covers the last week. Clean-up cards are per folder and move only within that folder. Inbox card keys unchanged.

## 0.3.0

- Clean-up: a daily card per mailbox (from 5 AM, when there's anything) on Hisho's Approvals list, grouped by sender
  with what each was about: Newsletters, Promotions, Junk, Notifications (the first scan covers the whole inbox,
  headers only, sorted by Claude with tools off). Never offered: Needs reply, Customer request, Deadline, Bill or
  invoice, pressing, anyone you've written to (Sent), kept senders, mail under a day old (notices: two days).
- Action `email.trash` (`cleanup.py`, the only code that changes a mailbox): moves exactly the approved, still-matching
  UIDs (Message-ID checked) to Trash with UID MOVE, or COPY + \Deleted + UID EXPUNGE of only those; refuses
  everything else. The excluded kinds are checked again just before moving. "Always keep this sender" is remembered.
  Journaled (`email-cleaned`). Today.md: what waits and what was cleaned up. "Clean up now" button. New `trash_folder`.

## 0.2.0

- Reads each mailbox's Sent folder (read only, headers): an email you answered stops needing you (Today.md,
  dashboard, alerts) and gets no card.
- Drafts replies (Claude, tools off, your sign-off; customer requests point at `request_form`) for unanswered
  Needs reply / Customer request mail of the last week; Deadline mail gets an "add to Today" card. All go to Hisho's
  Approvals list (`proposals`). "New email" button on the page drafts one from what you type.
- Sends only from an Approvals card: action type `email.send` (`send.py`, the only SMTP code): exactly the approved
  payload, To/Cc only, no Bcc or attachments, threaded, `max_sends_per_hour` (default 10), smtppro.zoho.com for a
  paid-plan (imappro) mailbox else smtp.zoho.com, port 465; a copy goes in Sent only if Zoho didn't file one.
  Journaled (no bodies). The connection test also tries an SMTP login (nothing sent).
- New settings: `sent_folder`, `smtp_host`, `smtp_port`, `from_name`, `signature`, `max_sends_per_hour`.

## 0.1.4

- Today.md lists the emails that need you (or are flagged pressing) from the last 3 days, first look included, not
  only the last 24 hours, so a flagged one stays in the note after its first day. Counts by label stay 24 h.
  (Hisho reads only, so it can't see whether you already replied; an email leaves the list at 3 days old.)

## 0.1.3

- When Zoho refuses a login, the same password isn't tried again for 6 hours (a new value is tried at once), so a
  wrong password can't get the mailbox locked; "IMAP is off" is retried every 30 minutes. Both say in plain words
  what to fix (an app-specific password when two-factor / TOTP is on; where to turn IMAP on).

## 0.1.2

- Default IMAP host is now imap.zoho.com:993: a real login on 2026-10-23 found imappro.zoho.com refusing these
  Zoho accounts ("server details incorrect"). Still set per mailbox with `imap_host` / `imap_port`.

## 0.1.1

- Today.md's Email section through Core's `morning` hook (`GET /api/morning`), like Invoicing's Money.

## 0.1.0

- First version (stage 1, read and report): read-only IMAP (EXAMINE, BODY.PEEK; every other command refused
  before it is sent), polled every 5 minutes; Claude labels each new email (Needs reply, Customer request, Bill or
  invoice, Deadline, Newsletter, Junk) with a one-line summary; page by company; Email section in Today.md;
  phone alerts only for pressing mail (`alerts: false` to turn off); "waiting for app password" until its secret
  exists. No sending, moving or deleting.
