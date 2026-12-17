"""0.42.0: a pressing email is checked against the mail before it reaches the owner, and at every refresh while it is
open (the owner, 2026-12-17: Corsair's "Your order 2009675115 is on its way" was a "deadline 48h" Needs you item for
days after Corsair said it was delivered). Shipping notices are never deadlines; the review's "doesn't need you", a
later email that settles the same matter, or a passed deadline takes it off.
Run with Hisho's venv at the repository's top: ~/code/hisho/.venv/bin/python -m pytest -q"""
import datetime as dt
import json

import pytest

from hisho import addons

NOW = dt.datetime(2026, 12, 14, 16, 0, tzinfo=dt.timezone.utc)   # 8 AM PST, two hours after "on its way"
GMAIL = {"company": "Personal", "address": "a@gmail.com", "password": "GMAIL_APP_PASSWORD", "imap_host": "imap.gmail.com"}
CTX = type("C", (), {"secret": lambda s, n: "pw"})()
CORSAIR = "weborders@store.corsair.com"


@pytest.fixture
def mod(addon, monkeypatch, tmp_path):
    m = addons.provider(addon)
    monkeypatch.setenv("HISHO_STATE_DIR", str(tmp_path / "state"))
    monkeypatch.setattr(m, "_now", lambda: NOW)
    monkeypatch.setattr(m, "_kick", lambda name, entry, ctx: None)
    monkeypatch.setattr(m, "_tz", lambda: dt.timezone(dt.timedelta(hours=-8), "PST"))
    return m


def at(hours):
    return (NOW + dt.timedelta(hours=hours)).isoformat()


def on_its_way(uid=74, received=at(-2), mid="<way@corsair>"):
    return {"uid": uid, "from_name": "CORSAIR orders", "from_addr": CORSAIR, "message_id": mid,
            "subject": "Your order 2009675115 is on its way", "label": "Deadline", "pressing": "deadline 48h",
            "summary": "Corsair order 2009675115 shipped via FedEx, expected delivery today, 14 December; "
                       "tracking 534321470977.", "received": received}


def titles(mod):
    return [p["title"] for p in mod.summary({"home": GMAIL}, CTX)["problems"] if p["key"].startswith("msg-")]


# ── the labeller ─────────────────────────────────────────────────────────

@pytest.mark.parametrize("subject,body,summary", [
    ("Your order 2009675115 is on its way", "Your order is on its way. Expected delivery: 14 December. Track it with "
     "FedEx 534321470977.", "Corsair order 2009675115 shipped via FedEx, expected delivery today, 14 December."),
    ("Get It Now: Your Order 2009675115 Is Out for Delivery", "Your order is out for delivery today.",
     "Corsair order 2009675115 out for delivery via FedEx, expected today, December 14."),
    ("It's Here: Your Order 2009675115 Has Been Delivered", "Your order has been delivered.",
     "Corsair order 2009675115 delivered via FedEx."),
])
def test_a_shipping_notice_is_never_a_deadline_whatever_the_sort_says(mod, subject, body, summary):
    ask = lambda p: json.dumps({"id": 1, "label": "Deadline", "summary": summary, "pressing": "deadline 48h"})
    got = mod.classify("Personal", [{"uid": 9, "from_addr": CORSAIR, "subject": subject, "body": body,
                                     "received": at(-1)}], NOW, ask, personal=True)
    assert got[9]["pressing"] == "" and got[9]["label"] == "Newsletter"
    assert "2009675115" in got[9]["refs"]   # kept so later mail about the order counts as the same matter


def test_a_delivery_that_needs_him_stays_pressing(mod):
    ask = lambda p: json.dumps({"id": 1, "label": "Deadline", "pressing": "deadline 48h",
                                "summary": "FedEx delivery needs your signature; pick up by Friday or it goes back."})
    got = mod.classify("Personal", [{"uid": 9, "from_addr": "x@fedex.com", "subject": "Delivery attempt",
                                     "body": "b", "received": at(-1)}], NOW, ask, personal=True)
    assert got[9]["pressing"] == "deadline 48h"


def test_the_prompts_say_an_expected_delivery_date_is_not_a_deadline(mod):
    seen = []
    m = [{"uid": 1, "from_addr": "a@b.c", "subject": "s", "body": "b", "received": "r"}]
    mod.classify("Acme", m, NOW, lambda p: seen.append(p) or "")
    mod.classify("Personal", m, NOW, lambda p: seen.append(p) or "", personal=True)
    assert all("expected delivery" in p and "not a deadline" in p for p in seen)
    assert "a delivery to be home for" not in seen[1]


