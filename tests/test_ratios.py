import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from filesource import FileSource  # noqa: E402
from ratios import NOT_FOR_LENDERS, ratios  # noqa: E402
from sample import Sample  # noqa: E402

EXAMPLE = os.path.join(ROOT, "examples", "my-data.json")


class Ratios(unittest.TestCase):
    def setUp(self):
        s = FileSource(EXAMPLE)
        self.maker = ratios(s.accounts["EX1"], 500, False)
        self.bank = ratios(s.accounts["EX2"], 200, True)

    def test_worked_by_hand(self):
        # EPS 25, book value 137.5, market value 20,000, averages 10,000 and 5,000
        want = dict(pe=20, ey=5, pb=500 / 137.5, ps=2, peg=.8, dy=1, ev=(20000 + 2200 - 600) / 2000,
                    roe=20, roce=1600 / 8500 * 100, roa=10, opm=15, npm=10, at=1, em=2, de=.4, ic=8,
                    cr=1.6, cfo=1.2, po=20, rg=25, pg=25)
        self.assertEqual(set(want), set(self.maker))
        for k, v in want.items():
            self.assertAlmostEqual(self.maker[k], v, msg=k)

    def test_dupont_gives_roe(self):
        m = self.maker
        self.assertAlmostEqual(m["npm"] * m["at"] * m["em"], m["roe"])

    def test_lender_leaves_out_unsuitable_ratios(self):
        for k in NOT_FOR_LENDERS:
            self.assertIsNone(self.bank[k], k)
        self.assertAlmostEqual(self.bank["pb"], 2)

    def test_loss_has_no_pe(self):
        f = dict(FileSource(EXAMPLE).accounts["EX1"], eps=-3, pat=-120)
        r = ratios(f, 500, False)
        self.assertIsNone(r["pe"])
        self.assertIsNone(r["peg"])
        self.assertLess(r["ey"], 0)


class Sources(unittest.TestCase):
    def test_sample_is_complete(self):
        s = Sample()
        for _ in range(50):
            s.tick()
        self.assertEqual(len(s.companies), 30)
        for code, name, _, lender in s.companies:
            r = ratios(s.accounts[code], s.prices()[code][0], lender)
            self.assertIsNotNone(r["roe"], name)
            self.assertIsNotNone(r["pb"], name)
            self.assertTrue(s.about[code], name)

    def test_file_changes_are_picked_up_and_errors_named(self):
        with open(EXAMPLE, encoding="utf-8") as f:
            data = json.load(f)
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "x.json")

            def write(stamp):
                with open(p, "w", encoding="utf-8") as f:
                    json.dump(data, f)
                os.utime(p, (stamp, stamp))
            write(1)
            s = FileSource(p)
            data["companies"][0]["price"] = 510
            write(2)
            s.tick()
            self.assertEqual(s.prices()["EX1"], (510, 490))
            del data["companies"][0]["accounts"]["rev"]
            write(3)
            with self.assertRaisesRegex(ValueError, "EX1 is missing: rev"):
                s.tick()
            self.assertEqual(s.prices()["EX1"], (510, 490))


if __name__ == "__main__":
    unittest.main()
