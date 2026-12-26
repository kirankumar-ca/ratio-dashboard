import http.client
import json
import os
import re
import sys
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from dashboard import Board, handler  # noqa: E402
from filesource import FileSource  # noqa: E402
from sample import Sample  # noqa: E402


class Requests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), None)
        cls.port = cls.server.server_port
        cls.server.RequestHandlerClass = handler(Board(Sample()), cls.port)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def ask(self, path="/", method="GET", **headers):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        c.request(method, path, headers={k.replace("_", "-"): v for k, v in headers.items()})
        r = c.getresponse()
        body = r.read().decode()
        c.close()
        return r, body

    def test_page_allows_only_its_own_script(self):
        first, body = self.ask()
        csp = first.getheader("Content-Security-Policy")
        nonce = re.search(r"'nonce-([^']+)'", csp).group(1)
        self.assertEqual(re.findall(r"<script[^>]*>", body), ['<script nonce="%s">' % nonce])
        self.assertIn("frame-ancestors 'none'", csp)
        self.assertNotEqual(csp, self.ask()[0].getheader("Content-Security-Policy"))
        self.assertIsNone(first.getheader("Access-Control-Allow-Origin"))

    def test_other_sites_are_refused(self):
        self.assertEqual(self.ask("/api/state")[0].status, 200)
        self.assertEqual(self.ask("/api/state", Host="evil.example:%d" % self.port)[0].status, 403)
        self.assertEqual(self.ask("/api/state", Sec_Fetch_Site="cross-site")[0].status, 403)

    def test_no_files_and_no_changes(self):
        for path in ("/dashboard.py", "/../README.md", "/%2e%2e/%2e%2e/etc/passwd", "//etc/passwd"):
            self.assertEqual(self.ask(path)[0].status, 404, path)
        for method in ("POST", "PUT", "DELETE"):
            self.assertEqual(self.ask("/api/state", method)[0].status, 501)


class DataFile(unittest.TestCase):
    def test_bad_numbers_are_refused(self):
        with open(os.path.join(ROOT, "examples", "my-data.json"), encoding="utf-8") as f:
            text = f.read()
        for change in (("price", "<img src=x>"), ("price", float("nan")), ("price", -1), ("day", [[1, "x"]])):
            data = json.loads(text)
            data["companies"][0][change[0]] = change[1]
            with tempfile.TemporaryDirectory() as d:
                p = os.path.join(d, "x.json")
                with open(p, "w", encoding="utf-8") as f:
                    json.dump(data, f)
                with self.assertRaises(ValueError, msg=str(change)):
                    FileSource(p)


if __name__ == "__main__":
    unittest.main()
