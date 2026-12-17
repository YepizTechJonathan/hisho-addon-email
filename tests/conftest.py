import pytest

from hisho import addons

pytest_plugins = ["hisho.addon_testing"]  # fleet, addon, ctx_for, client fixtures (see hisho/addon_testing.py)


@pytest.fixture(autouse=True)
def _no_stray_polls(addon, monkeypatch, tmp_path):
    """Every test: its own state folder, no background poll, no real mail server (a test sets its own where it
    needs one). summary() starts a poll thread for a mailbox that is due; it outlived its test and saved its
    mailbox into the next test's state folder (Kihon 2026-12-17: "1 failed, 182 passed", now and then)."""
    mod = addons.provider(addon)
    monkeypatch.setenv("HISHO_STATE_DIR", str(tmp_path / "state"))
    monkeypatch.setattr(mod, "_kick", lambda *a, **k: None)
    monkeypatch.setattr(mod, "imap_connect", lambda e, p: pytest.fail("a test tried to reach a real mail server"))
