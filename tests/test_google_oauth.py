from threading import Thread
from types import SimpleNamespace
from unittest.mock import Mock
from urllib.request import urlopen

import pytest

from utils.google_oauth import browser_login


def test_browser_callback_checks_state_and_exchanges_code(monkeypatch):
    flow = SimpleNamespace(authorization_url=Mock(return_value=("https://example.invalid", "test-state")),
                           fetch_token=Mock(), credentials=object())
    threads, statuses = [], []

    def open_browser(*_args, **_kwargs):
        def callback():
            from urllib.error import HTTPError
            try:
                urlopen(flow.redirect_uri + "?state=wrong&code=synthetic", timeout=3)
            except HTTPError as exc:
                statuses.append(exc.code)
            with urlopen(flow.redirect_uri + "?state=test-state&code=synthetic", timeout=3) as result:
                statuses.append(result.status)
        thread = Thread(target=callback)
        threads.append(thread)
        thread.start()
        return True

    monkeypatch.setattr("utils.google_oauth.webbrowser.open", open_browser)
    assert browser_login(flow, lambda: None, timeout_seconds=5) is flow.credentials
    for thread in threads:
        thread.join(5)
        assert not thread.is_alive()
    assert statuses == [400, 200]
    flow.authorization_url.assert_called_once_with(prompt="select_account")
    assert flow.fetch_token.call_args.kwargs["authorization_response"].startswith("https://127.0.0.1:")
    assert flow.fetch_token.call_args.kwargs["timeout"] == 30


def test_abandoned_browser_times_out_without_saving_credentials(monkeypatch):
    flow = Mock()
    flow.authorization_url.return_value = ("https://example.invalid", "test-state")
    monkeypatch.setattr("utils.google_oauth.webbrowser.open", lambda *_args, **_kwargs: True)
    with pytest.raises(TimeoutError, match="timed out"):
        browser_login(flow, lambda: None, timeout_seconds=0)
    flow.fetch_token.assert_not_called()


def test_cancel_closes_listener_without_exchanging_code(monkeypatch):
    flow = Mock()
    flow.authorization_url.return_value = ("https://example.invalid", "test-state")
    monkeypatch.setattr("utils.google_oauth.webbrowser.open", lambda *_args, **_kwargs: True)
    checks = Mock(side_effect=[None, InterruptedError("cancelled")])
    with pytest.raises(InterruptedError, match="cancelled"):
        browser_login(flow, checks)
    flow.fetch_token.assert_not_called()


def test_missing_default_browser_is_actionable(monkeypatch):
    flow = Mock()
    flow.authorization_url.return_value = ("https://example.invalid", "test-state")
    monkeypatch.setattr("utils.google_oauth.webbrowser.open", lambda *_args, **_kwargs: False)
    with pytest.raises(OSError, match="default browser"):
        browser_login(flow, lambda: None)
    flow.fetch_token.assert_not_called()
