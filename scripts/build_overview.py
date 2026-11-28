"""Build the one-page overview (docs/overview.pdf, docs/overview.png).

This repo has no committed run output: its results live in two Postgres databases. The page
therefore shows the design and the correctness rules, and the test count is read from the
test suite. Validation results are quoted from the README and reproduced by scripts/*.py.
"""

from __future__ import annotations

import re
from pathlib import Path

from _page import INK2, M, W, Page
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
REPO_URL = "github.com/narasimhamungi/quant-data-sdk"
RULES = [
    ("Pin a fiscal period by start and end date",
     "One filing can carry a quarter and a cumulative year ending the same day; the end date alone returns "
     "whichever sorts last."),
    ("Find annual periods only in 10-K and 10-K/A filings",
     "A 10-Q's trailing-twelve-months context looks like a fiscal year by length. On AMZN it sits between the real "
     "FY2009 and FY2010 figures."),
    ("Match prices on every security row the ticker has had",
     "The lakehouse assigns a security key at load time and never reassigns it, so a ticker's whole history sits "
     "under one key."),
    ("Show a restatement only from its filing time",
     "Relies on the fundamentals store's knowledge-time intervals, so a backtest never sees a figure before it "
     "was filed."),
]


def main() -> None:
    tests = len(re.findall(r"^def test_", (ROOT / "tests" / "test_fixture_db.py").read_text(), re.M))
    p = Page("Point-in-time panel SDK over prices and fundamentals",
             "A query layer that joins two independently owned databases, reconciled prices from marketdata-lakehouse and "
             "bitemporal SEC fundamentals from pit-fundamentals-store, into one panel as of any historical instant, without "
             "look-ahead bias or silent mis-joins. Two database connections, no cross-repo imports.")
    y = p.y0 + 2
    ax = p._ax(M, y, W - 2 * M, 46)
    ax.set_xlim(0, 182)
    ax.set_ylim(46, 0)
    ax.axis("off")

    def node(x, yy, w, h, text, fc="#eef5fd", ec="#b6d5f8", bold=False):
        ax.add_patch(FancyBboxPatch((x, yy), w, h, boxstyle="round,pad=0,rounding_size=1.2", fc=fc, ec=ec, lw=0.6))
        ax.text(x + w / 2, yy + h / 2, text, ha="center", va="center", fontsize=6.6, linespacing=1.25,
                weight="bold" if bold else "normal")

    def arrow(a, b):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=7, color=INK2, lw=0.7))

    node(0, 2, 44, 16, "marketdata-lakehouse\nPostgres gold layer\n(reconciled prices)", fc="#f4f4f4", ec="#c2c2c2")
    node(0, 26, 44, 16, "pit-fundamentals-store\nPostgres, bitemporal\n(SEC XBRL facts)", fc="#f4f4f4", ec="#c2c2c2")
    node(56, 2, 40, 16, "Ticker to SEC CIK\nfrom SEC's live\nticker map")
    node(56, 26, 40, 16, "Fiscal period found\nfrom the company's\nown 10-K filings")
    node(108, 12, 34, 20, "Join as of an\ninstant: prices +\nfundamentals", fc="#dbeafc", bold=True)
    node(152, 12, 30, 20, "get_panel(...)\nnet income, equity,\nadjusted close")
    arrow((44, 10), (56, 10))
    arrow((44, 34), (56, 34))
    arrow((96, 10), (108, 19))
    arrow((96, 34), (108, 25))
    arrow((142, 22), (152, 22))
    y += 50

    y = p.tiles([("4", "correctness rules, each closing\na silent point-in-time failure"),
                 (f"{tests}", "tests run in CI against two\nseeded Postgres databases"),
                 ("2", "database round trips for any\nuniverse size (fundamentals)"),
                 ("4", "companies validated live: three\nfiscal year-ends, one bank")], y + 2)

    p.heading("The four correctness rules", M, y + 8, size=9.5)
    rows = [[f"{i}. {t}", d] for i, (t, d) in enumerate(RULES, 1)]
    yy = y + 14
    for head, detail in rows:
        p.fig.text(M / W, 1 - yy / 297, head, fontsize=7.4, weight="bold", va="top")
        yy = p.bullets([detail], yy + 4.2, width=125, size=7.0, bullet=False)
    y2 = yy + 3

    p.heading("What was checked on real data", M, y2, size=9.5)
    end = p.bullets([
        "Apple's FY2009 restatement: net income and equity show their restated values only after the 10-K/A's filing "
        "date, and the adjusted close resolves on both sides of that boundary. Cross-checked on Microsoft.",
        "Amazon's fiscal year is found with no manual input and returns its reported FY2009 net income.",
        "JPMorgan surfaces a data-quality issue rather than a code defect: two XBRL tags for equity (with and without "
        "noncontrolling interests) map to one concept upstream, and the bank's filings switch between them.",
    ], y2 + 6.5, width=130, size=7.2)
    p.footer("Results above are from live runs recorded in the README and reproduced by the scripts in scripts/ against the "
             "two databases; CI runs on fixtures. Built by scripts/build_overview.py. " + REPO_URL, end)
    p.save(ROOT / "docs")


if __name__ == "__main__":
    main()
