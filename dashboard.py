#!/usr/bin/env python3
"""Ratio dashboard: 21 financial ratios for a group of companies, updated every second.

  python3 dashboard.py                 sample data (30 invented companies)
  python3 dashboard.py my-data.json    your own data

Opens http://127.0.0.1:8740 in your browser. Press Control+C to stop.
Needs Python 3.8 or later and nothing else.
"""
import argparse
import json
import os
import secrets
import threading
import time
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from filesource import FileSource
from ratios import ratios
from sample import Sample

# The page may run only its own script and talk only to this program.
CSP = ("default-src 'none'; script-src 'nonce-%s'; style-src 'unsafe-inline'; img-src data:; "
       "connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
PAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "page.html")


class Board:
    def __init__(self, source):
        self.source, self.lock = source, threading.Lock()
        self.last, self.moved, self.error = source.prices(), time.time(), ""

    def run(self):
        while True:
            time.sleep(1)
            with self.lock:
                try:
                    self.source.tick()
                    prices, self.error = self.source.prices(), ""
                except (OSError, ValueError, KeyError, TypeError) as e:
                    self.error = "Could not read the data: %s. Showing the last good numbers." % e
                    continue
                if prices != self.last:
                    self.last, self.moved = dict(prices), time.time()

    def state(self):
        with self.lock:
            s, rows = self.source, []
            for code, name, sector, lender in s.companies:
                (price, prev), f = self.last[code], s.accounts[code]
                rows.append({"code": code, "name": name, "sector": sector, "lender": lender,
                             "about": s.about.get(code, ""),
                             "price": price, "prev": prev, "f": f,
                             "r": ratios(f, price, lender), "r0": ratios(f, prev, lender)})
            return {"rows": rows, "session": True, "now": time.time(), "lastMove": self.moved,
                    "error": self.error, "badge": s.badge, "note": s.note}

    def paths(self):
        with self.lock:
            return self.source.paths()


def handler(board, port):
    hosts = {"127.0.0.1:%d" % port, "localhost:%d" % port}

    class Handler(BaseHTTPRequestHandler):
        timeout = 30
        server_version, sys_version = "Dashboard", ""

        def log_message(self, *args):
            pass

        def do_GET(self):
            route = urllib.parse.urlparse(self.path).path
            nonce = secrets.token_urlsafe(16)
            # Refuse other names for this address, and requests made by other websites.
            if (self.headers.get("Host") not in hosts
                    or self.headers.get("Sec-Fetch-Site") in ("cross-site", "same-site")):
                code, kind, body = 403, "text/plain", b"This page is only for this computer."
            elif route == "/":
                with open(PAGE, "rb") as f:
                    code, kind, body = 200, "text/html", f.read().replace(b"@@NONCE@@", nonce.encode())
            elif route in ("/api/state", "/api/paths"):
                data = board.state() if route == "/api/state" else board.paths()
                code, kind, body = 200, "application/json", json.dumps(data).encode()
            else:
                code, kind, body = 404, "text/plain", b"Not found"
            self.send_response(code)
            self.send_header("Content-Type", kind + "; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Cross-Origin-Resource-Policy", "same-origin")
            self.send_header("Content-Security-Policy", CSP % nonce)
            self.end_headers()
            self.wfile.write(body)

    return Handler


def main():
    ap = argparse.ArgumentParser(description="Financial ratio dashboard")
    ap.add_argument("data", nargs="?", help="JSON file with your own data (default: sample data)")
    ap.add_argument("--port", type=int, default=8740)
    ap.add_argument("--no-browser", action="store_true")
    args = ap.parse_args()
    try:
        source = FileSource(args.data) if args.data else Sample()
    except (OSError, ValueError, KeyError, TypeError) as e:
        raise SystemExit("Could not read %s: %s" % (args.data, e))
    board = Board(source)
    try:
        server = ThreadingHTTPServer(("127.0.0.1", args.port), handler(board, args.port))
    except OSError:
        raise SystemExit("Port %d is in use. Stop the other copy, or add --port 8741." % args.port)
    threading.Thread(target=board.run, daemon=True).start()
    url = "http://127.0.0.1:%d" % args.port
    print("Ratio dashboard is running at %s\nKeep this window open. Press Control+C to stop." % url)
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