def test_order_and_case_numbers_are_found_and_companies_matched(mod):
    assert mod.matter_refs("Your order 2009675115 is on its way", "tracking 534321470977") == ["2009675115",
                                                                                               "534321470977"]
    assert mod.matter_refs("Invoice #INV-20431 is paid") == ["INV20431"]
    assert mod.matter_refs("Dinner Saturday?") == []
    assert mod.sender_org(CORSAIR) == mod.sender_org("support@corsair.zendesk.com") == {"corsair"}
    assert mod.sender_org("orders@shop.example") == mod.sender_org("help@shop.example") == {"shop"}


# ── the Needs you item ────────────────────────────────────────────────────

def test_a_pressing_email_alerts_while_nothing_says_it_is_over(mod):
    mod.save_state("home", {"status": "ok", "uidvalidity": "1", "messages": [on_its_way()]})
    assert titles(mod) == ["Personal: deadline 48h from CORSAIR orders"]


def test_a_later_delivered_email_about_the_same_order_takes_it_off(mod):
    delivered = {"uid": 75, "from_name": "CORSAIR orders", "from_addr": CORSAIR, "message_id": "<done@corsair>",
                 "subject": "It's Here: Your Order 2009675115 Has Been Delivered", "label": "Newsletter",
                 "pressing": "", "summary": "Corsair order 2009675115 delivered via FedEx; no action needed.",
                 "received": at(-1)}
    out_for = {**delivered, "uid": 76, "message_id": "<out@corsair>", "received": at(-1.5),
               "subject": "Get It Now: Your Order 2009675115 Is Out for Delivery",
               "summary": "Corsair order 2009675115 out for delivery via FedEx, expected today."}
    mod.save_state("home", {"status": "ok", "uidvalidity": "1", "messages": [on_its_way(), out_for]})
    assert titles(mod), "out for delivery doesn't settle it"
    mod.save_state("home", {"status": "ok", "uidvalidity": "1", "messages": [on_its_way(), out_for, delivered]})
    assert titles(mod) == []


def test_the_settling_email_may_sit_in_another_folder_or_come_from_the_companys_help_desk(mod):
    mod.save_state("home", {"status": "ok", "uidvalidity": "1", "folders_found": ["Purchased"],
                            "messages": [on_its_way()]})
    mod.save_state(mod.stream_name("home", "Purchased"), {"status": "ok", "uidvalidity": "2", "messages": [
        {"uid": 3, "from_name": "Corsair Support", "from_addr": "support@corsair.zendesk.com", "message_id": "<z@x>",
         "subject": "Corsair RE: RAM Request #2009675115", "summary": "Replacement RAM delivered; no action needed.",
         "label": "Newsletter", "pressing": "", "received": at(-1)}]})
    assert titles(mod) == []


def test_another_company_or_another_order_settles_nothing(mod):
    other = {"from_name": "Newegg", "from_addr": "orders@newegg.com", "message_id": "<n@x>", "label": "Newsletter",
             "pressing": "", "summary": "Order 2009675115 delivered.", "received": at(-1), "uid": 80,
             "subject": "Delivered"}
    other_order = {**other, "uid": 81, "message_id": "<o@x>", "from_addr": CORSAIR,
                   "subject": "Your order 2009999999 has been delivered", "summary": "Order 2009999999 delivered."}
    mod.save_state("home", {"status": "ok", "uidvalidity": "1", "messages": [on_its_way(), other, other_order]})
    assert titles(mod) == ["Personal: deadline 48h from CORSAIR orders"]


def test_the_reviews_doesnt_need_you_takes_it_off_also_for_its_copy_in_another_folder(mod):
    # the alert came from a Gmail label's copy; the inbox copy (other uid, same Message-ID) was reviewed
    mod.save_state("home", {"status": "ok", "uidvalidity": "1", "folders_found": ["Purchased"], "messages": [],
                            "review": {"validity": "1", "seen": {"90545": {
                                "uid": 90545, "message_id": "<way@corsair>", "needs": False, "how": "review"}}}})
    mod.save_state(mod.stream_name("home", "Purchased"), {"status": "ok", "uidvalidity": "2",
                                                          "messages": [on_its_way()]})
    assert titles(mod) == []


