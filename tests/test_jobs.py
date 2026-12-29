"""0.19.0: the job hunt. Job emails are read again for their listings and links, Claude rates each listing against the
owner's own Job search note, and Today.md, the overview card and the page show the good ones first; the rest are
counted, never deleted. Run with Hisho's venv at the repository's top: ~/code/hisho/.venv/bin/python -m pytest -q"""
import datetime as dt
import email
import email.policy
import json
import os
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from hisho import addons

NOW = dt.datetime(2026, 11, 20, 18, 0, tzinfo=dt.timezone.utc)
GMAIL = {"company": "Personal", "address": "a@gmail.com", "password": "GMAIL_APP_PASSWORD", "imap_host": "imap.gmail.com"}
NOTE = """# Job search

## Roles I want
- Junior software developer, full stack or backend
- IT support or sysadmin

## Where
Near Riverton, CA, or remote.

## Never show me
Sales, warehouse, retail.
"""
ALERT_HTML = """<html><body><h2>Jobs for you</h2>
<p><a href="https://www.indeed.com/viewjob?jk=1&amp;from=alert">Junior Software Developer</a> New York Jets, Remote, $85k</p>
<p><a href="https://www.indeed.com/viewjob?jk=2">Payroll Specialist</a> Lecangs, Perris CA</p>
<p><a href="https://www.indeed.com/unsubscribe?u=1">Unsubscribe</a></p></body></html>"""


@pytest.fixture
def mod(addon, monkeypatch, tmp_path):
    m = addons.provider(addon)
    monkeypatch.setenv("HISHO_STATE_DIR", str(tmp_path / "state"))
    monkeypatch.setattr(m, "_now", lambda: NOW)
    monkeypatch.setattr(m, "_tz", lambda: ZoneInfo("America/Los_Angeles"))
    return m


def note_file(text=NOTE) -> Path:
    path = Path(os.environ["HISHO_ROOT"]) / "Companies/Personal/Job search.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


def alert_msg(html_body=ALERT_HTML):
    raw = ("From: Indeed <donotreply@match.indeed.com>\r\nSubject: Junior Software Developer @ New York Jets\r\n"
           "Content-Type: text/html; charset=utf-8\r\n\r\n" + html_body).encode()
    return email.message_from_bytes(raw, policy=email.policy.default)


def test_listing_text_numbers_the_jobs_links_and_skips_unsubscribe(mod):
    text, links = mod.jobs.listing_text(alert_msg())
    assert "Junior Software Developer [L1]" in text and "Payroll Specialist [L2]" in text
    assert links == ["https://www.indeed.com/viewjob?jk=1&from=alert", "https://www.indeed.com/viewjob?jk=2"]
    assert "Unsubscribe [L" not in text


def test_rating_uses_his_note_and_only_links_from_the_email(mod):
    note_file()
    text, links = mod.jobs.listing_text(alert_msg())
    m = {"uid": 5, "from_addr": "donotreply@match.indeed.com", "subject": "s", "listing": text, "links": links}
    seen = []

    def ask(prompt):
        seen.append(prompt)
        return "\n".join([
            json.dumps({"id": 1, "title": "Junior Software Developer", "company": "New York Jets", "place": "Remote",
                        "pay": "$85k", "fit": "good", "why": "Junior dev, remote", "link": "L1"}),
            json.dumps({"id": 1, "title": "Payroll Specialist", "company": "Lecangs", "fit": "no", "why": "Not tech",
                        "link": "L9"}),                                       # no such link: dropped, row kept
            json.dumps({"id": 1, "title": "Cash mover", "company": "x", "fit": "great"}),   # unknown fit: dropped
            json.dumps({"id": 2, "title": "Ghost", "fit": "good"})])                       # unknown email: dropped
    got = mod.jobs.rate(mod.jobs.read_note(GMAIL), [m], ask)
    assert "Junior software developer, full stack" in seen[0] and "Never show me" in seen[0]
    assert [(j["title"], j["fit"], j["url"]) for j in got[5]] == [
        ("Junior Software Developer", "good", "https://www.indeed.com/viewjob?jk=1&from=alert"),
        ("Payroll Specialist", "no", "")]
    assert mod.jobs.rate("", [m], ask) == {}           # no note: nothing rated


