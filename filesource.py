"""Your own data, from a JSON file that you or your script keeps up to date.

The file is read again whenever it changes, so a script that rewrites the
prices makes the dashboard move. See examples/my-data.json and the README.
"""
import json
import math
import os

NEEDED = ("rev", "pat", "assets", "equity", "shares")
OPTIONAL = ("op", "ebit", "ebitda", "int", "minority", "debt", "cash", "ca", "cl", "cfo",
            "rev0", "pat0", "assets0", "equity0", "dps")


def number(value, what):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("%s must be a number" % what)
    return value


def price(value, what):
    if number(value, what) <= 0:
        raise ValueError("%s must be above zero" % what)
    return float(value)


def path(points, what):
    return [[number(t, what), price(p, what)] for t, p in points]


def accounts(c):
    a = c.get("accounts") or {}
    missing = [k for k in NEEDED if a.get(k) is None]
    if missing:
        raise ValueError("%s is missing: %s" % (c.get("code"), ", ".join(missing)))
    for k in NEEDED + OPTIONAL + ("eps", "bvps"):
        if a.get(k) is not None:
            number(a[k], "%s %s" % (c.get("code"), k))
    price(a["shares"], "%s shares" % c.get("code"))
    f = {k: a.get(k) for k in NEEDED + OPTIONAL}
    for k in ("assets", "equity"):
        f[k + "_avg"] = None if f[k + "0"] is None else (f[k] + f[k + "0"]) / 2
    year = str(a.get("year", "latest year"))
    f.update(eps=a.get("eps", f["pat"] / f["shares"]), bvps=a.get("bvps", f["equity"] / f["shares"]),
             year=year, prev_year=str(a.get("prev_year", "the year before")),
             eps_date=year, bv_date=year, fx=None, split_after=None, old=False)
    return f


class FileSource:
    badge = ""

    def __init__(self, path):
        self.path, self.stamp = path, None
        self.note = ""
        self.read()

    def read(self):
        stamp = os.stat(self.path).st_mtime_ns
        if stamp == self.stamp:
            return
        with open(self.path, encoding="utf-8") as f:
            data = json.load(f)
        rows = data["companies"]
        done = {c["code"]: accounts(c) for c in rows}
        prices = {c["code"]: (price(c["price"], c["code"] + " price"),
                              price(c.get("prev_close") or c["price"], c["code"] + " prev_close")) for c in rows}
        paths = {c["code"]: {k: path(c.get(k, []), "%s %s" % (c["code"], k)) for k in ("day", "year")} for c in rows}
        self.companies = [(c["code"], str(c["name"]), str(c.get("sector", "Other")), bool(c.get("lender")))
                          for c in rows]
        self.about = {c["code"]: str(c.get("about", "")) for c in rows}
        self.accounts, self._prices, self.stamp = done, prices, stamp
        self._paths = paths
        self.note = str(data.get("note") or "Data from " + os.path.basename(self.path)
                             + ". A learning tool, not investment advice.")

    def tick(self):
        self.read()

    def prices(self):
        return self._prices

    def paths(self):
        return self._paths
