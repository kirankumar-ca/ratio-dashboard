"""Sample source: 30 invented companies with simulated prices.

Every name, account and price here is made up. Nothing is taken from a real
company or a market data provider.
"""
import math
import random
import time

# name, sector, lender?, market value (Rs crore), P/E, net margin, asset turnover,
# leverage, debt/equity, profit growth, payout
ROWS = [
    ("Bank A", "Financials", True, 1250000, 18, .27, .075, 8.2, 0, .11, .22),
    ("Bank B", "Financials", True, 1040000, 20, .25, .078, 7.6, 0, .14, .16),
    ("Bank C", "Financials", True, 880000, 11, .22, .062, 14.1, 0, .08, .18),
    ("Bank D", "Financials", True, 410000, 14, .24, .070, 9.0, 0, -.04, .05),
    ("Finance company A", "Financials", True, 560000, 31, .36, .105, 5.0, 0, .19, .17),
    ("Insurer A", "Financials", True, 290000, 27, .08, .180, 8.8, 0, .10, .03),
    ("Software A", "IT", False, 930000, 19, .19, 1.55, 1.7, .10, .04, .74),
    ("Software B", "IT", False, 470000, 17, .16, 1.22, 1.6, .09, .06, .66),
    ("Software C", "IT", False, 360000, 22, .13, 1.15, 1.6, .06, .09, .80),
    ("Software D", "IT", False, 150000, 29, .08, 1.20, 1.7, .08, .21, .45),
    ("Refinery A", "Energy", False, 1500000, 21, .08, .52, 2.3, .45, .12, .10),
    ("Telecom A", "Telecom", False, 1130000, 37, .13, .41, 4.0, 1.30, .28, .40),
    ("Soap maker A", "Consumer", False, 520000, 48, .17, .82, 1.6, .03, .05, .90),
    ("Foods A", "Consumer", False, 380000, 23, .26, .85, 1.3, .02, .03, .85),
    ("Jewellery A", "Consumer", False, 340000, 64, .06, 1.75, 3.6, 1.60, .26, .28),
    ("Paints A", "Consumer", False, 240000, 52, .12, 1.15, 1.6, .15, .09, .57),
    ("Delivery app A", "Consumer", False, 260000, 310, .012, 1.05, 1.3, .12, .35, 0),
    ("Engineering A", "Industrials", False, 540000, 33, .06, .70, 4.0, 1.10, .15, .31),
    ("Defence A", "Industrials", False, 300000, 45, .22, .63, 1.9, .01, .17, .35),
    ("Cars A", "Auto", False, 420000, 28, .09, 1.30, 1.4, .01, .07, .30),
    ("Tractors A", "Auto", False, 390000, 24, .09, .66, 3.4, 1.35, .22, .20),
    ("Medicines A", "Pharma", False, 430000, 34, .20, .60, 1.35, .05, .13, .34),
    ("Power plants A", "Power", False, 330000, 13, .13, .36, 2.8, 1.35, .06, .38),
    ("Power lines A", "Power", False, 270000, 16, .34, .17, 2.9, 1.50, .02, .60),
    ("Ports A", "Infrastructure", False, 310000, 27, .34, .25, 2.1, .75, .24, .13),
    ("Airline A", "Infrastructure", False, 190000, None, -.03, .70, 9.5, 6.80, None, 0),
    ("Cement A", "Materials", False, 350000, 41, .10, .66, 1.9, .28, .18, .27),
    ("Steel A", "Metals", False, 200000, 15, .05, .80, 2.9, .88, .55, .40),
    ("Steel B", "Metals", False, 170000, 19, .06, .72, 2.7, .95, .31, .15),
    ("Chemicals A", "Materials", False, 90000, 36, .11, .74, 1.8, .22, -.12, .25),
]