def test_the_note_key_ignores_comments_and_his_button_log(mod):
    k = mod.jobs.note_key(NOTE)
    assert k and mod.jobs.note_key(NOTE + "\n<!-- a comment -->\n") == k
    assert mod.jobs.note_key(NOTE + "\n## What you pressed\n- 2026-11-20 Applied: X at Y\n") == k
    assert mod.jobs.note_key(NOTE.replace("Riverton", "Lakeview")) != k
    assert mod.jobs.note_key("") == ""


def _rated(uid, title, company, fit, hours=2, frm="Indeed", addr="donotreply@match.indeed.com", **extra):
    return {"uid": uid, "from_name": frm, "from_addr": addr, "subject": f"{title} @ {company}", "label": "Job search",
            "summary": "alert", "pressing": "", "received": (NOW - dt.timedelta(hours=hours)).isoformat(),
            "listing": "x", "links": [], "jobs_for": mod_key(),
            "jobs": [{"key": key(title, company), "title": title, "company": company, "place": "Remote", "pay": "$85k",
                      "fit": fit, "why": "why " + title, "url": f"https://jobs.example/{uid}"}], **extra}


def mod_key():
    from hashlib import sha1
    import re
    text = "\n".join(l.rstrip() for l in re.sub(r"(?s)<!--.*?-->", "", NOTE).splitlines() if l.strip())
    return sha1(text.encode()).hexdigest()[:12]


def key(title, company):
    from hashlib import sha1
    import re
    n = lambda s: " ".join(re.sub(r"[^a-z0-9]+", " ", s.lower()).split())
    return sha1(f"{n(title)}|{n(company)}".encode()).hexdigest()[:12]


def board_state(mod):
    note_file()
    assert mod.jobs.note_key(NOTE) == mod_key()
    msgs = [_rated(1, "Junior Software Developer", "New York Jets", "good"),
            _rated(2, "Junior Software Developer", "New York Jets", "good", hours=30, frm="LinkedIn",
                   addr="jobalerts-noreply@linkedin.com"),               # same job, another board: once
            _rated(3, "IT Support Specialist", "US Navy", "maybe"),
            _rated(4, "Payroll Specialist", "Lecangs", "no"),
            _rated(5, "Reship packages from home", "Easy Co", "scam"),
            _rated(6, "Help Desk Tech", "Old Co", "good", hours=24 * 20),   # older than two weeks
            _rated(7, "Gone Dev", "Deleted Co", "good", gone=NOW.isoformat()),  # he deleted it
            {"uid": 8, "from_name": "Pat Recruiter", "from_addr": "pat@acme-staffing.example", "subject": "Interview Tuesday?",
             "label": "Job search", "summary": "interview", "pressing": "job reply",
             "received": (NOW - dt.timedelta(hours=1)).isoformat()}]
    mod.save_state("home", {"status": "ok", "uidvalidity": "1", "messages": msgs})


def hunt_state(mod):
    """board_state plus Job hunt.md with two jobs: one the add-on put there (its job key known), one he added."""
    import hisho.today
    board_state(mod)
    vault = Path(os.environ["HISHO_ROOT"])
    apps = vault / "Companies/Personal/Job applications"
    apps.mkdir(parents=True, exist_ok=True)
    (apps / "New York Jets - Junior Software Developer.md").write_text(
        "# Junior Software Developer at New York Jets\n\n**Apply here:** https://jobs.example/1\n\n"
        "## Checked on the web (Nov 20): Confirmed\n- The opening: https://nyjets.example/careers/42\n")
    jets = ("Personal: apply to Junior Software Developer, New York Jets (Remote, $85k); confirmed on their site, notes "
            "and cover letter ready: [[Companies/Personal/Job applications/New York Jets - Junior Software Developer|ready to apply]]")
    hisho.today.add_job(vault, jets)
    hisho.today.add_job(vault, "Help Desk, Acme (Riverton)")
    mod._job_tasks_path().parent.mkdir(parents=True, exist_ok=True)
    mod._job_tasks_path().write_text(json.dumps({key("Junior Software Developer", "New York Jets"):
                                                 {"text": jets, "job": True, "day": "2026-11-20"}}))
    return vault


