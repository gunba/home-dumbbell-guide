# Serves the workout app on 127.0.0.1 for Desk's dashboards, and keeps the training log for every device.
# GET /log answers the log: {"2027-01-01": {"csrow": [[11.3, 12], ...], "row": {"km": 9.1}, "weigh": 80.5}, ...}.
# POST /log takes some of its days and replaces those. An empty day removes it.
import http.server
import json
import os
import re
import sys
import threading

PORT = int(sys.argv[1])
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.environ.get("WORKOUT_LOG", os.path.join(ROOT, "log.json"))
PUBLIC = {"index.html", "prep.html", "app.webmanifest", "img", "fonts"}
LOCK = threading.Lock()


def load():
    try:
        with open(LOG) as file:
            return json.load(file)
    except FileNotFoundError:
        return {}


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args):
        super().__init__(*args, directory=ROOT)

    def own(self):
        # Other websites can reach 127.0.0.1 from his browser, under a name of their own.
        return self.headers.get("Host") in {f"127.0.0.1:{PORT}", f"localhost:{PORT}"}

    def answer(self, value):
        body = json.dumps(value).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not self.own():
            return self.send_error(403)
        if self.path.split("?")[0] == "/log":
            with LOCK:
                return self.answer(load())
        super().do_GET()

    def do_POST(self):
        # A page on another site can't send JSON without being allowed to first, and it never is.
        if not self.own() or self.path != "/log" or self.headers.get("Content-Type") != "application/json":
            return self.send_error(403)
        days = json.loads(self.rfile.read(min(int(self.headers["Content-Length"]), 700_000)))
        if not all(re.fullmatch(r"\d{4}-\d\d-\d\d", day) and isinstance(entry, dict) for day, entry in days.items()):
            return self.send_error(400)
        with LOCK:
            log = load()
            log.update(days)
            log = {day: log[day] for day in sorted(log) if log[day]}
            with open(LOG + ".new", "w") as file:
                json.dump(log, file, indent=1)
            os.replace(LOG + ".new", LOG)
        self.answer(True)

    def send_head(self):
        name = os.path.relpath(self.translate_path(self.path), self.directory)
        if name != "." and name.split(os.sep)[0] not in PUBLIC:
            return self.send_error(404)
        return super().send_head()

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()


http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
