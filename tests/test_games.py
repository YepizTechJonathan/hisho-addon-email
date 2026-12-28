"""0.40.0: game news he wants to hear about. A live event, a limited-time thing in a game, a release date or an
alpha, beta or playtest goes on Game events.md (with its dates) before the email may be trashed; the daily brief
shows it; ticking it, or telling Hisho (track_game), puts it on the calendar and in Tasks. Sales and wishlist mail
still go. Run with Hisho's venv at the repository's top: ~/code/hisho/.venv/bin/python -m pytest -q"""
import datetime as dt
import json
import os
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from hisho import addons

NOW = dt.datetime(2026, 12, 9, 18, 10, tzinfo=dt.timezone.utc)   # 10:10 AM Pacific
TZ = ZoneInfo("America/Los_Angeles")
GMAIL = {"company": "Personal", "address": "a@gmail.com", "password": "GMAIL_APP_PASSWORD", "imap_host": "imap.gmail.com",
         "interests": "video games I play"}
GAMES = ["video games I play"]
DUNE = {"uid": 11, "message_id": "<11@dune>", "from_name": "Dune Awakening", "from_addr": "news@duneawakening.com",
        "subject": "The Water Crisis Event is live!", "label": "Newsletter",
        "summary": "Dune Awakening's Water Crisis in-game event is live with new rewards.",
        "body": "\u200c " * 300 + "The Water Crisis has begun on Arrakis. Until December 16, harvest water for exclusive rewards.",
        "received": "2026-12-09T18:02:00+00:00"}
STEAM = {"uid": 12, "message_id": "<12@steam>", "from_name": "Steam", "from_addr": "noreply@steampowered.com",
         "subject": "Resident Evil Requiem from your Steam wishlist is now on sale!", "label": "Newsletter",
         "summary": "Steam wishlist sale: Resident Evil Requiem.", "received": "2026-12-09T18:03:00+00:00"}
PIZZA = {"uid": 13, "message_id": "<13@pizza>", "from_name": "Pizza Place", "from_addr": "hi@pizza.example",
         "subject": "Two for Tuesday", "label": "Newsletter", "summary": "Two pizzas for one price.",
         "received": "2026-12-09T18:04:00+00:00"}
WATER = {"id": 1, "kind": "live_event", "game": "Dune Awakening", "what": "Water Crisis event", "start": "2026-12-09",
         "end": "2026-12-16", "details": "Harvest water on Arrakis for exclusive rewards."}


@pytest.fixture
def mod(addon, monkeypatch, tmp_path):
    m = addons.provider(addon)
    monkeypatch.setenv("HISHO_STATE_DIR", str(tmp_path / "state"))
    monkeypatch.setattr(m, "_now", lambda: NOW)
    monkeypatch.setattr(m, "_tz", lambda: TZ)
    return m


def answers(*rows):
    asked = []

    def ask(prompt):
        asked.append(prompt)
        return "\n".join(json.dumps(r) for r in rows)
    ask.asked = asked
    return ask


class Cal:
    def __init__(self):
        self.made = []

    def create_event(self, root, data):
        self.made.append(data)
        return {"id": "x"}


def note() -> str:
    return (Path(os.environ["HISHO_ROOT"]) / "Worth knowing.md").read_text()


def test_a_live_event_is_kept_with_its_dates_and_sales_are_not(mod):
    ask = answers(WATER, {"id": 2, "kind": "none"}, {"id": 3, "kind": "none"})
    state = mod.games.track([DUNE, STEAM, PIZZA], {}, NOW, TZ, ask, interests=GAMES)
    assert "Steam" in ask.asked[0] and "Pizza" in ask.asked[0]   # 0.44.0: every bulk email, for new topics too
    assert "Until December 16" in ask.asked[0]                        # the email's own text is read, for the dates
    text = note()
    assert "## Coming up and live" in text
    assert "**Dune Awakening** · Live event: Water Crisis event · Dec 9 → Dec 16" in text
    assert "Resident Evil" not in text
    assert set(state["seen"]) == {"<11@dune>", "<12@steam>", "<13@pizza>"}
    again = answers()
    mod.games.track([DUNE, STEAM], state, NOW, TZ, again, interests=GAMES)
    assert again.asked == []


