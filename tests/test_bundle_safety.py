import json

import pytest

from scripts.check_bundle import check_bundle


@pytest.mark.parametrize("name", ["google_token.json", "google_identity.json", "team_accounts.json",
                                  "settings.env", "catalog.sqlite3", "catalog.sqlite3-wal", "video.mp4", "xCAL.exe"])
def test_both_packaging_paths_reject_private_state(tmp_path, name):
    (tmp_path / "xCAL Community.exe").touch()
    (tmp_path / name).touch()
    with pytest.raises(ValueError, match="Private user state"):
        check_bundle(tmp_path)


def test_public_bundle_requires_desktop_client(tmp_path):
    (tmp_path / "xCAL Community.exe").touch()
    with pytest.raises(ValueError, match="client is missing"):
        check_bundle(tmp_path, require_oauth=True)
    client = tmp_path / "_internal/resources/oauth-client.json"
    client.parent.mkdir(parents=True)
    client.write_text(json.dumps({"installed": {
        "client_id": "synthetic", "client_secret": "synthetic",
        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        "token_uri": "https://oauth2.googleapis.com/token"}}))
    check_bundle(tmp_path, require_oauth=True)


def test_google_api_discovery_documents_are_not_user_credentials(tmp_path):
    (tmp_path / "xCAL Community.exe").touch()
    documents = tmp_path / "_internal/googleapiclient/discovery_cache/documents"
    documents.mkdir(parents=True)
    (documents / "cloudidentity.v1.json").write_text('{}')
    (documents / "securetoken.v1.json").write_text('{}')
    check_bundle(tmp_path)
