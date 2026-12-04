"""Inspect the exact staged directory before either installer or ZIP packaging."""
import argparse
import json
from pathlib import Path


def check_bundle(directory, require_oauth=False):
    root = Path(directory).resolve()
    if not (root / "xCAL Community.exe").is_file():
        raise ValueError("The Community executable is missing from the bundle.")
    forbidden = {".env", "settings.env", "credentials.json", "team_accounts.json", "xcal.exe",
                 "google_token.json", "google_identity.json", "token.json", "identity.json"}
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        name = path.name.casefold()
        if (name in forbidden or name.startswith(".env.")
                or path.suffix.casefold() in {".db", ".sqlite", ".sqlite3", ".log", ".xrk", ".ibt", ".mp4", ".mov"}
                or name.endswith((".db-wal", ".db-shm", ".sqlite3-wal", ".sqlite3-shm"))):
            raise ValueError(f"Private user state or legacy executable in bundle: {path.relative_to(root)}")
    clients = [root / "_internal/resources/oauth-client.json", root / "resources/oauth-client.json"]
    client = next((path for path in clients if path.is_file()), None)
    if require_oauth and client is None:
        raise ValueError("The packaged Community Desktop OAuth client is missing.")
    if client:
        payload = json.loads(client.read_text(encoding="utf-8-sig"))
        installed = payload.get("installed", {}) if isinstance(payload, dict) else {}
        if (not installed.get("client_id") or not installed.get("client_secret")
                or installed.get("auth_uri") not in {"https://accounts.google.com/o/oauth2/auth", "https://accounts.google.com/o/oauth2/v2/auth"}
                or installed.get("token_uri") != "https://oauth2.googleapis.com/token"
                or any(key in payload for key in ("refresh_token", "access_token", "token"))):
            raise ValueError("The bundled Desktop OAuth configuration is invalid.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--require-oauth", action="store_true")
    args = parser.parse_args()
    check_bundle(args.directory, require_oauth=args.require_oauth)
    print("Community bundle checks passed.")
