"""HTTP API and mobile feed for fresher jobs."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from .feed import load, search

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"
STATIC_DIR = Path(__file__).resolve().parent / "static"
STATIC_FILES = {
    "/": (STATIC_DIR / "index.html", "text/html; charset=utf-8"),
    "/static/app.js": (STATIC_DIR / "app.js", "text/javascript; charset=utf-8"),
    "/static/styles.css": (STATIC_DIR / "styles.css", "text/css; charset=utf-8"),
}
MAX_QUERY_LENGTH = 2048
MAX_FILTER_LENGTH = 100


class JobsHandler(BaseHTTPRequestHandler):
    server_version = "JobFeed"
    sys_version = ""

    def log_message(self, format_string, *args):
        message = format_string % args
        request_line = getattr(self, "requestline", "")
        parts = request_line.split()
        if len(parts) == 3:
            safe_line = "{} {} {}".format(parts[0], urlsplit(parts[1]).path, parts[2])
            message = message.replace(request_line, safe_line)
        super().log_message("%s", message)

    def end_headers(self):
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; base-uri 'self'; object-src 'none'; "
            "frame-ancestors 'none'; form-action 'self'; img-src 'self' data:; "
            "style-src 'self'; script-src 'self'; connect-src 'self'",
        )
        super().end_headers()

    def _send_json(self, status, payload, headers=None):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        for name, value in (headers or {}).items():
            self.send_header(name, value)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        request = urlsplit(self.path)
        static_file = STATIC_FILES.get(request.path)
        if static_file is not None:
            path, content_type = static_file
            try:
                body = path.read_bytes()
            except OSError as error:
                self.log_error("Static asset could not be read: %s", error)
                self._send_json(500, {"error": "The page is temporarily unavailable"})
                return
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if request.path != "/jobs":
            self._send_json(404, {"error": "Not found"})
            return

        if len(request.query) > MAX_QUERY_LENGTH:
            self._send_json(414, {"error": "Query is too long"})
            return

        try:
            params = parse_qs(request.query, keep_blank_values=True, max_num_fields=4)
        except ValueError:
            self._send_json(400, {"error": "Invalid query parameters"})
            return

        if any(key not in {"city", "q"} or len(values) != 1 for key, values in params.items()):
            self._send_json(400, {"error": "Use one city and one q parameter at most"})
            return

        city = params.get("city", [""])[0].strip()
        role = params.get("q", [""])[0].strip()
        if len(city) > MAX_FILTER_LENGTH or len(role) > MAX_FILTER_LENGTH:
            self._send_json(400, {"error": "Search filters must be 100 characters or fewer"})
            return

        try:
            jobs = search(load(DATA_PATH), city=city or None, role_contains=role or None)
        except (OSError, ValueError, KeyError, TypeError) as error:
            self.log_error("Job data could not be loaded: %s", error)
            self._send_json(500, {"error": "The job feed is temporarily unavailable"})
            return

        self._send_json(200, jobs)

    def do_POST(self):
        self.close_connection = True
        self._send_json(
            405,
            {"error": "Only GET requests are supported"},
            {"Allow": "GET", "Connection": "close"},
        )


def serve(host=None, port=None):
    """Run the job search app until interrupted."""
    port = int(port if port is not None else os.environ.get("PORT", "8000"))
    if host is None:
        host = "0.0.0.0" if "PORT" in os.environ else "127.0.0.1"
    with ThreadingHTTPServer((host, port), JobsHandler) as server:
        print("Serving jobs app at http://{}:{}/".format(host, port))
        server.serve_forever()


if __name__ == "__main__":
    serve()
