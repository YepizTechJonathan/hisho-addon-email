"""0.39.0: things the owner bought that are still on the way. A preorder's order emails put it on Purchases.md, the
seller's later mail is written on its line and never trashed, and the page, the overview card and Emails.md show the
same note. Run with Hisho's venv at the repository's top: ~/code/hisho/.venv/bin/python -m pytest -q"""
import datetime as dt
import json
import os
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from hisho import addons

NOW = dt.datetime(2026, 12, 3, 16, 0, tzinfo=dt.timezone.utc)
TZ = ZoneInfo("America/Los_Angeles")
GMAIL = {"company": "Personal", "address": "a@gmail.com", "password": "GMAIL_APP_PASSWORD", "imap_host": "imap.gmail.com"}
ORDER = {"uid": 1, "message_id": "<1@pay>", "from_name": "PayPro Global", "from_addr": "sales@payproglobal.com",
         "subject": "Your Fragmentary Order: Prime Batch Founder Package order is complete (#45170898)",
         "summary": "Order complete: Fragmentary Order Prime Batch Founder Package, $79.99; no action needed.",
         "label": "Bill or invoice", "received": "2026-11-14T04:04:40+00:00"}
ACCESS = {"uid": 2, "message_id": "<2@cor3>", "from_name": "COR3.GG", "from_addr": "no-reply@cor3.gg",
          "subject": "Prime Batch access activated", "label": "Newsletter",
          "summary": "COR3 confirms Prime Batch closed-test access is active; sessions emailed later.",
          "received": "2026-11-14T04:04:40+00:00"}
WELCOME = {"uid": 3, "message_id": "<3@cor3>", "from_name": "COR3", "from_addr": "corie@email.cor3.gg",
           "subject": "Welcome to the Founder community", "label": "Newsletter",
           "summary": "COR3 welcomes Founders to closed community portal with dev updates, playtest news.",
           "received": "2026-12-03T15:01:12+00:00"}
PIZZA = {"uid": 4, "message_id": "<4@pizza>", "from_name": "Pizza Place", "from_addr": "orders@pizza.example",
         "subject": "Your order is ready", "summary": "Pickup order ready.", "label": "Newsletter",
         "received": "2026-12-03T15:00:00+00:00"}


@pytest.fixture
def mod(addon, monkeypatch, tmp_path):
    m = addons.provider(addon)
    monkeypatch.setenv("HISHO_STATE_DIR", str(tmp_path / "state"))
    monkeypatch.setattr(m, "_now", lambda: NOW)
    monkeypatch.setattr(m, "_tz", lambda: TZ)
    return m


def answers(*rows):
    """A Claude stand-in that answers the given rows, whatever it is asked; it records each prompt."""
    asked = []

    def ask(prompt):
        asked.append(prompt)
        return "\n".join(json.dumps(r) for r in rows)
    ask.asked = asked
    return ask


def note() -> str:
    return (Path(os.environ["HISHO_ROOT"]) / "Purchases.md").read_text()


def first_order(mod):
    ask = answers({"id": 1, "kind": "new", "item": "Fragmentary Order: Prime Batch Founder Package",
                   "store": "COR3 (Rant Gaming Studio)", "price": "79.99 USD", "ordered": "2026-11-13",
                   "status": "In development; closed test access", "seller": "cor3.gg", "latest": "Order complete"},
                  {"id": 2, "kind": "update", "key": "", "latest": "Closed-test access active; sessions emailed later"})
    state, todos = mod.bought.track([ORDER, ACCESS], {}, {}, NOW, TZ, ask)
    return state, todos, ask


def test_a_preorder_goes_on_the_list_and_its_studio_mail_is_written_on_its_line(mod):
    state, todos, ask = first_order(mod)
    text = note()
    assert "## On the way" in text and "**Fragmentary Order: Prime Batch Founder Package**" in text
    assert "79.99 USD" in text and "ordered 2026-11-13" in text
    assert "Closed-test access active" in text            # the second email, from cor3.gg, is an update of the same line
    (p,) = mod.bought.waiting()
    assert p["domains"] == ["cor3.gg"]                    # the reseller's address is never the seller's
    assert set(state["seen"]) == {"<1@pay>", "<2@cor3>"} and not todos
    # read once: the same emails are not asked again
    again = answers()
    mod.bought.track([ORDER, ACCESS], {}, state, NOW, TZ, again)
    assert again.asked == []


def test_the_sellers_later_mail_is_never_trashed_and_is_filed_with_the_receipts(mod):
    first_order(mod)
    c = {"group": "Newsletters", "from_addr": "corie@email.cor3.gg", "subject": "Welcome to the Founder community",
         "received": "2026-12-03T14:00:00+00:00", "message_id": "<3@cor3>"}
    assert "Fragmentary Order" in mod.never_clean(c, None, {})
    clean = {"cats": {"3": c}, "present": [3]}
    plan = mod.assist_plan({**GMAIL, "assistant": True, "purchases_folder": "Purchased/Reciepts"}, clean, [], NOW, [])
    assert plan == [("file", "Purchased/Reciepts", [plan[0][2][0]])] and plan[0][2][0]["group"] == "Purchase update"
    other = {**c, "from_addr": "deals@shop.example"}       # anyone else's newsletter still goes
    assert mod.assist_plan(GMAIL | {"assistant": True}, {"cats": {"3": other}, "present": [3]}, [], NOW, [])[0][0] == "trash"