def test_the_email_brief_points_at_job_hunt_and_lists_no_jobs_of_its_own(mod):
    """The owner (2026-12-03): the Email add-on kept its own list of job matches (every listing of two weeks of job mail),
    so jobs long closed still showed after Job hunt.md was cleaned. Job hunt.md is now the one list."""
    hunt_state(mod)
    lines = mod.job_lines({"home": {**GMAIL}}, NOW, ZoneInfo("America/Los_Angeles"))
    assert lines[0] == "- **Job search** ([[Companies/Personal/Job search|what you want]])"
    assert lines[1].startswith("    - **waiting on your reply**: Pat Recruiter")
    assert lines[2:] == ["    - 💼 2 jobs to apply to: [[Job hunt]]"]
    assert not any(w in l for l in lines for w in ("Junior Software", "US Navy", "Help Desk Tech", "Maybe", "Left out"))


def test_without_his_note_today_says_where_to_write_it(mod):
    board_state(mod)
    (Path(os.environ["HISHO_ROOT"]) / "Companies/Personal/Job search.md").unlink()
    lines = mod.job_lines({"home": {**GMAIL}}, NOW, ZoneInfo("America/Los_Angeles"))
    assert lines[-1].startswith("    - 5 job board emails not sorted for you: write what jobs you want in "
                                "[[Companies/Personal/Job search]]")


def test_buttons_change_job_hunt_and_write_to_his_note(mod):
    vault = hunt_state(mod)
    import hisho.today
    entries = {"home": {**GMAIL}}
    sec = mod.details(entries, None)[0]
    ids = {i["name"]: i["id"] for i in sec["items"]}
    res = mod.act(entries, type("C", (), {"input": "too far"})(), "home", ids["💼 Help Desk, Acme (Riverton)"], "hide")
    assert res["ok"], res
    res = mod.act(entries, type("C", (), {"input": ""})(), "home",
                  ids["💼 Junior Software Developer, New York Jets (Remote, $85k)"], "applied")
    assert res["ok"], res
    hunt = hisho.today.jobs_path(vault).read_text()
    assert hisho.today.open_jobs(vault) == []
    assert "- [x] Junior Software Developer, New York Jets" in hunt                          # ticked: moves to Applied
    assert "## Closed or not for me\n- 2026-11-20: Help Desk, Acme (Riverton) (not for me: too far)" in hunt
    text = (vault / "Companies/Personal/Job search.md").read_text()
    assert text.startswith(NOTE.rstrip("\n"))                                               # his words untouched
    assert "- 2026-11-20 Applied: Junior Software Developer at New York Jets" in text       # known to the ratings
    assert mod.act(entries, type("C", (), {"input": ""})(), "home", ids["💼 Help Desk, Acme (Riverton)"], "hide")["ok"] is False
    assert mod.details(entries, None)[0]["items"] == []