def test_a_game_email_waits_for_its_read_before_the_assistant_trashes_it(mod):
    c = {"group": "Newsletters", "from_addr": DUNE["from_addr"], "subject": DUNE["subject"],
         "received": DUNE["received"], "message_id": DUNE["message_id"]}
    clean = {"cats": {"11": c}, "present": [11], "game_wait": mod.games.waiting([DUNE], {}, NOW, GAMES)}
    assert clean["game_wait"] == [11]
    assert mod.assist_plan(GMAIL | {"assistant": True}, clean, [], NOW, []) == []
    state = mod.games.track([DUNE], {}, NOW, TZ, answers(WATER), interests=GAMES)
    clean["game_wait"] = mod.games.waiting([DUNE], state, NOW, GAMES)
    assert mod.assist_plan(GMAIL | {"assistant": True}, clean, [], NOW, [])[0][0] == "trash"   # read: it may go
    late = NOW + dt.timedelta(hours=3)                                # Claude away for hours: it isn't held forever
    assert mod.games.waiting([DUNE], {}, late, GAMES) == []


def test_the_daily_brief_shows_it_and_not_todays_note(mod):
    mod.games.track([DUNE], {}, NOW, TZ, answers(WATER), interests=GAMES)
    mod.save_state("home", {"status": "ok", "messages": []})
    got = mod.morning({"home": {**GMAIL}}, None)
    assert got["title"] == "Email" and not any("Water Crisis" in line for line in got["lines"])
    (games,) = got["more"]
    assert games["title"] == "📌 Worth knowing"
    assert games["lines"][0].startswith("- 🆕 **Dune Awakening**: Water Crisis event (live event, live now, until Dec 16)")
    assert "Tick it in [[Worth knowing]]" in games["lines"][-1]


def test_ticking_it_puts_it_on_the_calendar_and_in_tasks(mod):
    mod.games.track([DUNE], {}, NOW, TZ, answers(WATER), interests=GAMES)
    path = Path(os.environ["HISHO_ROOT"]) / "Worth knowing.md"
    path.write_text(path.read_text().replace("- [ ] **Dune", "- [x] **Dune"))
    cal, tasks = Cal(), []
    did = mod.games.sweep(NOW, TZ, cal, lambda root, text: tasks.append(text))
    assert [e["key"] for e in did] and cal.made[0]["title"] == "🎮 Dune Awakening: Water Crisis event"
    assert cal.made[0]["start"] == "2026-12-09" and cal.made[0]["end"] == "2026-12-17" and cal.made[0]["all_day"]
    assert tasks == ["Personal: 🎮 play Dune Awakening: Water Crisis event (live now, until Dec 16); see [[Worth knowing]]"]
    text = note()
    assert text.index("## Tracking") < text.index("**Dune Awakening**") < text.index("## Over")
    assert "✅ on your calendar and in Tasks" in text
    mod.games.sweep(NOW, TZ, cal, lambda root, text: tasks.append(text))
    assert len(cal.made) == 1 and len(tasks) == 1                     # once
    later = NOW + dt.timedelta(days=9)                                # it ended Dec 16
    mod.games.sweep(later, TZ, cal, lambda root, text: tasks.append(text))
    assert note().index("## Over") < note().index("**Dune Awakening**")


def test_telling_hisho_tracks_it(mod, monkeypatch):
    mod.games.track([DUNE], {}, NOW, TZ, answers(WATER), interests=GAMES)
    cal, tasks = Cal(), []
    monkeypatch.setattr("hisho.calendars.create_event", cal.create_event)
    monkeypatch.setattr("hisho.today.add_task", lambda root, text: tasks.append(text))
    res = mod.tool_track_event({}, None, {"words": "track the water crisis event"})
    assert res == {"ok": True, "message": "Dune Awakening: Water Crisis event (live now, until Dec 16) is on your "
                                          "calendar and in Tasks."}
    assert len(cal.made) == 1 and len(tasks) == 1
    assert mod.tool_track_event({}, None, {"words": "water crisis"})["message"].endswith("already on your calendar and in Tasks.")
    assert mod.tool_track_event({}, None, {"words": "elden ring"})["ok"] is False


def test_no_interests_means_nothing_is_read_and_nothing_held(mod):
    ask = answers(WATER)
    assert mod.games.track([DUNE], {}, NOW, TZ, ask) == {"seen": []} and ask.asked == []
    assert mod.games.waiting([DUNE], {}, NOW) == []


