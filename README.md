# Ratio dashboard

See 21 financial ratios for 30 companies on one screen, watch them move with the price, and click any number to learn what it means.

![Market map with invented companies](docs/market-map.png)

Everything in the screenshots is **sample data**: the companies, accounts and prices are invented.

**[Open it in your browser](https://kirankumar-ca.github.io/ratio-dashboard/)**, on a phone or a computer. Nothing to install.

## Run it on your computer

You need Python 3.8 or later. There is nothing else to install.

1. On this page, choose **Code**, then **Download ZIP**, and unzip it.
2. Open a terminal in the unzipped folder.
3. Run:

   ```
   python3 dashboard.py
   ```

Your browser opens with 30 invented companies and simulated prices. Press Control+C in the terminal to stop.

## What you can do

- **Market map:** each box is a company, sized by its market value. Colour the boxes by the day's change or by any ratio.
- **Table:** all the ratios side by side, with shading that shows who is high and who is low.
- **Companies:** every company grouped by sector, with what it does and each sector's share of the total value.
- **Price against quality:** P/B against ROE, to see which companies cost more for the return they earn.
- **Company panel:** the working behind each number, how the company ranks, and ROE split into its DuPont parts.

![Companies grouped by sector](docs/companies.png)

![Price against quality chart](docs/price-against-quality.png)

## The ratios

| Group | Ratios |
| --- | --- |
| Valuation | P/E, earnings yield, P/B, P/S, PEG, dividend yield, EV/EBITDA |
| Profitability | ROE, ROCE, ROA, operating margin, net margin, asset turnover |
| Strength and cash | Equity multiplier, debt/equity, interest cover, current ratio, cash conversion, dividend payout |
| Growth | Revenue growth, profit growth |

Valuation ratios change with the price. The others change only when new accounts come out. Ratios that do not suit banks, NBFCs and insurers are left blank for them. The formulas are in [`ratios.py`](ratios.py).

## Use your own data

This project does not include or download any market data. To use real companies, put your numbers in a file laid out like [`examples/my-data.json`](examples/my-data.json) and run:

```
python3 dashboard.py my-data.json
```

The dashboard reads the file again whenever it changes, so a script that updates the prices makes the screen move. Check that your data provider allows the way you use its data, especially if you show the screen to other people.

**Each company** needs `code`, `name`, `price` and `accounts`. You can add `sector`, `about` (what it does), `prev_close` and `lender` (`true` for banks, NBFCs and insurers).

**`accounts`** uses rupees crore, with shares in crore:

| Field | Meaning |
| --- | --- |
| `rev`, `pat`, `assets`, `equity`, `shares` | Revenue, net profit, total assets, shareholders' equity, number of shares. Required. |
| `rev0`, `pat0`, `assets0`, `equity0` | The same figures one year earlier. Needed for growth, ROE, ROA and turnover. |
| `op`, `ebit`, `ebitda`, `int` | Operating profit, EBIT, EBITDA, interest |
| `debt`, `cash`, `minority` | Total debt, cash, minority interest |
| `ca`, `cl`, `cfo` | Current assets, current liabilities, cash from operations |
| `dps`, `eps`, `bvps` | Per share: dividends over 12 months, earnings, book value. EPS and book value are worked out if you leave them out. |

For the small charts, you can also add `day` and `year` to a company: lists of `[unix time, price]`.

## Security

- The dashboard runs only on your own computer. Other devices on your network cannot open it, and it refuses requests from other websites.
- It has no accounts, passwords, keys or tracking, and it sends nothing to the internet.
- The web version is a single page of invented data, with no server behind it.
- Don't put the Python program on a public server as it is. It has no sign-in, because it is built for one person on one computer.
- Found a problem? Open an issue, but leave out anything private.

## Tests

```
python3 -m unittest discover -s tests
```

After changing the page or the sample data, run `python3 build_site.py` to rebuild the web version in `docs/index.html`.

## Please note

This is a learning tool. It is not investment advice, and it does not recommend any security.

Built with help from [Claude](https://claude.com/claude-code). Released under the [MIT License](LICENSE).
