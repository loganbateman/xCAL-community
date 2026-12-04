from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from qt.main_window import MainWindow


@pytest.mark.parametrize('offline', [False, True])
def test_connection_result_from_previous_network_is_discarded(monkeypatch, offline):
    monkeypatch.setattr('qt.main_window.config.RECOVERY_MODE', False)
    callbacks = {}
    monkeypatch.setattr('qt.main_window.run_async',
                        lambda parent, work, **kwargs: callbacks.update(kwargs))
    timer = Mock()
    monkeypatch.setattr('qt.main_window.QTimer.singleShot', timer)
    window = SimpleNamespace(_closing=False, _connecting=False,
                             _network_offline=False, _connection_generation=1,
                             _connect=Mock(), _cloud_connected=False)
    MainWindow._connect(window)
    window._connection_generation = 2
    window._network_offline = offline
    callbacks['on_done']((True, True))
    assert not window._connecting
    assert not window._cloud_connected
    if offline:
        timer.assert_not_called()
    else:
        timer.assert_called_once_with(0, window._connect)