def test_any_interest_reads_all_bulk_mail_with_his_words(mod):
    show = {**PIZZA, "uid": 14, "message_id": "<14@tix>", "from_name": "Pechanga Arena",
            "subject": "Tickets on sale Friday", "summary": "Presale for a December 20 concert."}
    ask = answers({"id": 1, "kind": "none"},
                  {"id": 2, "kind": "limited_time", "topic": "Concert at Pechanga Arena", "what": "Ticket presale",
                   "start": "2026-12-12", "end": "", "details": "Presale Friday for the Dec 20 show."})
    mod.games.track([PIZZA, show], {}, NOW, TZ, ask, interests=["concerts near Temecula"])
    assert "concerts near Temecula" in ask.asked[0] and "Pizza" in ask.asked[0]   # not games only: all bulk mail
    assert "**Concert at Pechanga Arena** · Limited time: Ticket presale · Dec 12" in note()


def test_the_old_game_events_note_moves_to_worth_knowing(mod):
    root = Path(os.environ["HISHO_ROOT"])
    (root / "Game events.md").write_text("# Game events\n\n## Coming up and live\n")
    assert mod.games.note_path() == root / "Worth knowing.md"
    assert note().startswith("# Worth knowing\n") and not (root / "Game events.md").exists()


def test_tell_only_never_makes_a_card_or_moves_mail(mod):
    assert mod.handling({**GMAIL}) == "ask" and mod.handling({**GMAIL, "assistant": True}) == "act"
    tell = {**GMAIL, "assistant": True, "handling": "tell"}
    assert mod.handling(tell) == "tell" and not mod.assistant_on(tell)


CONCERT = {**PIZZA, "uid": 21, "message_id": "<21@arena>", "from_name": "Pechanga Arena",
           "subject": "Presale Friday", "summary": "Ticket presale for a December 20 concert."}
NEW_TOPIC = {"id": 1, "kind": "limited_time", "topic": "Pechanga Arena concert", "what": "Ticket presale",
             "start": "2026-12-12", "end": "", "details": "Presale Friday.", "new_topic": "Concerts"}


def test_a_new_topic_is_asked_about_not_listed(mod):
    ask = answers(NEW_TOPIC)
    mod.games.track([CONCERT], {}, NOW, TZ, ask, interests=GAMES)
    t = mod.games.topics()
    assert [x["topic"] for x in t["ask"]] == ["Concerts"] and mod.games.read() == []
    lines = mod.games.brief_lines(NOW, TZ)
    assert lines[0].startswith("- ❓ New topic: **Concerts**, e.g. Pechanga Arena concert: Ticket presale")
    text = note()
    assert text.index("## New topics") < text.index("## Coming up and live")


def test_ticking_a_topic_makes_it_his_and_its_example_shows(mod):
    mod.games.track([CONCERT], {}, NOW, TZ, answers(NEW_TOPIC), interests=GAMES)
    path = Path(os.environ["HISHO_ROOT"]) / "Worth knowing.md"
    path.write_text(path.read_text().replace("- [ ] **Concerts**", "- [x] **Concerts**"))
    mod.games.sort_topics(NOW, TZ)
    t = mod.games.topics()
    assert [x["topic"] for x in t["want"]] == ["Concerts"] and not t["ask"]
    assert [e["game"] for e in mod.games.read()] == ["Pechanga Arena concert"]
    ask = answers()
    mod.games.track([], {}, NOW, TZ, ask, interests=GAMES)
    later = {**CONCERT, "uid": 22, "message_id": "<22@arena>"}
    ask = answers({"id": 1, "kind": "none"})
    mod.games.track([later], {}, NOW, TZ, ask, interests=GAMES)
    assert "Concerts" in ask.asked[0].split("Topics he said")[0]      # now one of his interests


def test_a_no_or_a_week_of_silence_means_not_for_me(mod):
    mod.games.track([CONCERT], {}, NOW, TZ, answers(NEW_TOPIC), interests=GAMES)
    mod.games.sort_topics(NOW + dt.timedelta(days=8), TZ)
    assert [x["topic"] for x in mod.games.topics()["no"]] == ["Concerts"]
    ask = answers(NEW_TOPIC)
    mod.games.track([{**CONCERT, "message_id": "<23@arena>"}], {}, NOW, TZ, ask, interests=GAMES)
    assert "Topics he said he doesn't want: Concerts" in ask.asked[0]
    assert not mod.games.topics()["ask"]                              # never asked again
    res = mod.tool_interest({}, None, {"topic": "concerts", "want": True})
    assert res["ok"] and "Concerts" in res["message"] and [x["topic"] for x in mod.games.topics()["want"]] == ["Concerts"]
    assert mod.tool_interest({}, None, {"topic": "Fashion", "want": False})["message"] == "Got it: no more news about Fashion."