def test_page_and_card_show_job_hunt_and_the_clean_up_guard_stays(mod):
    hunt_state(mod)
    entries = {"home": {**GMAIL}}
    sec = mod.details(entries, None)[0]
    assert sec["title"] == "Job search" and "Job hunt.md" in sec["facts"][0]
    assert [i["name"] for i in sec["items"]] == ["💼 Junior Software Developer, New York Jets (Remote, $85k)",
                                                 "💼 Help Desk, Acme (Riverton)"]
    first = sec["items"][0]
    assert first["url"] == "https://nyjets.example/careers/42"           # the employer's own opening, from its note
    assert first["facts"][0] == "confirmed on their site, notes and cover letter ready"
    assert [a["id"] for a in first["actions"]] == ["applied", "hide"]
    assert not any("US Navy" in i["name"] or "Easy Co" in i["name"] for i in sec["items"])   # mail listings never shown
    card = mod.summary(entries, type("C", (), {"secret": lambda s, n: "pw"})())["card"]
    assert card["title"] == "Job search"
    assert [(r["label"], r["value"]) for r in card["rows"]][1:] == [
        ("Jobs to apply to", "2"), ("Junior Software Developer, New York Jets (Remote, $85k)", ""),
        ("Help Desk, Acme (Riverton)", "")]
    assert card["rows"][2]["url"] == "https://nyjets.example/careers/42"
    msgs = {m["uid"]: m for m in mod.load_state("home")["messages"]}
    alert = {"group": "Newsletters", "from_addr": "donotreply@match.indeed.com", "subject": "New jobs"}
    assert mod.never_clean(alert, msgs[1], {}) == "has a job that fits you"
    assert mod.never_clean(alert, msgs[3], {}) == "has a job that fits you"     # a maybe too
    assert mod.never_clean(alert, msgs[4], {}) == ""                            # not a fit: may go once a week old


def test_a_poll_reads_job_mail_again_and_rates_it(mod):
    note_file()
    t = (NOW - dt.timedelta(hours=3)).isoformat()
    mod.save_state("home", {"status": "ok", "uidvalidity": "1", "last_uid": 9, "messages": [
        {"uid": 9, "from_name": "Indeed", "from_addr": "donotreply@match.indeed.com", "subject": "Jobs", "label": "Job search",
         "summary": "alert", "pressing": "", "received": t, "tries": 1, "message_id": "<9@x>"}]})
    raw = ("From: Indeed <donotreply@match.indeed.com>\r\nSubject: Jobs\r\nMessage-ID: <9@x>\r\n"
           "Content-Type: text/html; charset=utf-8\r\n\r\n" + ALERT_HTML).encode()

    class Box:
        def __init__(self):
            self.fetched = []

        def login(self, *a): return "OK", [b""]
        def capability(self): return "OK", [b"IMAP4rev1"]
        def list(self, *a): return "OK", [b'(\\HasNoChildren) "/" "INBOX"']
        def select(self, folder, readonly=False): return "OK", [b"1"]
        def response(self, what): return "OK", [b"1"]
        def noop(self): return "OK", [b""]
        def logout(self): return "BYE", [b""]

        def uid(self, cmd, *args):
            if cmd == "SEARCH":
                return "OK", [b"9"]
            self.fetched.append(args[-1])
            if "BODY.PEEK[]" in args[-1]:
                return "OK", [(b"9 (UID 9 BODY[]<0> {%d}" % len(raw), raw), b")"]
            return "OK", [None]

    asked = []

    def ask(prompt):
        if "You help the owner find a job" in prompt:
            asked.append(prompt)
            return json.dumps({"id": 1, "title": "Junior Software Developer", "company": "New York Jets", "fit": "good",
                               "why": "fits", "link": "L1"})
        return ""
    box = Box()
    mod.poll("home", {**GMAIL, "folders": ""}, type("C", (), {"secret": lambda s, n: "pw"})(), now=NOW, ask=ask,
             connect_fn=lambda e, p: box)
    m = {m["uid"]: m for m in mod.load_state("home")["messages"]}[9]
    assert asked and "Junior Software Developer [L1]" in asked[0]
    assert m["jobs"][0]["url"] == "https://www.indeed.com/viewjob?jk=1&from=alert" and m["jobs_for"] == mod_key()