def test_a_ticked_purchase_is_over(mod):
    first_order(mod)
    path = Path(os.environ["HISHO_ROOT"]) / "Purchases.md"
    path.write_text(path.read_text().replace("- [ ] **Fragmentary", "- [x] **Fragmentary"))
    assert mod.bought.waiting() == [] and mod.bought.bought_from("corie@email.cor3.gg") is None
    state, _ = mod.bought.track([WELCOME], {}, {}, NOW, TZ, answers({"id": 1, "kind": "update", "key": "x"}))
    assert "Welcome" not in note()                         # nothing on the way to update


def test_things_already_over_stay_off_and_a_todo_goes_on_today(mod, monkeypatch):
    mod.bought.track([PIZZA], {}, {}, NOW, TZ, answers({"id": 1, "kind": "none"}))
    assert not (Path(os.environ["HISHO_ROOT"]) / "Purchases.md").exists()
    first_order(mod)
    added = []
    monkeypatch.setattr("hisho.today.add_task", lambda root, text: added.append(text))
    st = {"messages": [WELCOME]}
    mod.track_purchases(GMAIL, st, {}, [WELCOME], NOW, answers(
        {"id": 1, "kind": "update", "key": mod.bought.waiting()[0]["key"],
         "latest": "Founder community portal open; first closed test Dec 12, pick a slot by Dec 10",
         "todo": "Pick a Fragmentary Order test slot by Dec 10"}))
    assert "first closed test Dec 12" in note()
    assert added == ["Pick a Fragmentary Order test slot by Dec 10 (Fragmentary Order: Prime Batch Founder Package: "
                     "COR3 email of 2026-12-03, Personal mailbox; see [[Purchases]])"]
    assert st["purchases"]["updates"][-1]["subject"] == "Welcome to the Founder community"


def test_every_screen_shows_the_note(mod):
    first_order(mod)
    st = {"status": "ok", "messages": [], "purchases": {"seen": [], "updates": [
        {"key": mod.bought.waiting()[0]["key"], "item": "x", "latest": "Founder community open",
         "at": "2026-12-03T15:01:12+00:00", "from": "COR3", "subject": "Welcome to the Founder community"}]}}
    mod.save_state("home", st)
    entries = {"home": {**GMAIL}}
    lines = mod.morning(entries, None)["lines"]
    assert lines[0] == "- **🛍️ Things you bought, on the way** ([[Purchases]]: 1)"
    assert lines[1].startswith("    - 🆕 Fragmentary Order: Prime Batch Founder Package: In development")
    sec = next(s for s in mod.details(entries, None) if s["title"] == "Things you bought")
    assert sec["items"][0]["state"] == "warn" and "Purchases.md" in sec["facts"][0]
    card = mod.with_purchases(None, entries, NOW)
    assert card["title"] == "Things you bought"
    assert card["rows"][0]["label"] == "Things you bought, on the way" and card["rows"][0]["value"] == "1"
    assert card["rows"][1]["label"] == "🆕 Fragmentary Order: Prime Batch Founder Package" and card["rows"][1]["indent"]
    both = mod.with_purchases({"title": "Job search", "rows": [{"label": "Jobs to apply to"}]}, entries, NOW)
    assert both["title"] == "Job search and purchases" and len(both["rows"]) == 3
    house = mod.with_purchases(None, entries, NOW, house=True)
    assert house["rows"][1]["detail"] == "In development; closed test access"      # no price, no email text
    out = mod.summary(entries, type("C", (), {"secret": lambda s, n: "pw"})())
    assert out["ha_card"]["rows"][1]["detail"] == house["rows"][1]["detail"] and "79.99" in out["card"]["rows"][1]["detail"]


def test_an_email_that_ends_it_moves_it_under_arrived(mod):
    first_order(mod)
    key = mod.bought.waiting()[0]["key"]
    mod.bought.track([WELCOME], {}, {}, NOW, TZ, answers({"id": 1, "kind": "update", "key": key, "status": "Arrived",
                                                          "latest": "2026-12-03: delivered"}))
    assert mod.bought.waiting() == []
    done = note().split("## Arrived or done")[1]
    assert done.startswith("\n- [x] **Fragmentary Order") and "Latest (Dec 3): delivered" in done


def test_the_card_keeps_to_twelve_rows_jobs_make_room(mod):
    first_order(mod)
    jobs = {"title": "Job search", "rows": [{"label": "Jobs to apply to"}] + [{"label": f"job {i}", "indent": True}
                                                                             for i in range(11)]}
    card = mod.with_purchases(jobs, {"home": {**GMAIL}}, NOW)
    assert len(card["rows"]) == 12 and card["rows"][-2]["label"] == "Things you bought, on the way"
    assert card["rows"][-1]["label"].endswith("Fragmentary Order: Prime Batch Founder Package")
