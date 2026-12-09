"""HTTP API for searching the fresher job feed."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from .feed import load, search

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"


class JobsHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        request = urlsplit(self.path)
        if request.path != "/jobs":
            self.send_error(404, "Not found")
            return

        params = parse_qs(request.query)
        jobs = search(
            load(DATA_PATH),
            city=params.get("city", [None])[0],
            role_contains=params.get("q", [None])[0],
        )
        body = json.dumps(jobs).encode("utf-8")

        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def serve(host=None, port=None):
    """Run the job search API until interrupted."""
    port = int(port if port is not None else os.environ.get("PORT", "8000"))
    if host is None:
        host = "0.0.0.0" if "PORT" in os.environ else "127.0.0.1"
    with ThreadingHTTPServer((host, port), JobsHandler) as server:
        print("Serving jobs API at http://{}:{}/jobs".format(host, port))
        server.serve_forever()


if __name__ == "__main__":
    serve()
