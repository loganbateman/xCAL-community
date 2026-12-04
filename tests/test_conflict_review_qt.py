from copy import deepcopy
from unittest.mock import Mock

import pytest
from PySide6.QtWidgets import QDialog, QListWidget, QMessageBox, QPlainTextEdit, QPushButton

from database.drive_store import DriveStore
from qt.views.settings_qt import SettingsView
from test_drive_store import Journal
from test_team_onboarding_qt import app


@pytest.fixture
def conflict(tmp_path, monkeypatch):
    app()
    journal = Journal()
    first = DriveStore(tmp_path / "first.sqlite3", journal)
    second = DriveStore(tmp_path / "second.sqlite3", journal)
    third = DriveStore(tmp_path / "third.sqlite3", journal)
    first.table("setups").insert({"id": "setup", "name": "Baseline", "notes": "original"}).execute()
    first.sync()
    second.sync()
    third.sync()
    first.table("setups").update({"notes": "first"}).eq("id", "setup").execute()
    second.table("setups").update({"notes": "second"}).eq("id", "setup").execute()
    first.sync()
    second.sync()
    first.sync()
    monkeypatch.setattr("qt.views.settings_qt.db.get_client", lambda: first)
    monkeypatch.setattr(QMessageBox, "question", Mock(return_value=QMessageBox.Yes))
    warning = Mock()
    monkeypatch.setattr(QMessageBox, "warning", warning)
    window = SettingsView(on_reconnect=Mock())
    yield first, second, third, journal, window, warning
    window.deleteLater()


def test_conflict_resolved_by_sync_while_review_is_open(conflict, monkeypatch):
    first, second, _third, journal, window, warning = conflict

    def review(dialog):
        second.resolve("setups", "setup", {"id": "setup", "notes": "other device decision"})
        second.sync()
        first.sync()
        events = deepcopy(journal.events)
        pending = first.pending_count()
        dialog.findChildren(QPushButton)[0].click()
        assert dialog.result() == QDialog.Accepted
        assert not first.conflicts()
        assert first.pending_count() == pending
        assert journal.events == events
        assert first.table("setups").select().execute().data[0]["notes"] == "other device decision"

    monkeypatch.setattr(QDialog, "exec", review)
    window._review_conflicts()
    warning.assert_called_once()
    assert "already been resolved" in warning.call_args.args[2]
    window._on_reconnect.assert_not_called()


def test_changed_record_refreshes_preview_before_retry(conflict, monkeypatch):
    first, _second, third, _journal, window, warning = conflict

    def review(dialog):
        # An independent field can change while the overlapping notes await review.
        third.table("setups").update({"name": "New team name"}).eq("id", "setup").execute()
        third.sync()
        first.sync()
        pending = first.pending_count()
        dialog.findChildren(QPushButton)[0].click()
        assert first.pending_count() == pending
        assert first.conflicts()
        assert dialog.findChild(QListWidget).count() == 1
        assert "New team name" in dialog.findChild(QPlainTextEdit).toPlainText()
        dialog.findChildren(QPushButton)[0].click()
        assert dialog.result() == QDialog.Accepted
        assert not first.conflicts()
        assert first.table("setups").select().execute().data[0]["name"] == "New team name"

    monkeypatch.setattr(QDialog, "exec", review)
    window._review_conflicts()
    warning.assert_called_once()
    assert "changed" in warning.call_args.args[2]
    window._on_reconnect.assert_called_once()


def test_declining_resolution_preserves_both_edits(conflict, monkeypatch):
    first, _second, _third, _journal, window, warning = conflict
    monkeypatch.setattr(QMessageBox, "question", Mock(return_value=QMessageBox.No))
    before = first.conflicts()
    pending = first.pending_count()

    def review(dialog):
        dialog.findChildren(QPushButton)[0].click()
        assert first.conflicts() == before
        assert first.pending_count() == pending

    monkeypatch.setattr(QDialog, "exec", review)
    window._review_conflicts()
    warning.assert_not_called()
    window._on_reconnect.assert_not_called()
