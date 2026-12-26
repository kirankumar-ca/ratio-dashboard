"""Ratio formulas. Amounts are in rupees crore, per-share values in rupees."""

# Ratios that do not describe a bank, NBFC or insurer properly.
NOT_FOR_LENDERS = {"ps", "ev", "roce", "opm", "at", "de", "ic", "cr", "cfo"}


def div(a, b, mult=1.0):
    return None if a is None or b is None or b <= 0 else a / b * mult


def ratios(f, price, lender):
    """All ratios for one company at one price. None means not available."""
    g = f.get
    eps, sh = g("eps"), g("shares")
    growth = None
    if g("pat") is not None and (g("pat0") or 0) > 0:
        growth = (f["pat"] / f["pat0"] - 1) * 100
    pe = div(price, eps) if (eps or 0) > 0 else None
    cap = price * sh if sh else None
    ev = None if cap is None or g("debt") is None or g("cash") is None else (
        cap + f["debt"] + (g("minority") or 0) - f["cash"])
    employed = None if g("assets") is None or g("cl") is None else f["assets"] - f["cl"]
    r = {
        "pe": pe,
        "ey": div(eps, price, 100),
        "pb": div(price, g("bvps")),
        "ps": div(cap, g("rev")),
        "peg": div(pe, growth),
        "dy": div(g("dps"), price, 100),
        "ev": div(ev, g("ebitda")),
        "roe": div(g("pat"), g("equity_avg"), 100),
        "roce": div(g("ebit"), employed, 100),
        "roa": div(g("pat"), g("assets_avg"), 100),
        "opm": div(g("op"), g("rev"), 100),
        "npm": div(g("pat"), g("rev"), 100),
        "at": div(g("rev"), g("assets_avg")),
        "em": div(g("assets_avg"), g("equity_avg")),
        "de": div(g("debt"), g("equity")),
        "ic": div(g("ebit"), g("int")),
        "cr": div(g("ca"), g("cl")),
        "cfo": div(g("cfo"), g("pat")),
        "po": div(g("dps"), eps, 100),
        "rg": None if g("rev") is None or not (g("rev0") or 0) > 0 else (f["rev"] / f["rev0"] - 1) * 100,
        "pg": growth,
    }
    if lender:
        for k in NOT_FOR_LENDERS:
            r[k] = None
    return r