def test_an_unknown_sender_with_several_jobs_is_an_alert_not_a_person(mod):
    note_file()
    m = _rated(1, "Junior System Administrator", "Asm", "good", frm="Job Digest", addr="digest-team@jobsite.example")
    m["from_addr"] = "kim@jobsite.example"
    m["jobs"].append({**m["jobs"][0], "key": key("Help Desk", "Asm"), "title": "Help Desk"})
    mod.save_state("home", {"status": "ok", "uidvalidity": "1", "messages": [m]})
    people, b, _note = mod.job_board({"home": {**GMAIL}}, NOW)
    assert people == [] and len(b["good"]) == 2          # read as an alert's listings, not a person writing
    assert mod.kind({"label": "Job search", "from_addr": "kimble@kimblegroup.com"}) == "jobalert"


def test_an_alert_hisho_archived_is_rated_again_when_the_note_changes(mod):
    held = {"uid": 1, "listing": "x", "links": [], "jobs_for": "old", "gone": NOW.isoformat(), "held_in_hisho": True}
    deleted = {"uid": 2, "listing": "x", "links": [], "jobs_for": "old", "gone": NOW.isoformat()}
    assert [m["uid"] for m in mod.jobs.to_rate([held, deleted], "new")] == [1]


def _tasks_note(vault):
    """Where Hisho keeps the owner's tasks: Tasks.md since Core split Today.md (11-25), Today.md before."""
    return vault / "Tasks.md" if (vault / "Tasks.md").exists() else vault / "Today.md"


def _all_tasks(vault):
    """His tasks, then the jobs to apply to: those live in Job hunt.md since 12-02 (read back with "apply to")."""
    import hisho.today
    jobs = [{**t, "text": hisho.today.JOB_TASK + t["text"]} for t in hisho.today.job_tasks(vault)]
    return hisho.today.tasks(_tasks_note(vault).read_text()) + jobs


def test_ready_jobs_and_people_waiting_go_on_today_once_and_applied_ticks_them(mod, monkeypatch):
    """0.33.0: job alerts are archived once their jobs are kept in Hisho, so the jobs themselves go on Today's task list
    (checked ones, a few a day) and a person writing about a job who waits on a reply goes there at once."""
    board_state(mod)
    import hisho.today
    vault = Path(os.environ["HISHO_ROOT"])
    (vault / "Today.md").write_text(hisho.today.skeleton([]))
    good = key("Junior Software Developer", "New York Jets")
    mod._state_file("job-prep").parent.mkdir(parents=True, exist_ok=True)
    mod._state_file("job-prep").write_text(json.dumps({good: {"verdict": "looks real", "web": "likely real",
                                                               "note": "Companies/Personal/Job applications/New York Jets - Junior Software Developer"}}))
    entries = {"home": {**GMAIL}}
    tz = ZoneInfo("America/Los_Angeles")
    mod.jobs_to_today(entries, NOW, tz)
    mod.jobs_to_today(entries, NOW, tz)                       # each once
    tasks = [t["text"] for t in _all_tasks(vault)]
    assert tasks == [
        "Personal: reply to Pat Recruiter about a job: Interview Tuesday? (email of today; Add-ons > Email)",
        "Personal: apply to Junior Software Developer, New York Jets (Remote, $85k); likely real on their site, notes and "
        "cover letter ready: [[Companies/Personal/Job applications/New York Jets - Junior Software Developer|ready to apply]]"]
    assert mod.act(entries, type("C", (), {"input": ""})(), "home", f"job-{good}", "applied")["ok"]
    after = {t["text"]: t["done"] for t in _all_tasks(vault)}
    assert after[tasks[1]] is True and after[tasks[0]] is False