def test_the_labellers_own_guess_in_the_review_is_not_a_verdict(mod):
    mod.save_state("home", {"status": "ok", "uidvalidity": "1", "messages": [on_its_way()], "review": {
        "validity": "1", "seen": {"74": {"uid": 74, "message_id": "<way@corsair>", "needs": False, "how": "label"}}}})
    assert titles(mod) == ["Personal: deadline 48h from CORSAIR orders"]


def test_a_deadline_leaves_once_its_moment_has_passed(mod, monkeypatch):
    renew = {"uid": 5, "from_name": "Host", "from_addr": "no-reply@host.example", "message_id": "<h@x>",
             "subject": "Renew your plan by tomorrow", "label": "Deadline", "pressing": "deadline 48h",
             "summary": "Renew the hosting plan by tomorrow.", "received": at(-2)}
    mod.save_state("home", {"status": "ok", "uidvalidity": "1", "messages": [renew]})
    assert titles(mod)
    monkeypatch.setattr(mod, "_now", lambda: NOW + dt.timedelta(hours=45))   # 47 hours after it came
    assert titles(mod)
    monkeypatch.setattr(mod, "_now", lambda: NOW + dt.timedelta(hours=47))
    assert titles(mod) == []
    # a due date the review read that has passed: off the same day, before the 48 hours are up
    mod.save_state("home", {"status": "ok", "uidvalidity": "1", "messages": [renew], "review": {
        "validity": "1", "seen": {"5": {"uid": 5, "message_id": "<h@x>", "needs": True, "how": "review",
                                        "by": "2026-12-14"}}}})
    monkeypatch.setattr(mod, "_now", lambda: NOW + dt.timedelta(hours=26))   # Dec 15, 10 AM PST
    assert titles(mod) == []


def test_a_payment_notice_is_not_timed_out_but_is_settled_by_a_payment_received(mod):
    bill = {"uid": 5, "from_name": "Power Co", "from_addr": "billing@powerco.example", "message_id": "<b@x>",
            "subject": "Payment failed for invoice 88123456", "label": "Bill or invoice", "pressing": "payment notice",
            "summary": "Payment for invoice 88123456 failed; pay now.", "received": at(-60)}
    mod.save_state("home", {"status": "ok", "uidvalidity": "1", "messages": [bill]})
    assert titles(mod) == ["Personal: payment notice from Power Co"]
    paid = {**bill, "uid": 6, "message_id": "<p@x>", "pressing": "", "subject": "Thank you for your payment",
            "summary": "Payment received for invoice 88123456; no action needed.", "received": at(-1)}
    mod.save_state("home", {"status": "ok", "uidvalidity": "1", "messages": [bill, paid]})
    assert titles(mod) == []


# ── the Today list ────────────────────────────────────────────────────────

def test_open_items_group_one_order_and_drop_what_was_settled(mod):
    seen = {
        "1": {"uid": 1, "from": "Corsair Support", "from_addr": "support@corsair.zendesk.com", "how": "review",
              "subject": "Corsair RE: the Dominator ram just stopped working", "needs": True, "do": "Do",
              "what": "Ship all Dominator RAM modules back to Corsair", "received": at(-600), "message_id": "<1@x>"},
        "2": {"uid": 2, "from": "Shop", "from_addr": "orders@shop.example", "how": "review", "needs": True,
              "do": "Do", "subject": "Order 55512345 shipped", "what": "Confirm address for order 55512345",
              "received": at(-5), "message_id": "<2@x>"},
        "3": {"uid": 3, "from": "Shop", "from_addr": "help@shop.example", "how": "review", "needs": True, "do": "Reply",
              "subject": "Question about your order", "what": "Answer the shop's question on order 55512345",
              "received": at(-4), "message_id": "<3@x>"},
    }
    later = {"uid": 4, "from_name": "Corsair Support Team", "from_addr": "support@corsair.zendesk.com",
             "subject": "Corsair RE: the Dominator ram just stopped working", "label": "Newsletter", "pressing": "",
             "summary": "Replacement Dominator RAM delivered; contact Help Center if anything's wrong.",
             "received": at(-2), "message_id": "<4@x>"}
    mod.save_state("home", {"status": "ok", "uidvalidity": "1", "messages": [later], "review": {
        "validity": "1", "present": [1, 2, 3, 4], "seen": seen}})
    items = mod.open_items("home", GMAIL)
    assert [(v["uid"], v["also"]) for v in items] == [(3, ["2"])]
