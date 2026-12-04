"""Bounded, cancellable Desktop OAuth callback on the loopback interface."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from time import monotonic
from urllib.parse import parse_qs, urlsplit
import webbrowser


def browser_login(flow, check_cancelled, timeout_seconds=180):
    response = {}

    class Callback(BaseHTTPRequestHandler):
        def setup(self):
            super().setup()
            self.connection.settimeout(2)

        def do_GET(self):
            query = parse_qs(urlsplit(self.path).query)
            valid = (urlsplit(self.path).path == "/"
                     and query.get("state") == [response["state"]]
                     and (query.get("code") or query.get("error")))
            self.send_response(200 if valid else 400)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            if valid:
                response["url"] = f"https://127.0.0.1:{self.server.server_port}{self.path}"
            self.wfile.write(b"Return to xCAL Community to finish sign-in."
                             if valid else b"This is not a valid xCAL sign-in response.")

        def log_message(self, *_args):
            # OAuth callback query strings contain authorization codes.
            pass

    with HTTPServer(("127.0.0.1", 0), Callback) as server:
        server.timeout = 0.25
        flow.redirect_uri = f"http://127.0.0.1:{server.server_port}/"
        url, response["state"] = flow.authorization_url(prompt="select_account")
        check_cancelled()
        if not webbrowser.open(url, new=1, autoraise=True):
            raise OSError("Could not open your browser. Check your default browser and try again.")
        deadline = monotonic() + timeout_seconds
        while "url" not in response:
            check_cancelled()
            if monotonic() >= deadline:
                raise TimeoutError("Google sign-in timed out. Please try again.")
            server.handle_request()
        check_cancelled()
        flow.fetch_token(authorization_response=response["url"], timeout=30)
        check_cancelled()
        return flow.credentials