def test_unchecked_jobs_wait_and_only_a_few_go_on_today_a_day(mod, monkeypatch):
    note_file()
    import hisho.today
    vault = Path(os.environ["HISHO_ROOT"])
    (vault / "Today.md").write_text(hisho.today.skeleton([]))
    msgs = [_rated(i, f"Developer {i}", f"Co {i}", "good") for i in range(1, 9)]
    mod.save_state("home", {"status": "ok", "uidvalidity": "1", "messages": msgs})
    prep = {key(f"Developer {i}", f"Co {i}"): {"note": f"Companies/Personal/Job applications/Co {i}",
                                              "web": "can't tell" if i == 1 else "confirmed" if i == 8 else "likely real"}
            for i in range(1, 9)}
    mod._state_file("job-prep").parent.mkdir(parents=True, exist_ok=True)
    mod._state_file("job-prep").write_text(json.dumps(prep))
    tz = ZoneInfo("America/Los_Angeles")
    mod.jobs_to_today({"home": {**GMAIL}}, NOW, tz)
    tasks = [t["text"] for t in _all_tasks(vault)]
    assert len(tasks) == mod.JOB_TASKS_PER_DAY and "Developer 8" in tasks[0]       # confirmed first
    assert not any("Developer 1," in t for t in tasks)                              # not found on their site: not a task
    mod.jobs_to_today({"home": {**GMAIL}}, NOW + dt.timedelta(hours=1), tz)
    assert len(_all_tasks(vault)) == mod.JOB_TASKS_PER_DAY   # the day's share is used
    mod.jobs_to_today({"home": {**GMAIL}}, NOW + dt.timedelta(days=1), tz)
    assert len(_all_tasks(vault)) == 7              # the rest the next day


def test_the_employers_application_email_ticks_the_apply_task(mod):
    """The owner (2026-12-01): he applies on the employer's site, so Hisho never knew, though their "we got your
    application" email came in. That email now counts as Applied: his Job search note gets the line, the task is ticked."""
    board_state(mod)
    import hisho.today
    vault = Path(os.environ["HISHO_ROOT"])
    (vault / "Today.md").write_text(hisho.today.skeleton([]))
    good = key("Junior Software Developer", "New York Jets")
    mod._state_file("job-prep").parent.mkdir(parents=True, exist_ok=True)
    mod._state_file("job-prep").write_text(json.dumps({good: {"web": "likely real", "note": "Companies/Personal/x"}}))
    entries, tz = {"home": {**GMAIL}}, ZoneInfo("America/Los_Angeles")
    mod.jobs_to_today(entries, NOW, tz)
    assert mod.applied_from_mail(entries, NOW) == []                   # no application email yet
    st = mod.load_state("home")
    st["messages"] += [
        {"uid": 20, "from_name": "LinkedIn Job Alerts", "from_addr": "jobalerts-noreply@linkedin.com", "label": "Job search",
         "subject": "Jets Submitting for a General Internship Application and 1 other job", "summary": "alert",
         "pressing": "", "received": NOW.isoformat()},                  # an alert, not his application
        {"uid": 21, "from_name": "Deena B", "from_addr": "deena@nyjets.com", "label": "Job search",
         "subject": "Your application - Junior Software Developer", "summary": "New York Jets received your application",
         "pressing": "job reply", "received": NOW.isoformat()}]
    mod.save_state("home", st)
    assert mod.applied_from_mail(entries, NOW) == [good]
    assert mod.applied_from_mail(entries, NOW) == []                   # once
    done = {t["text"]: t["done"] for t in _all_tasks(vault)}
    assert [d for t, d in done.items() if "apply to" in t] == [True]
    assert "Applied: Junior Software Developer at New York Jets — their email: Your application" in (
        vault / "Companies/Personal/Job search.md").read_text()


def test_an_application_email_matches_its_company_by_name_or_address(mod):
    m = {"from_name": "Deena Billingsley", "from_addr": "DeenaB@GoCourser.com", "subject": "Your application - IT Support",
         "summary": ""}
    assert mod._applied_to(m, {"title": "IT Support Services I - Help Desk", "company": "Courser"})
    assert not mod._applied_to(m, {"title": "Software Engineer Intern", "company": "Haystack"})
    assert mod._applied_to({"from_name": "Workday", "from_addr": "x@myworkday.com", "subject": "Thanks for applying",
                            "summary": "Honeywell Aerospace received your application"},
                           {"title": "Software AI Intern", "company": "Honeywell Aerospace"})


