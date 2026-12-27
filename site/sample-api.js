// Runs the sample dashboard without the Python program. Same formulas as ratios.py.
const SAMPLE = /*SAMPLE*/null;
const div = (a, b, m = 1) => a == null || b == null || b <= 0 ? null : a / b * m;
function ratios(f, price, lender) {
  const growth = f.pat != null && f.pat0 > 0 ? (f.pat / f.pat0 - 1) * 100 : null;
  const pe = f.eps > 0 ? div(price, f.eps) : null, cap = f.shares ? price * f.shares : null;
  const ev = cap == null || f.debt == null || f.cash == null ? null : cap + f.debt + (f.minority || 0) - f.cash;
  const employed = f.assets == null || f.cl == null ? null : f.assets - f.cl;
  const r = {
    pe, ey: div(f.eps, price, 100), pb: div(price, f.bvps), ps: div(cap, f.rev), peg: div(pe, growth),
    dy: div(f.dps, price, 100), ev: div(ev, f.ebitda), roe: div(f.pat, f.equity_avg, 100),
    roce: div(f.ebit, employed, 100), roa: div(f.pat, f.assets_avg, 100), opm: div(f.op, f.rev, 100),
    npm: div(f.pat, f.rev, 100), at: div(f.rev, f.assets_avg), em: div(f.assets_avg, f.equity_avg),
    de: div(f.debt, f.equity), ic: div(f.ebit, f.int), cr: div(f.ca, f.cl), cfo: div(f.cfo, f.pat),
    po: div(f.dps, f.eps, 100), rg: f.rev != null && f.rev0 > 0 ? (f.rev / f.rev0 - 1) * 100 : null, pg: growth,
  };
  if (lender) for (const k of SAMPLE.notForLenders) r[k] = null;
  return r;
}
const opened = Date.now() / 1000, two = v => Math.round(v * 100) / 100;
const gauss = () => Math.sqrt(-2 * Math.log(1 - Math.random())) * Math.cos(2 * Math.PI * Math.random());
const shift = path => path.map(([t, p]) => [t + opened, p]);
window.sampleApi = async name => {
  if (name === "paths") return Object.fromEntries(SAMPLE.companies.map(c => [c.code, { day: shift(c.day), year: shift(c.year) }]));
  const now = Date.now() / 1000;
  // about a third of the prices move a little each second
  for (const c of SAMPLE.companies) if (Math.random() < .37) c.now *= 1 + gauss() * .0006;
  return {
    rows: SAMPLE.companies.map(({ code, name, sector, lender, about, prev, f, now: p }) =>
      ({ code, name, sector, lender, about, prev, f, price: two(p), r: ratios(f, two(p), lender), r0: ratios(f, prev, lender) })),
    session: true, now, lastMove: now, error: "", badge: SAMPLE.badge, note: SAMPLE.note,
  };
};
