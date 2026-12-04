"""Shared test import path for source-layout packages."""
import sys
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest


# Set isolation before test collection imports config and its module-level paths.
# Mocked APIs alone do not prevent constructors from writing caches/settings.
_TEST_WORKSPACE = TemporaryDirectory(prefix="xcal-community-pytest-", ignore_cleanup_errors=True)
_ORIGINAL_ENV = {key: os.environ.get(key) for key in
                 ("XCAL_DATA_DIR", "GOOGLE_DRIVE_FOLDER_ID", "XCAL_RECOVERY_MODE")}
os.environ["XCAL_DATA_DIR"] = _TEST_WORKSPACE.name
os.environ["GOOGLE_DRIVE_FOLDER_ID"] = ""
os.environ["XCAL_RECOVERY_MODE"] = ""


@pytest.fixture(autouse=True)
def flush_deleted_qt_objects():
    """Finish deferred widget deletion before the next test starts workers."""
    yield
    if "PySide6.QtWidgets" in sys.modules:
        from PySide6.QtCore import QCoreApplication, QEvent
        from PySide6.QtWidgets import QApplication
        if QApplication.instance() is not None:
            QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)


def pytest_unconfigure(config):
    for key, value in _ORIGINAL_ENV.items():
        if value is None:
            os.environ.pop(key, None)
        else:
            os.environ[key] = value
    _TEST_WORKSPACE.cleanup()


SRC = Path(__file__).resolve().parents[1] / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))