def test_the_add_on_checks_job_hunts_postings_once_each_morning(mod):
    """The owner (12-03): the email add-on runs the whole job list, the daily "is it still open?" check included."""
    tz, ran = ZoneInfo("America/Los_Angeles"), []
    entries = {"home": {**GMAIL}}
    early = dt.datetime(2026, 11, 20, 13, 0, tzinfo=dt.timezone.utc)          # 5:00 AM PT: not yet
    assert mod.recheck_jobs(entries, early, tz, run=ran.append) is False
    at = early + dt.timedelta(minutes=45)
    assert mod.recheck_jobs(entries, at, tz, run=ran.append) is True
    assert mod.recheck_jobs(entries, at + dt.timedelta(hours=3), tz, run=ran.append) is False   # once a day
    assert mod.recheck_jobs(entries, at + dt.timedelta(days=1), tz, run=ran.append) is True
    assert ran == [Path(os.environ["HISHO_ROOT"])] * 2
    assert mod.recheck_jobs({"biz": {**GMAIL, "company": "Acme", "personal": False}}, at + dt.timedelta(days=2), tz,
                            run=ran.append) is False                       # no personal mailbox: no job list


def test_a_job_sites_notice_about_his_profile_is_no_job(addon):
    """0.42.1, the owner 12-17: LinkedIn's profile views, "hired near you" and salary insights were filed in Jobs."""
    from hisho import addons as _a
    mod = _a.provider(addon)
    for subject in ("Protective Security Officer viewed your profile", "5 people viewed your profile",
                    "Server Specialist: The Doe Run Company hired near you",
                    "Server Specialist insights: $110K/yr+ salary at 12 job openings",
                    "Sam Lee recently posted", "👤 Someone at US Army you may know"):
        assert mod.job_site_notice(subject), subject
    for subject in ("You have 2 new messages", "Your application was viewed by Acme", "Interview invitation",
                    "Flight Software Engineer at Acme and 9 more jobs", "Jane wants to connect"):
        assert not mod.job_site_notice(subject), subject
    got = mod.classify("Personal", [{"uid": 1, "subject": "5 people viewed your profile", "from_addr": "x@linkedin.com",
                                     "received": "2026-12-17T10:00:00+00:00"}],
                       mod._now(), lambda p: '{"id": 1, "label": "Job search", "summary": "Profile views"}', personal=True)
    assert got[1]["label"] == "Newsletter"


def test_linkedins_network_notices_go_even_from_a_kept_sender(addon):
    """0.42.2, the owner 12-27: LinkedIn's notices stayed a week as "job alerts", and its notification senders were on
    the always-keep list; its job alerts and messages are still kept."""
    from hisho import addons as _a
    mod = _a.provider(addon)
    clean = {"keep_senders": ["notifications-noreply@linkedin.com", "jobalerts-noreply@linkedin.com"]}
    note = {"group": "Notifications", "from_addr": "notifications-noreply@linkedin.com",
            "subject": "You appeared in 5 searches this week"}
    assert not mod.job_alert(note) and mod.never_clean(note, None, clean) == ""
    for subject in ("Alex Rivera is popular in your network", "Sam Lee and Pat Kim are open to work",
                    "Alex, 👥 Your turn! Sam Lee solved it"):
        assert mod.job_site_notice(subject), subject
    alert = {"group": "Jobs", "from_addr": "jobalerts-noreply@linkedin.com", "subject": "Crowe is hiring: ML Intern"}
    assert mod.job_alert(alert)                          # a real alert is still an alert (kept a week, jobs in Hisho)
    kept = {"group": "Newsletters", "from_addr": "news@shop.example", "subject": "Hi"}
    assert mod.never_clean(kept, None, {"keep_senders": ["news@shop.example"]}) != ""   # his own keeps still hold