# What each invented company does, for the Companies tab.
ABOUT = {
    "Bank A": "Private bank",
    "Bank B": "Private bank",
    "Bank C": "Government-owned bank",
    "Bank D": "Private bank",
    "Finance company A": "Consumer loans (NBFC)",
    "Insurer A": "Life and general insurance",
    "Software A": "IT services",
    "Software B": "IT services",
    "Software C": "IT services",
    "Software D": "Engineering software",
    "Refinery A": "Oil refining and fuel",
    "Telecom A": "Mobile and broadband",
    "Soap maker A": "Soaps and home care",
    "Foods A": "Packaged foods",
    "Jewellery A": "Jewellery shops",
    "Paints A": "Paints",
    "Delivery app A": "Food and grocery delivery",
    "Engineering A": "Construction projects",
    "Defence A": "Defence electronics",
    "Cars A": "Cars",
    "Tractors A": "Tractors and SUVs",
    "Medicines A": "Medicines",
    "Power plants A": "Electricity generation",
    "Power lines A": "Electricity transmission",
    "Ports A": "Ports and logistics",
    "Airline A": "Airline",
    "Cement A": "Cement",
    "Steel A": "Steel",
    "Steel B": "Steel",
    "Chemicals A": "Industrial chemicals",
}


class Sample:
    badge = "Sample data: invented companies"
    note = ("Every company, account and price on this screen is invented, to show how the dashboard works. "
            "It is a learning tool, not investment advice.")

    about = ABOUT

    def __init__(self):
        rng = random.Random(30)
        self.rng = random.Random()
        self.companies, self.accounts, self.price, self.prev, self.day, self.year = [], {}, {}, {}, {}, {}
        now = int(time.time())
        for (name, sector, lender, cap, pe, margin, turn, lev, de, growth, payout) in ROWS:
            code = name
            self.companies.append((code, name, sector, lender))
            price = round(math.exp(rng.uniform(math.log(180), math.log(5200))), 2)
            shares = cap / price
            # without a P/E (a loss) revenue is set from market value
            pat = cap / pe if pe else -cap * .035
            rev = pat / margin
            assets_avg = rev / turn
            equity_avg = assets_avg / lev
            g = 1.06 + rng.random() * .05
            a0, e0 = 2 * assets_avg / (1 + g), 2 * equity_avg / (1 + g)
            a1, e1 = a0 * g, e0 * g
            opm = max(margin * 1.35 + .02, .03)
            ebit = rev * opm
            debt = e1 * de
            interest = max(debt * .08, rev * .0004)
            ca = a1 * rng.uniform(.25, .55)
            f = dict(rev=rev, op=ebit * .96, ebit=ebit, ebitda=ebit + assets_avg * .035, int=interest, pat=pat,
                     assets=a1, equity=e1, minority=0, debt=debt, cash=a1 * rng.uniform(.03, .12),
                     ca=ca, cl=ca / rng.uniform(.75, 2.4), cfo=abs(pat) * rng.uniform(.7, 1.9), shares=shares,
                     rev0=rev / (1 + (growth or .09) * .6 + .02),
                     pat0=pat / (1 + growth) if growth is not None else abs(pat) * .8,
                     assets0=a0, equity0=e0, assets_avg=assets_avg, equity_avg=equity_avg,
                     eps=pat / shares, bvps=e1 / shares, dps=max(pat, 0) * payout / shares,
                     year="Year 2", prev_year="Year 1", eps_date="Year 2", bv_date="Year 2",
                     fx=None, split_after=None, old=False)
            self.accounts[code] = f
            path, p = [], price
            for d in range(120):
                path.append([now - d * 3 * 86400, round(p, 2)])
                p /= 1 + rng.gauss(.0012, .021)
            self.year[code] = path[::-1]
            self.prev[code] = price
            p, day = price * (1 + rng.gauss(0, .004)), []
            drift = rng.gauss(.00006, .00022)
            for m in range(60, 0, -1):
                day.append([now - m * 300, round(p, 2)])
                p *= 1 + rng.gauss(drift, .0017)
            self.day[code], self.price[code] = day, p

    def tick(self):
        """Moves about a third of the prices a little, once a second."""
        for code in self.rng.sample(list(self.price), 11):
            self.price[code] *= 1 + self.rng.gauss(0, .0006)

    def prices(self):
        return {c: (round(p, 2), self.prev[c]) for c, p in self.price.items()}

    def paths(self):
        return {c: {"day": self.day[c], "year": self.year[c]} for c in self.price}