def test_linkedin_messages_sender_keeps_only_messages(addon):
    from hisho import addons as _a
    mod = _a.provider(addon)
    clean = {"keep_senders": ["messages-noreply@linkedin.com"]}
    news = {"group": "Newsletters", "from_addr": "messages-noreply@linkedin.com",
            "subject": "SeaWorld San Diego reinforces rescue readiness amid marine heatwave"}
    msg = {**news, "subject": "Jane Doe sent you a message"}
    assert mod.never_clean(news, None, clean) == "" and mod.never_clean(msg, None, clean) != ""


# ── a job someone he knows sent (0.45.0) ─────────────────────────────────

DAD = "dad@me.com"
LINK = "https://jobs.example.com/job/17372?src=a"


def _sent(mod, **extra):
    m = {**_rated(9, "Field Supervisor", "VCI", "no", frm="Dad", addr=DAD), "label": "Job search", "subject": "Fwd: supervisor job",
         "message_id": "<dad@1>", "links": [LINK + LINK], "listing": "Supervisor, VCI", "pressing": "", **extra}
    m["jobs"][0]["url"] = LINK + LINK
    m["jobs_for"] = mod.jobs.note_key(mod.jobs.read_note(GMAIL))
    return m


def _page(url):
    _page.url = url
    return {"title": "Supervisor", "text": "3-5 years supervising. $75,000."}


VERDICT = json.dumps({"fit": "no", "why": "Needs 3 years supervising crews", "pay": "$75,000", "place": "Vista", "inside": True})


def test_a_job_from_someone_he_knows_alerts_even_when_it_is_no_fit(mod, monkeypatch):
    note_file()
    monkeypatch.setattr(mod, "_kick", lambda *a: None)
    m = _sent(mod)
    mod.check_sent_jobs(GMAIL, [m], NOW, lambda p: VERDICT, _page, {"contacts": [DAD]})
    assert _page.url == LINK   # pasted twice in the email: opened once, whole
    mod.save_state("home", {"status": "ok", "messages": [m]})
    ps = [p for p in mod.summary({"home": GMAIL}, None)["problems"] if p["key"].startswith("sentjob-")]
    assert len(ps) == 1 and ps[0]["title"] == "Dad sent you a job" and not ps[0]["quiet"]
    assert "Not a fit: Needs 3 years supervising crews" in ps[0]["detail"] and "$75,000" in ps[0]["detail"]
    assert "vouch" in ps[0]["detail"] and ps[0]["handle"]["action"] == "reply"
    mod.save_state("home", {"status": "ok", "messages": [{**m, "answered": True}]})
    assert not [p for p in mod.summary({"home": GMAIL}, None)["problems"] if p["key"].startswith("sentjob-")]


def test_only_people_he_knows_and_never_a_job_board(mod):
    note_file()
    stranger, board = _sent(mod), _sent(mod, from_addr="jobalerts-noreply@linkedin.com")
    mod.check_sent_jobs(GMAIL, [stranger, board], NOW, lambda p: VERDICT, _page, {"contacts": ["jobalerts-noreply@linkedin.com"]})
    assert "sent_job" not in stranger and "sent_job" not in board
    mod.check_sent_jobs({**GMAIL, "job_people": f"x@y.z, {DAD.upper()}"}, [stranger], NOW, lambda p: VERDICT, _page)
    assert stranger["sent_job"]["fit"] == "no"


def test_a_failed_check_still_alerts_after_a_few_tries(mod):
    note_file()
    m = _sent(mod)
    for _ in range(mod.SENT_TRIES):
        assert "sent_job" not in m
        mod.check_sent_jobs(GMAIL, [m], NOW, lambda p: "nothing", lambda u: None, {"contacts": [DAD]})
    assert m["sent_job"]["fit"] == "no" and not m["sent_job"]["opened"]
