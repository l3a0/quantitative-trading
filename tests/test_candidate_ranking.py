"""Pins for the figures ``docs/candidate-ranking.md`` derives rather than quotes.

The ranking quotes most of its numbers from the test that already pins each
one, and names that test beside it. What it adds is arithmetic on those
numbers: the variant count N, the hurdle t* that Bonferroni sets at that N, a
t converted from a Sharpe ratio and its span, and the product of a Sharpe
ratio and the root of a span's length that decides whether a holdout test
could reach t*. This file is the authority for those. The method they follow
was posted on issue 774 before any row was filled in. The owner's ruling of
2026-12-28 on issue 852 judges a rule's one test on unread years by the number of
such tests run, so ``UNREAD_TESTS_RUN`` names each one and ``NEXT_TEST`` is the count
the next is judged at.

Each input below is copied from the assertion that pins it, and the comment
beside it names that assertion. The price of copying is that a re-pin there
does not fail here. The ranking is a dated document read at ``6da0ee38``, so
a re-pin upstream means re-deriving the ranking rather than editing a cell.
Issue 777's fifteen after-cost figures were added later, from the
``TestAfterCosts`` class in each entry's own test file.

Only one input is read from data. Entry 52's seasonal-momentum series is
measured over 1965 to 2024, the span Entry 52 already read. The months from
1927 to 1964 are dropped before any statistic is taken. Under the ranking's
reading of the owner's ruling of 2026-10-28 that span lies inside a published record, so no holdout
rests on it, and the cut keeps the row's figure to the span Entry 52 reported.
"""

from __future__ import annotations

import math
import re
import sys
from datetime import date, timedelta
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd
import pytest

from chan import after_costs, cross_sectional_momentum
from chan.open_asset_pricing import long_short_returns

NORMAL = NormalDist()

#: The one-sided tail beyond t = 2, which Bonferroni divides by N.
TAIL_AT_TWO = 1 - NORMAL.cdf(2)

#: Variants per entry of ``docs/replication-log.md``, at ``6da0ee38``, under the
#: four counting rules of the method comment on issue 774. Entries that measure
#: no strategy return count 0 and are left out. Entries 44 and 50 count only the
#: cells they add, since each reruns cells an earlier entry already counted.
REPO_VARIANTS = {
    3: 6,
    4: 13,
    7: 32,
    8: 1,
    9: 5,
    10: 13,
    11: 2,
    12: 2,
    13: 11,
    14: 2,
    16: 803,
    17: 16,
    18: 4,
    19: 6,
    21: 7,
    22: 1,
    23: 1,
    24: 1,
    25: 2,
    26: 2,
    28: 7,
    30: 3,
    31: 11,
    32: 3,
    33: 52,
    34: 7 + 172_056 + 48_048,
    35: 10,
    36: 100,
    37: 1,
    38: 5,
    39: 5,
    40: 10,
    41: 3,
    44: 2,
    45: 3,
    46: 16,
    47: 11,
    48: 2,
    49: 3,
    50: 6,
    51: 1,
    52: 7,
}

#: Entry 34's two scans for the window and the parameters behind the book's
#: printed figures. The window scan's count is the log's. The grid's is the
#: product of the ranges the log states, an upper bound, since the log gives
#: no count of the cells that ran.
ENTRY_34_SCANS = 172_056 + 48_048

#: ``trading-strategies`` at ``7a26498``, one count per search, each walk-forward
#: grid counted once per instrument and span. Ledger cells are deduplicated on
#: (template, parameters, ticker), which leaves the edge ledger's 63 cells all
#: inside the idea ledger's 82. Placebo and jitter draws are null runs, left out.
SIBLING_SEARCHES = {
    "proxy covered call": 36,
    "real-chain covered call": 152,
    "structure campaign and LLM proposer": 82,
    "generative search": 56,
    "factor panel": 63,
    "volatility premium": 20,
    "registered put credit spread": 142,
    "Gap E, Gap G and call-spread exits": 16,
    "random-entry replication": 3,
    "covered call in R-multiples and the NVDA and GLD coda": 42,
    "QQQ one-day wheel": 30,
    "support and resistance catalog": 384,
    "cup-and-handle scan": 12,
    "intraday breakout continuation": 46,
    "volume-profile reversal": 20,
}

#: Counting each walk-forward grid once per training window instead: the
#: covered call's 141 grid cells become 2,952 evaluations and the put credit
#: spread's 138 become 3,174.
PER_WINDOW_EXTRA = (2_952 - 141) + (3_174 - 138)

#: Conditioning splits, which tag cycles inside one fixed baseline.
CONDITIONING_SPLITS = 21

SIBLING_NARROW = sum(SIBLING_SEARCHES.values())
SIBLING_VARIANTS = SIBLING_NARROW + PER_WINDOW_EXTRA + CONDITIONING_SPLITS

#: The last day a vendor could supply for a span that runs to the present.
SPAN_END = date(2026, 9, 30)


def hurdle(n: int) -> float:
    """The t whose one-sided normal tail is the tail at t = 2 divided by ``n``."""
    return NORMAL.inv_cdf(1 - TAIL_AT_TWO / n)


def years(start: date, end: date) -> float:
    return (end - start).days / 365.25


def t_from_sharpe(sharpe: float, days: int) -> float:
    """An annualized Sharpe ratio over ``days`` trading days, as a t on the daily mean."""
    return sharpe * math.sqrt(days / 252)


N = sum(REPO_VARIANTS.values()) + SIBLING_VARIANTS
N_NARROW = sum(REPO_VARIANTS.values()) - ENTRY_34_SCANS + SIBLING_NARROW


#: Every one-time test on unread years that has run, as the document's table names
#: them: where each was written down first, the years it read, and its printed
#: results. The document says what a test needs to count and why others were left out.
UNREAD_TESTS_RUN = {
    # tests/test_equity_seasonals.py, the low and high readings of the missing members
    "Example 7.6": (
        "https://github.com/l3a0/quantitative-trading/issues/329",
        "Januaries of 2009 to 2026",
        (-4.96, 3.70),
    ),
    # tests/test_equity_seasonals.py
    "Example 7.7": (
        "https://github.com/l3a0/quantitative-trading/issues/336",
        "2009-01 to 2026-09",
        (-0.11,),
    ),
    # tests/test_low_beta_holdout.py
    "Entry 49": (
        "https://github.com/l3a0/quantitative-trading/issues/526",
        "2009-01 to 2026-04",
        (-0.4974,),
    ),
    # tests/test_usdcad_holdout.py
    "Entry 51": (
        "https://github.com/l3a0/quantitative-trading/issues/607",
        "2012-03-29 to 2026-10-12",
        (0.2670,),
    ),
    # trading-strategies docs/vol_premium.md:278-281, SPY and IWM
    "Sibling, selling puts": (
        "https://github.com/l3a0/trading-strategies/blob/7a26498/docs/prereg_vol_premium.md",
        "2010-12-01 to 2026-06-05",
        (0.09, 0.91),
    ),
    # trading-strategies docs/put_credit_spread_results.md, SPY and IWM
    "Sibling, selling put credit spreads": (
        "https://github.com/l3a0/trading-strategies/blob/7a26498/docs/prereg_put_credit_spread.md",
        "2014-12-01 to 2026-05-29",
        (-2.26, -2.51),
    ),
    # l3a0/ithildin-runtime issue 922, a Sharpe ratio and its bar rather than a t
    "`chan_bollinger`": (
        "https://github.com/l3a0/ithildin-runtime/issues/922",
        "2012-04-10 to 2026-09-03",
        (0.08, 0.40),
    ),
}

#: The count the next such test is judged at, itself included.
NEXT_TEST = len(UNREAD_TESTS_RUN) + 1

ROOT = Path(__file__).parents[1]
DOCUMENT = (ROOT / "docs" / "candidate-ranking.md").read_text("utf-8")


def flat(document: str) -> str:
    """The text on one line, so a sentence is found wherever it wraps."""
    return " ".join(document.split())


def table(document: str, title: str) -> list[list[str]]:
    """The cells of the table under ``title``, without its two head rows."""
    lines = document.split(f"**Table:** {title}", 1)[1].split("\n\n", 2)[1].splitlines()
    return [[cell.strip() for cell in line.strip("|").split("|")] for line in lines[2:]]


class TestTheUnreadTestCount:
    def test_the_next_test_is_the_eighth(self) -> None:
        assert len(UNREAD_TESTS_RUN) == 7
        assert NEXT_TEST == 8

    def test_the_document_gives_each_test_its_registration_years_and_results(self) -> None:
        rows = table(DOCUMENT, "The seven tests that count")
        assert len(rows) == len(UNREAD_TESTS_RUN)
        for row, (test, (where, span, results)) in zip(rows, UNREAD_TESTS_RUN.items(), strict=True):
            name, registered, tested, result = row
            assert name.startswith((f"{test},", f"{test} on "))
            assert f"]({where})" in registered
            if "/issues/" in where:
                assert f"issue {where.rsplit('/', 1)[1]}]" in registered
            assert tested == span
            found = re.findall(r"[−]?\d+\.\d+", result.split(" at 0.5 bp")[0])
            assert tuple(float(f.replace("−", "-")) for f in found) == results

    @pytest.mark.parametrize(
        ("document", "sentence"),
        [
            ("docs/candidate-ranking.md", "{Run} tests have run, so the next is the {nth} and"),
            ("docs/candidate-ranking.md", "which puts the next one's mark at {mark} rather than"),
            ("docs/candidate-ranking.md", "The next test's mark is {mark}."),
            (
                "docs/rule-search.md",
                "{Run} have run, so the next is the {nth} and its mark is {mark}.",
            ),
            ("docs/rule-search.md", "{Run} such tests have run in this repository,"),
            ("docs/rule-search.md", "The next is the {nth}, and its mark is {mark}."),
            ("README.md", "{Run} have, so the next one's mark is {mark}."),
        ],
    )
    def test_every_document_states_the_count_and_the_mark(
        self, document: str, sentence: str
    ) -> None:
        """A test that joins the list has to change each of these sentences too."""
        words = "zero one two three four five six seven eight nine ten eleven twelve".split()
        nths = "zeroth first second third fourth fifth sixth seventh eighth ninth tenth".split()
        filled = sentence.format(
            Run=words[len(UNREAD_TESTS_RUN)].capitalize(),
            nth=nths[NEXT_TEST],
            mark=f"{hurdle(NEXT_TEST):.2f}",
        )
        assert filled in flat((ROOT / document).read_text("utf-8"))

    def test_the_mark_by_what_is_counted(self) -> None:
        """The put wing and the put spread each read SPY and IWM."""
        run = len(UNREAD_TESTS_RUN)
        counts = {"seventh": run - 1, "eighth": run}
        counts |= {"tenth": run + 2, "eleventh": run + 3}
        rows = table(DOCUMENT, "The next test's mark, by what is counted")
        assert [nth for _, nth, _ in rows] == list(counts)
        for _, nth, mark in rows:
            assert mark == f"{hurdle(counts[nth] + 1):.2f}"

    @pytest.mark.parametrize(
        ("count", "sentence"),
        [
            (9, "and the other is the ninth, at {}."),
            (10, "the next would be the tenth, with a mark of {},"),
            (20, "The mark is {} at a twentieth test"),
            (50, "and {} at a fiftieth."),
        ],
    )
    def test_the_mark_at_other_counts(self, count: int, sentence: str) -> None:
        """Ten is the count the owner was told, and the list settles it at eight."""
        assert sentence.format(f"{hurdle(count):.2f}") in flat(DOCUMENT)

    def test_what_the_lower_mark_costs(self) -> None:
        """The chance a worthless rule passes, for the next test and for tests 8 to 50."""
        assert 1 / (1 - NORMAL.cdf(hurdle(NEXT_TEST))) == pytest.approx(350, abs=5)
        together = sum(1 - NORMAL.cdf(hurdle(n)) for n in range(NEXT_TEST, 51))
        assert together == pytest.approx(0.04, abs=0.005)
        ranking = flat(DOCUMENT)
        search = flat((ROOT / "docs" / "rule-search.md").read_text("utf-8"))
        assert 1 / (1 - NORMAL.cdf(hurdle(N))) == pytest.approx(1.0e7, rel=0.01)
        chance = "passes the eighth test about once in 350, "
        assert chance + "against once in about ten million at 5.200." in ranking
        assert chance + "rather than one in about ten million." in search
        for document in (ranking, search):
            assert "The eighth to the fiftieth together add about 4 in 100." in document

    def test_only_one_bound_of_the_seven_is_above_the_new_mark(self) -> None:
        """The high reading of Example 7.6, before costs. ``chan_bollinger`` is a ratio."""
        *with_a_t, (_, dates, (ratio, _)) = UNREAD_TESTS_RUN.values()
        printed = [t for _, _, results in with_a_t for t in results]
        assert [t for t in printed if t > hurdle(NEXT_TEST)] == [3.70]
        assert "Only one figure is above 2.77, the high bound of 3.70" in flat(DOCUMENT)
        span = years(*map(date.fromisoformat, dates.split(" to ")))
        assert ratio * math.sqrt(span) < hurdle(NEXT_TEST)


class TestTheVariantCount:
    def test_n_across_both_repositories(self) -> None:
        assert sum(REPO_VARIANTS.values()) == 221_302
        assert SIBLING_NARROW == 1_104
        assert SIBLING_VARIANTS == 6_972
        assert N == 228_274

    def test_entry_34s_scans_are_most_of_n(self) -> None:
        """The two scans chased the book's printed figures rather than an edge, and
        the counting rules count them anyway. Without them and with the sibling's
        narrow count, N falls by two orders of magnitude."""
        assert N_NARROW == 2_302

    def test_the_hurdle_at_each_count(self) -> None:
        assert TAIL_AT_TWO == pytest.approx(0.02275, abs=5e-6)
        assert hurdle(N) == pytest.approx(5.2000, abs=5e-5)
        assert hurdle(N_NARROW) == pytest.approx(4.2675, abs=5e-5)

    def test_the_hurdle_grows_with_n(self) -> None:
        """A check on ``hurdle`` itself: one look needs t = 2 and more looks need more."""
        assert hurdle(1) == pytest.approx(2.0, abs=1e-9)
        assert hurdle(10) < hurdle(100) < hurdle(N_NARROW) < hurdle(N)


#: Rows with an after-cost Sharpe ratio pinned at 5 bp a side, as ``(Sharpe
#: before costs, Sharpe after, trading days)``. Each after-cost figure is the
#: one with the first day's rebalance charged where the entry pins one, and
#: Entry 10's rule A is the notebook's own. Every row is 2006 except Entry 19's,
#: which is 2007 to 2011.
AFTER_COST_ROWS = {
    # tests/test_khandani_lo_small_caps.py, TestTheSmallCapFigures::test_opens
    "44b S&P 600 opens": (5.3052, 2.0257, 251),
    # tests/test_khandani_lo_mid_caps.py, TestTheControl
    "50d S&P 600 control opens": (4.5808, 1.6903, 251),
    # tests/test_khandani_lo.py, TestRuleAOnTheOpens::test_the_figures
    "10 rule A S&P 500 opens": (2.3818, 1.3997, 251),
    # tests/test_khandani_lo.py, TestRuleBOnTheOpens
    "10 rule B S&P 500 opens": (4.4202, 0.8293, 251),
    # tests/test_khandani_lo_mid_caps.py, TestTheMidCapFigures::test_opens
    "50b S&P 400 opens": (3.4533, 0.4884, 251),
    # tests/test_khandani_lo_book_two.py, TestBesideTheFirstBook::
    # test_the_first_books_rule_on_this_panel_and_window
    "19 row 10 S&P 500 closes": (1.2219, 0.3797, 1260),
    # tests/test_khandani_lo_mid_caps.py, TestTheControl
    "50c S&P 600 control closes": (3.5194, 0.0575, 251),
    # tests/test_khandani_lo_small_caps.py, TestTheSmallCapFigures::test_closes
    "44a S&P 600 closes": (3.4086, -0.3255, 251),
    # tests/test_khandani_lo_mid_caps.py, TestTheMidCapFigures::test_closes
    "50a S&P 400 closes": (2.0338, -1.4524, 251),
    # tests/test_khandani_lo.py, test_after_costs_with_both_quirks_removed
    "8 S&P 500 closes": (0.2510, -3.2337, 251),
}


class TestTheAfterCostRows:
    @pytest.mark.parametrize(
        ("row", "before", "after"),
        [
            ("44b S&P 600 opens", 5.2947, 2.0217),
            ("50d S&P 600 control opens", 4.5717, 1.6869),
            ("10 rule A S&P 500 opens", 2.3771, 1.3969),
            ("10 rule B S&P 500 opens", 4.4114, 0.8277),
            ("50b S&P 400 opens", 3.4464, 0.4874),
            ("19 row 10 S&P 500 closes", 2.7323, 0.8490),
            ("50c S&P 600 control closes", 3.5124, 0.0574),
            ("44a S&P 600 closes", 3.4018, -0.3249),
            ("50a S&P 400 closes", 2.0298, -1.4495),
            ("8 S&P 500 closes", 0.2505, -3.2273),
        ],
    )
    def test_each_sharpe_as_a_t(self, row: str, before: float, after: float) -> None:
        gross, net, days = AFTER_COST_ROWS[row]
        assert t_from_sharpe(gross, days) == pytest.approx(before, abs=5e-5)
        assert t_from_sharpe(net, days) == pytest.approx(after, abs=5e-5)

    def test_none_reaches_the_hurdle_and_one_reaches_two(self) -> None:
        """Of the rows measured before issue 777, only Entry 44's S&P 600 opens reach
        t = 2 after costs, on one year a search loaded."""
        reaching = [r for r, (_, s, d) in AFTER_COST_ROWS.items() if t_from_sharpe(s, d) >= 2]
        assert reaching == ["44b S&P 600 opens"]
        assert all(t_from_sharpe(s, d) < hurdle(N_NARROW) for _, s, d in AFTER_COST_ROWS.values())

    @pytest.mark.parametrize(
        ("row", "expected"),
        [
            ("44b S&P 600 opens", 6.6),
            ("50d S&P 600 control opens", 9.5),
            ("19 row 10 S&P 500 closes", 187.6),
        ],
    )
    def test_the_years_of_forward_data_each_would_need(self, row: str, expected: float) -> None:
        """If the in-sample Sharpe ratio held exactly, the years before t reaches t*."""
        _, sharpe, _ = AFTER_COST_ROWS[row]
        assert (hurdle(N) / sharpe) ** 2 == pytest.approx(expected, abs=0.05)


#: The fifteen rows of issue 777, as ``(Sharpe ratio before costs, after 5 bp a
#: side, days measured)``, each from ``TestAfterCosts`` in its entry's test file.
MEASURED = {
    "19 Example 4.4 opens": (4.713284, 2.5806, 1260),
    "18 short on gap": (1.785302, 1.6175, 1500),
    "32 Kalman EWA/EWC": (2.361162, 1.4971, 1500),
    "18 buy on gap": (1.537063, 1.3359, 1500),
    "23 Johansen EWA/EWC/IGE": (1.391310, 0.9766, 1500),
    "40 FSTX opening gap": (1.441620, 0.7868, 2000),
    "35 VX calendar B3": (1.457009, 1.1352, 889),
    "36 TU on lagged roll": (1.803348, 1.0647, 913),
    "34 CL calendar spread": (1.278216, 0.8667, 1164),
    "28 VX against ES": (1.393201, 1.2937, 449),
    "25 AUD.USD and CAD.USD": (1.610890, 1.0457, 612),
    "47 buy on gap under the VIX filter": (1.417425, 1.3777, 190),
    "46 drift run B1": (1.704460, 0.9237, 330),
    "12 drift": (1.490875, 0.8905, 330),
    "46 drift run A_U": (1.281504, 0.5759, 330),
}


#: The name ``chan.after_costs`` prints for each row of ``MEASURED``.
PRINTED = {
    "19 Example 4.4 opens": "Entry 19, Example 4.4",
    "18 short on gap": "Entry 18, short on gap",
    "32 Kalman EWA/EWC": "Entry 32, Kalman EWA and EWC",
    "18 buy on gap": "Entry 18, buy on gap",
    "23 Johansen EWA/EWC/IGE": "Entry 23, EWA, EWC and IGE",
    "40 FSTX opening gap": "Entry 40, FSTX",
    "35 VX calendar B3": "Entry 35, VX B3",
    "36 TU on lagged roll": "Entry 36, TU on the roll",
    "34 CL calendar spread": "Entry 34, CL calendar spread",
    "28 VX against ES": "Entry 28, VX against ES",
    "25 AUD.USD and CAD.USD": "Entry 25, AUD.USD and CAD.USD",
    "47 buy on gap under the VIX filter": "Entry 47, buy on gap under VIX",
    "46 drift run B1": "Entry 46, drift run B1",
    "12 drift": "Entry 12, drift",
    "46 drift run A_U": "Entry 46, drift run A_U",
}


def test_the_module_prints_the_measured_rows() -> None:
    """Every row's days and both ratios, each from its entry's committed sources."""
    rows = after_costs.measure()
    assert set(rows) == set(PRINTED.values())
    for name, (before, after, days) in MEASURED.items():
        row = rows[PRINTED[name]]
        assert len(row.daily) == days, name
        assert row.before == pytest.approx(before, abs=5e-7), name
        assert row.after == pytest.approx(after, abs=5e-5), name


class TestTheMeasuredRows:
    @pytest.mark.parametrize(
        ("row", "after"),
        [
            ("19 Example 4.4 opens", 5.77),
            ("18 short on gap", 3.95),
            ("32 Kalman EWA/EWC", 3.65),
            ("18 buy on gap", 3.26),
            ("23 Johansen EWA/EWC/IGE", 2.38),
            ("40 FSTX opening gap", 2.22),
            ("35 VX calendar B3", 2.13),
            ("36 TU on lagged roll", 2.03),
            ("34 CL calendar spread", 1.86),
            ("28 VX against ES", 1.73),
            ("25 AUD.USD and CAD.USD", 1.63),
            ("47 buy on gap under the VIX filter", 1.20),
            ("46 drift run B1", 1.06),
            ("12 drift", 1.02),
            ("46 drift run A_U", 0.66),
        ],
    )
    def test_each_sharpe_as_a_t(self, row: str, after: float) -> None:
        _, net, days = MEASURED[row]
        assert t_from_sharpe(net, days) == pytest.approx(after, abs=0.005)

    def test_the_screen_reads_the_same_figures(self) -> None:
        """Entry 47 is the exception. Its own ratio skips the days its filter leaves out."""
        differs = {row for row, m in MEASURED.items() if SCREEN[row][0] != m[1]}
        assert differs == {"47 buy on gap under the VIX filter"}
        assert all(SCREEN[row][1] for row in MEASURED)

    def test_only_example_4_4_clears_the_hurdle_and_only_on_a_loaded_span(self) -> None:
        """Its span is the second book's, so it fails the pass mark's third rule."""
        clearing = [r for r, (_, s, d) in MEASURED.items() if t_from_sharpe(s, d) >= hurdle(N)]
        assert clearing == ["19 Example 4.4 opens"]


def available(spans: tuple[tuple[date, date], ...]) -> float:
    """The years of every span no search loaded, joined into one holdout."""
    return sum(years(start, end) for start, end in spans)


def needed(sharpe: float, n: int = N) -> float:
    """The years over which ``sharpe`` held exactly would reach the hurdle at ``n``."""
    return (hurdle(n) / sharpe) ** 2


#: Spans on which no search in either repository computed a statistic, per
#: instrument or universe. A file read whole and cut before any statistic does
#: not spend its other years, the reading Entry 51's registered holdout used.
#: Each span starts the day after a search's last day, or on the day the
#: instrument began trading, and ends the day before a search's first day.
#: Spans outside every file held have to be bought.
#: iShares gives both funds an inception date of 1996-03-12, and this counts from
#: 1996-03-18, taken as their first trading day.
EWA_EWC_BEFORE = (date(1996, 3, 18), date(2006, 4, 25))
EWA_EWC_AFTER = (date(2012, 4, 10), SPAN_END)
#: Two public write-ups run the pair past 2012. One, a Kalman filter posted in
#: 2018, plots 2010 to 2018. The other, on QuantConnect, was seen only as a search
#: result that gives 2012 to 2021. Ruling 1 is read at its widest, so every year
#: from 2012-04-10 to 2021-12-31 is dropped.
EWA_EWC = (EWA_EWC_BEFORE, (date(2022, 1, 1), SPAN_END))
EWA_EWC_IGE = ((date(2001, 10, 22), date(2006, 4, 25)), (date(2012, 4, 10), SPAN_END))
TU = ((date(2012, 8, 14), SPAN_END),)
VX = ((date(2004, 3, 26), date(2004, 5, 31)), (date(2012, 5, 9), SPAN_END))
FSTX = ((date(1998, 6, 22), date(2004, 7, 6)), (date(2012, 5, 18), SPAN_END))
CL = ((date(1983, 3, 30), date(1986, 11, 2)), (date(2012, 8, 14), SPAN_END))
AUD_CAD = ((date(1983, 12, 12), date(2007, 7, 20)),)
#: Point-in-time S&P 500 members before Chan's file. Norgate's content table starts
#: its membership in March 1957. How far back opening prices reach is not
#: established. The ranking used 1967, from a forum post, until 2026-12-28.
SP500 = ((date(1957, 3, 4), date(1999, 11, 23)),)
SP500_FROM_1967 = ((date(1967, 1, 3), date(1999, 11, 23)),)
#: The same years from June 1992, when CRSP's own guide says its opening prices
#: resume after a gap from June 1962.
SP500_OPENS = ((date(1992, 6, 15), date(1999, 11, 23)),)
#: And from January 1990, when the VIX's history starts.
SP500_VIX = ((date(1990, 1, 2), date(1999, 11, 23)),)
#: The span's last day, the day fixed commissions ended, and the years that three
#: studies of early price reversals on the NYSE lie inside.
GAP_END = SP500[0][1]
MAY_DAY = date(1975, 5, 1)
#: The first day of the one example of an early open a Norgate employee has posted.
NORGATE_EXAMPLE = date(1985, 1, 31)
YEARS_OF_STUDIES = years(date(1982, 1, 1), date(1989, 12, 31))
#: And outside Bernard and Thomas's drift sample, 1974 to 1986, which is a different
#: rule on the same effect.
SP500_DRIFT = (
    (date(1957, 3, 4), date(1973, 12, 31)),
    (date(1987, 1, 1), date(1999, 11, 23)),
)
#: The S&P 600 from its launch to Chan's file. 1999-11 on is in the Alpha
#: Vantage cross-section, survivors only. The years before have to be bought.
SP600 = ((date(1994, 10, 28), date(2004, 1, 14)),)
#: The S&P 400 from its launch, either side of Entry 50's year, and before the
#: sibling's intraday archive starts in 2016.
SP400 = ((date(1991, 6, 19), date(2005, 11, 30)), (date(2007, 1, 1), date(2015, 12, 31)))
#: The owner ruled on 2026-10-28 that a span inside a rule's published record
#: does not count. Lo and MacKinlay published the contrarian weighting on weekly
#: CRSP returns from 1962-07-06 to 1987-12-31, and Khandani and Lo ran it on
#: daily returns from 1995-01 to 2007-08. Jegadeesh and Titman ran the same
#: weights on weekly returns from 1963 to 1990. The reversal rows keep what lies
#: outside all three.
SP500_REVERSAL = ((date(1991, 1, 1), date(1994, 12, 31)),)
SP600_REVERSAL = ((date(1994, 10, 28), date(1994, 12, 31)),)
SP400_REVERSAL = ((date(1991, 6, 19), date(1994, 12, 31)), (date(2007, 9, 1), date(2015, 12, 31)))
#: Open Source Asset Pricing publishes MomSeasonShort's returns from 1927. The
#: ranking reads the same ruling as covering that series, so its years before
#: 1965 lie inside a published record.
MOM_SEASON: tuple[tuple[date, date], ...] = ()
NATURAL_GAS = ((date(1990, 4, 3), date(1993, 12, 19)), (date(2024, 4, 6), SPAN_END))
#: Gasoline before Entry 11's fill test reads April 1994, in a committed EIA file.
GASOLINE = ((date(1985, 1, 2), date(1994, 3, 31)), (date(2024, 4, 6), SPAN_END))
#: Option chains before the sibling's first search day, to be bought. SPY's
#: options listed in January 2005. The sibling's SPY walk-forward at b440deb
#: trained on chains from 2008-01-02, before the era clip arrived. The sibling
#: fetched IWM's from 2010-12-01. IWM's span starts at the fund's launch, an
#: upper bound for its options.
SPY_CHAINS = ((date(2005, 1, 10), date(2007, 12, 31)),)
IWM_CHAINS = ((date(2000, 5, 26), date(2010, 11, 30)),)
USD_CAD = ((date(1971, 1, 4), date(2007, 7, 21)),)
NVDA_BARS = ((date(1999, 1, 22), date(2015, 12, 31)),)

#: ``(Sharpe ratio, whether it is after costs at 5 bp a side, spans)``. A gross
#: Sharpe ratio is an upper bound on the after-cost one, so a gross row whose
#: years available fall short of the years needed fails whatever its cost.
SCREEN = {
    # Entry 32, tests/test_kalman_hedge.py
    "32 Kalman EWA/EWC": (1.4971, True, EWA_EWC),
    # Entry 25, tests/test_aud_cad_johansen.py, AUD floating from 1983-12-12
    "25 AUD.USD and CAD.USD": (1.0457, True, AUD_CAD),
    # Entry 36, tests/test_roll_momentum.py
    "36 TU on lagged roll": (1.0647, True, TU),
    # Entry 40, tests/test_opening_gap.py
    "40 FSTX opening gap": (0.7868, True, FSTX),
    # Entry 23, tests/test_etf_cointegration.py
    "23 Johansen EWA/EWC/IGE": (0.9766, True, EWA_EWC_IGE),
    # Entry 35, tests/test_vx_calendar_spread.py, B3
    "35 VX calendar B3": (1.1352, True, VX),
    # Entry 28, tests/test_vx_es.py
    "28 VX against ES": (1.2937, True, VX),
    # Entry 34, tests/test_calendar_spread_reversion.py
    "34 CL calendar spread": (0.8667, True, CL),
    # Entry 19, tests/test_khandani_lo_book_two.py, Examples 4.4 and 4.3
    "19 Example 4.4 opens": (2.5806, True, SP500_REVERSAL),
    "19 Example 4.3 closes": (1.259478, False, SP500_REVERSAL),
    # Entry 18, tests/test_buy_on_gap.py
    "18 buy on gap": (1.3359, True, SP500),
    "18 short on gap": (1.6175, True, SP500),
    # Entry 47, tests/test_vix_filter.py, with its idle days counted, since the
    # span it is held against is calendar years
    "47 buy on gap under the VIX filter": (0.4898, True, SP500_VIX),
    # Entry 46, tests/test_pead_rerun.py, its lowest and highest runs before costs, and Entry 12
    "46 drift run A_U": (0.5759, True, SP500),
    "46 drift run B1": (0.9237, True, SP500),
    "12 drift": (0.8905, True, SP500),
    # Entry 31, tests/test_cl_reversal_momentum.py
    "31 CL reversal and momentum": (1.100368, False, CL),
    # Entry 33, tests/test_tu_momentum.py
    "33 TU momentum": (1.041462, False, TU),
    # Entry 41, tests/test_vx_es.py, with no cost at all
    "41 VX against ES on roll": (1.030894, False, VX),
    # Entry 52, measured below from the committed vintage
    "52 MomSeasonShort": (0.8096, False, MOM_SEASON),
    # Entry 11, natural gas 1994 to 2008, one ratio per yearly trade,
    # tests/test_commodity_seasonals.py
    "11 natural gas seasonal": (1.0008, False, NATURAL_GAS),
    # Entry 11, gasoline, tests/test_commodity_seasonals.py
    "11 gasoline seasonal": (0.7764, False, GASOLINE),
    # Entry 22, tests/test_usdcad_mean_reversion.py
    "22 USD.CAD linear mean reversion": (0.1188463477, False, USD_CAD),
    # Entry 13, tests/test_pca_factor.py
    "13 PCA factor model": (0.5787, False, SP600),
    # Entry 30, tests/test_aud_cad_rollover.py
    "30 AUD.CAD with rollover": (0.5418018005, False, AUD_CAD),
    # trading-strategies data/gen_ledger.jsonl:62, at a 1 bp hedge
    "sibling generative 0.05 delta call": (0.688, False, SPY_CHAINS),
    # After costs, from AFTER_COST_ROWS, and Entry 10's unfilled rule A,
    # tests/test_khandani_lo.py, TestRuleAOnTheOpens::test_without_the_forward_fill
    "44b S&P 600 opens": (2.0257, True, SP600_REVERSAL),
    "50d S&P 600 control opens": (1.6903, True, SP600_REVERSAL),
    "10 rule A S&P 500 opens": (1.3997, True, SP500_REVERSAL),
    "10 rule A without the fill": (1.0335, True, SP500_REVERSAL),
    # tests/test_khandani_lo.py, TestWhyRuleAKeepsMoreAfterCosts::test_each_step_on_the_opens
    "10 step one from rule B to rule A": (1.0149, True, SP500_REVERSAL),
    "10 step two from rule B to rule A": (1.0307, True, SP500_REVERSAL),
    "10 step three from rule B to rule A": (1.0314, True, SP500_REVERSAL),
    "10 rule B S&P 500 opens": (0.8293, True, SP500_REVERSAL),
    "19 row 10 S&P 500 closes": (0.3797, True, SP500_REVERSAL),
    "50b S&P 400 opens": (0.4884, True, SP400_REVERSAL),
    "50c S&P 600 control closes": (0.0575, True, SP600_REVERSAL),
}


#: Rows pinned as a t rather than a Sharpe ratio, as ``(t, years it was
#: measured over, spans)``. Held exactly, a t of t over Y years reaches t* after
#: Y (t* / t)² years.
T_SCREEN = {
    # Entry 7, Example 7.6 on IJR survivors, 18 Januaries, before costs
    "7 January effect on survivors": (1.15, 18.0, SP600),
    # Entry 7, the registered point-in-time run's high bound, before costs
    "7 January effect, high bound": (3.70, 18.0, SP600),
    # Entry 14, WML's plain t over 83 months
    "14 momentum factor": (0.4505, 83 / 12, SP500),
    # Entry 48, the two ceilings' gap over 83 months
    "48 low beta, first ceiling": (1.0715, 83 / 12, SP500),
    "48 low beta, second ceiling": (1.2111, 83 / 12, SP500),
    # Entry 51, the registered holdout, before costs
    "51 USD/CAD after 2012": (0.2670, years(date(2012, 3, 29), date(2026, 10, 12)), USD_CAD),
    # trading-strategies docs/explorations.md:699, the daily t, no hedge cost
    # its +1.25 is the arm on the registered span, from 2010-12-01
    "sibling covered call in R": (1.25, years(date(2010, 12, 1), date(2026, 6, 5)), SPY_CHAINS),
    # trading-strategies docs/explorations.md:403-410
    "sibling Gap G combination": (1.54, years(date(2010, 12, 1), date(2026, 6, 5)), SPY_CHAINS),
    # trading-strategies docs/vol_premium.md:278-281 and :323-326, at 0.5 bp
    "sibling put wing on IWM": (0.91, years(date(2010, 12, 1), date(2026, 6, 5)), IWM_CHAINS),
    "sibling straddle on IWM": (1.28, years(date(2010, 12, 1), date(2026, 6, 5)), IWM_CHAINS),
    # trading-strategies docs/explorations.md:99-111, gross
    "sibling NVDA continuation": (0.03, years(date(2022, 1, 1), date(2026, 6, 5)), NVDA_BARS),
}


#: The rows of the screen, among those with the years at 2.77, that trade US stocks at the open.
TRADES_AT_THE_OPEN = {
    "18 short on gap",
    "18 buy on gap",
    "46 drift run B1",
    "46 drift run A_U",
    "12 drift",
    "19 Example 4.4 opens",
    "10 rule A S&P 500 opens",
}


def since_1992(spans: tuple[tuple[date, date], ...]) -> tuple[tuple[date, date], ...]:
    """The part of each span with opening prices CRSP is documented to hold."""
    first = SP500_OPENS[0][0]
    return tuple((max(start, first), end) for start, end in spans if end > first)


def needed_from_t(t: float, measured_years: float, n: int = N) -> float:
    return measured_years * (hurdle(n) / t) ** 2


def reaching(n: int, after_costs: bool) -> list[str]:
    """The rows whose years available reach the years needed at ``n``."""
    return sorted(
        row
        for row, (sharpe, net, spans) in SCREEN.items()
        if net is after_costs and sharpe > 0 and available(spans) >= needed(sharpe, n)
    )


class TestTheScreen:
    @pytest.mark.parametrize(
        ("row", "years_available", "years_needed"),
        [
            ("32 Kalman EWA/EWC", 14.85, 12.06),
            ("25 AUD.USD and CAD.USD", 23.60, 24.73),
            ("36 TU on lagged roll", 14.13, 23.85),
            ("40 FSTX opening gap", 20.41, 43.68),
            ("23 Johansen EWA/EWC/IGE", 18.98, 28.35),
            ("35 VX calendar B3", 14.57, 20.98),
            ("28 VX against ES", 14.57, 16.16),
            ("34 CL calendar spread", 17.72, 36.00),
            ("19 Example 4.4 opens", 4.00, 4.06),
            ("19 Example 4.3 closes", 4.00, 17.05),
            ("18 buy on gap", 42.72, 15.15),
            ("18 short on gap", 42.72, 10.34),
            ("47 buy on gap under the VIX filter", 9.89, 112.71),
            ("46 drift run A_U", 42.72, 81.53),
            ("46 drift run B1", 42.72, 31.69),
            ("12 drift", 42.72, 34.10),
            ("31 CL reversal and momentum", 17.72, 22.33),
            ("33 TU momentum", 14.13, 24.93),
            ("41 VX against ES on roll", 14.57, 25.44),
            ("52 MomSeasonShort", 0.00, 41.25),
            ("11 natural gas seasonal", 6.20, 27.00),
            ("11 gasoline seasonal", 11.72, 44.86),
            ("22 USD.CAD linear mean reversion", 36.54, 1914.39),
            ("13 PCA factor model", 9.21, 80.74),
            ("30 AUD.CAD with rollover", 23.60, 92.11),
            ("sibling generative 0.05 delta call", 2.97, 57.12),
            ("44b S&P 600 opens", 0.18, 6.59),
            ("50d S&P 600 control opens", 0.18, 9.46),
            ("10 rule A S&P 500 opens", 4.00, 13.80),
            ("10 rule A without the fill", 4.00, 25.32),
            ("10 step one from rule B to rule A", 4.00, 26.25),
            ("10 step two from rule B to rule A", 4.00, 25.45),
            ("10 step three from rule B to rule A", 4.00, 25.42),
            ("10 rule B S&P 500 opens", 4.00, 39.32),
            ("19 row 10 S&P 500 closes", 4.00, 187.55),
            ("50b S&P 400 opens", 11.87, 113.36),
            ("50c S&P 600 control closes", 0.18, 8178.35),
        ],
    )
    def test_each_rows_years_available_and_needed(
        self, row: str, years_available: float, years_needed: float
    ) -> None:
        sharpe, _, spans = SCREEN[row]
        assert available(spans) == pytest.approx(years_available, abs=0.005)
        assert needed(sharpe) == pytest.approx(years_needed, abs=0.005)

    def test_no_row_still_waits_for_an_after_cost_figure(self) -> None:
        """Every row whose figure before costs has the years was measured after them."""
        assert reaching(N, after_costs=False) == []

    def test_five_rows_have_the_years_after_costs(self) -> None:
        assert reaching(N, after_costs=True) == [
            "12 drift",
            "18 buy on gap",
            "18 short on gap",
            "32 Kalman EWA/EWC",
            "46 drift run B1",
        ]

    def test_the_approved_ratio_puts_the_short_gap_rule_first(self) -> None:
        """Years available over years needed, the order the owner approved."""
        ratios = {
            row: available(SCREEN[row][2]) / needed(SCREEN[row][0])
            for row in reaching(N, after_costs=True)
        }
        assert sorted(ratios, key=ratios.get, reverse=True) == [
            "18 short on gap",
            "18 buy on gap",
            "46 drift run B1",
            "12 drift",
            "32 Kalman EWA/EWC",
        ]
        assert ratios == pytest.approx(
            {
                "18 short on gap": 4.13,
                "18 buy on gap": 2.82,
                "46 drift run B1": 1.35,
                "12 drift": 1.25,
                "32 Kalman EWA/EWC": 1.23,
            },
            abs=0.005,
        )

    @pytest.mark.parametrize(
        ("ratio", "dropped", "back_to"),
        [
            (1.6175, 0.0, date(1989, 7, 1)),
            (1.6175, YEARS_OF_STUDIES, date(1981, 7, 1)),
            (1.3359, 0.0, date(1984, 9, 1)),
            (1.3359, YEARS_OF_STUDIES, date(1976, 9, 1)),
            (0.9237, 0.0, date(1968, 3, 1)),
            (0.8905, 0.0, date(1965, 10, 1)),
        ],
    )
    def test_how_far_back_a_row_needs_opening_prices(self, ratio, dropped, back_to) -> None:
        """The last month whose first day leaves enough years: the short gap rule, the
        same without 1982 to 1989, the buy side both ways, drift run B1 and Entry 12."""
        month_later = (back_to.replace(day=28) + timedelta(days=5)).replace(day=1)
        need = needed(ratio) + dropped
        assert years(back_to, GAP_END) >= need > years(month_later, GAP_END)

    @pytest.mark.parametrize(
        ("row", "eighth", "sixteenth", "from_1975", "from_1985"),
        [
            ("short, no commission", 1.3341, 1.5643, 0.94, 0.53),
            ("short, 1 bp", 1.2984, 1.5299, 0.91, 0.48),
            ("short, 8 bp", 1.0440, 1.2831, 0.54, 0.15),
            ("short, 9 bp", 1.0070, 1.2471, 0.46, 0.12),
            ("short, 12 bp", 0.8953, 1.1381, 0.26, 0.05),
            ("short, 66 bp", -1.1829, -0.9457, 0.00, 0.00),
            ("buy, no commission", 1.1049, 1.3260, 0.65, 0.21),
            ("buy, 12 bp", 0.5875, 0.8217, 0.01, 0.00),
            ("buy, 66 bp", -1.7129, -1.4800, 0.00, 0.00),
        ],
    )
    def test_the_gap_rules_with_an_exit_at_the_closing_print(
        self, row, eighth, sixteenth, from_1975, from_1985
    ) -> None:
        """Opens from May 1975 and from 1985-01-31, the date of Norgate's example, with
        the ratios ``tests/test_buy_on_gap.py`` pins at each commission."""
        for start, chance in ((MAY_DAY, from_1975), (NORGATE_EXAMPLE, from_1985)):
            span, eighths = years(start, GAP_END), years(start, date(1997, 6, 23))
            ratio = (eighth * eighths + sixteenth * (span - eighths)) / span
            odds = NORMAL.cdf(ratio * math.sqrt(span) - hurdle(N))
            assert odds == pytest.approx(chance, abs=0.005)

    def test_the_short_gap_rule_at_5_bp_with_opens_from_1985(self) -> None:
        """If the ratio held exactly, if half of it did, and without the years to the end
        of 1989, when the reversal studies stop."""
        span = years(NORGATE_EXAMPLE, GAP_END)
        assert span == pytest.approx(14.81, abs=0.005)
        assert needed(1.6175) < span < needed(1.3359)
        odds = [NORMAL.cdf(k * 1.6175 * math.sqrt(span) - hurdle(N)) for k in (1, 0.5)]
        assert odds == pytest.approx([0.85, 0.02], abs=0.005)
        after = years(date(1990, 1, 1), GAP_END)
        assert after == pytest.approx(9.89, abs=0.005) and after < needed(1.6175)
        assert NORMAL.cdf(1.6175 * math.sqrt(after) - hurdle(N)) == pytest.approx(0.46, abs=0.005)

    def test_the_years_the_gap_rules_have_after_fixed_commissions(self) -> None:
        span = years(MAY_DAY, GAP_END)
        assert years(SP500[0][0], date(1975, 4, 30)) == pytest.approx(18.15, abs=0.005)
        assert span == pytest.approx(24.56, abs=0.005)
        assert available(SP500) - YEARS_OF_STUDIES == pytest.approx(34.72, abs=0.005)
        assert hurdle(N) / math.sqrt(span) == pytest.approx(1.05, abs=0.005)
        at_5_bp = [NORMAL.cdf(s * math.sqrt(span) - hurdle(N)) for s in (1.6175, 1.6175 / 2)]
        assert at_5_bp == pytest.approx([1.00, 0.12], abs=0.005)

    def test_the_kalman_row_on_its_decimal_years_alone(self) -> None:
        """At 5 bp, then at half of a two-cent and a one-cent spread."""
        decimals = available(((date(2001, 1, 29), EWA_EWC_BEFORE[1]), EWA_EWC[1]))
        assert decimals == pytest.approx(9.98, abs=0.005)
        needs = [needed(s) for s in (1.4971, 1.5360, 1.9574)]
        assert needs == pytest.approx([12.06, 11.46, 7.06], abs=0.01)
        chances = [
            NORMAL.cdf(s * math.sqrt(decimals) - hurdle(N)) for s in (1.4971, 1.5360, 1.9574)
        ]
        assert chances == pytest.approx([0.32, 0.36, 0.84], abs=0.005)

    def test_the_gap_rows_need_opening_prices_before_1992(self) -> None:
        assert available(SP500_OPENS) == pytest.approx(7.44, abs=0.005)
        assert available(SP500_OPENS) < needed(1.6175) < needed(1.3359)
        assert available(SP500_OPENS) > needed(1.3359, NEXT_TEST) > needed(1.6175, NEXT_TEST)

    def test_what_the_kalman_row_turns_on(self) -> None:
        """It stands with every year either write-up could cover dropped, and with
        a 1996 to 2009 study of country-fund pairs dropped alone. It falls if both are."""
        need = needed(1.4971)
        assert need == pytest.approx(12.06, abs=0.005)
        assert available((EWA_EWC_BEFORE, EWA_EWC_AFTER)) == pytest.approx(24.57, abs=0.005)
        assert available((EWA_EWC_AFTER,)) == pytest.approx(14.47, abs=0.005) and need < 14.47
        assert available(EWA_EWC[1:]) == pytest.approx(4.74, abs=0.005)

    def test_the_least_sharpe_ratio_the_kalman_span_can_pass(self) -> None:
        """And with one-minute bars alone, which start in January 2000."""
        minutes = ((date(2000, 1, 3), date(2006, 4, 25)), EWA_EWC[1])
        assert hurdle(N) / math.sqrt(available(EWA_EWC)) == pytest.approx(1.35, abs=0.005)
        assert available(minutes) == pytest.approx(11.05, abs=0.005)
        assert hurdle(N) / math.sqrt(available(minutes)) == pytest.approx(1.56, abs=0.005)

    def test_the_chance_the_kalman_holdout_passes(self) -> None:
        """If the edge held exactly, and if half of it did."""
        root = math.sqrt(available(EWA_EWC))
        chance = [NORMAL.cdf(k * 1.4971 * root - hurdle(N)) for k in (1, 0.5)]
        assert chance == pytest.approx([0.72, 0.01], abs=0.005)

    def test_the_ratio_that_gives_the_kalman_holdout_four_chances_in_five(self) -> None:
        """At 1.35 it passes half the time, so 1.35 is where the odds turn."""
        ratio = (hurdle(N) + NORMAL.inv_cdf(0.8)) / math.sqrt(available(EWA_EWC))
        assert ratio == pytest.approx(1.57, abs=0.005)

    def test_the_late_close_run_does_not_move_the_hurdle(self) -> None:
        """Holding Entry 32 a close late adds to N, and a handful of variants cannot
        move the hurdle at the precision given."""
        assert hurdle(N + 20) == pytest.approx(hurdle(N), abs=5e-5)

    def test_the_roll_charge_decides_the_tu_row_and_not_the_vx_row(self) -> None:
        """Without the rolls, TU reads 1.4134 and VX against ES 1.3576."""
        assert needed(1.0647) > available(TU) >= needed(1.4134)
        assert needed(1.4134) == pytest.approx(13.54, abs=0.005)
        assert needed(1.3576) == pytest.approx(14.67, abs=0.005)
        assert needed(1.3576) > available(VX)

    def test_what_the_published_records_decide(self) -> None:
        """Example 4.4 had 7.00 years before Jegadeesh and Titman's sample was read.
        Both drift rows fall if Bernard and Thomas's sample counts against them."""
        assert years(date(1988, 1, 1), date(1994, 12, 31)) >= needed(2.5806)
        assert available(SP500_REVERSAL) < needed(2.5806)
        assert available(SP500_DRIFT) == pytest.approx(29.72, abs=0.005)
        assert available(SP500) >= needed(0.8905) > needed(0.9237) > available(SP500_DRIFT)

    @pytest.mark.parametrize(
        ("row", "years_available", "years_needed"),
        [
            ("7 January effect on survivors", 9.21, 368.03),
            ("7 January effect, high bound", 9.21, 35.55),
            ("14 momentum factor", 42.72, 921.53),
            ("48 low beta, first ceiling", 42.72, 162.90),
            ("48 low beta, second ceiling", 42.72, 127.51),
            ("51 USD/CAD after 2012", 36.54, 5514.21),
            ("sibling covered call in R", 2.97, 268.41),
            ("sibling Gap G combination", 2.97, 176.84),
            ("sibling put wing on IWM", 10.51, 506.44),
            ("sibling straddle on IWM", 10.51, 255.97),
            ("sibling NVDA continuation", 16.94, 132926.00),
        ],
    )
    def test_each_row_pinned_as_a_t(
        self, row: str, years_available: float, years_needed: float
    ) -> None:
        t, measured, spans = T_SCREEN[row]
        assert available(spans) == pytest.approx(years_available, abs=0.005)
        assert needed_from_t(t, measured) == pytest.approx(years_needed, abs=0.005)

    def test_no_row_pinned_as_a_t_has_the_years(self) -> None:
        assert all(available(sp) < needed_from_t(t, y) for t, y, sp in T_SCREEN.values())

    def test_the_published_record_leaves_the_reversal_rows_too_few_years(self) -> None:
        """Before the ruling, Entry 44 had 9.21 years and Entry 10 32.89, each
        enough. Outside the three published samples, neither
        has the years any of its readings needs."""
        assert available(SP600) == pytest.approx(9.21, abs=0.005)
        assert available(SP500_FROM_1967) == pytest.approx(32.89, abs=0.005)
        assert needed(2.0257) <= available(SP600)
        assert needed(1.0149) <= available(SP500_FROM_1967)
        assert available(SP600_REVERSAL) == pytest.approx(0.18, abs=0.005)
        assert available(SP500_REVERSAL) == pytest.approx(4.00, abs=0.005)
        assert available(SP600_REVERSAL) < needed(2.0257)
        assert available(SP500_REVERSAL) < needed(1.3997)

    def test_the_cl_row_turned_on_joining_spans(self) -> None:
        """Before costs, after 2012 alone fell short and the joined spans did not.
        After costs neither is enough."""
        assert available(CL[1:]) < needed(1.278216) <= available(CL) < needed(0.8667)

    def test_a_negative_sharpe_ratio_never_reaches(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Squaring hides the sign, so a losing rule with years enough would
        otherwise read as one a holdout could pass."""
        losing = {"losing rule": (-4.0, True, SP500)}
        monkeypatch.setattr(sys.modules[__name__], "SCREEN", losing)
        assert available(SP500) >= needed(-4.0)
        assert reaching(N, after_costs=True) == []

    def test_the_rows_with_the_years_at_the_next_tests_mark(self) -> None:
        """Every row the document lists, in the owner's order, cell by cell."""
        rows = {row: available(sp) / needed(s, NEXT_TEST) for row, (s, _, sp) in SCREEN.items()}
        found = sorted(
            reaching(NEXT_TEST, True) + reaching(NEXT_TEST, False), key=rows.get, reverse=True
        )
        assert [row for row in found if not SCREEN[row][1]] == [
            "31 CL reversal and momentum",
            "41 VX against ES on roll",
            "33 TU momentum",
        ]
        printed = table(DOCUMENT, "The rows of the screen with enough unread years at 2.77")
        assert len(printed) == len(found) == 18
        assert "**Eighteen rows of [the screen]" in DOCUMENT
        assert len(reaching(NEXT_TEST, True)) == 15
        assert "Fifteen of them do so after costs" in flat(DOCUMENT)
        enough_late = 0
        for (name, sharpe, net, had, need, ratio, late), row in zip(printed, found, strict=True):
            value, after_costs_too, spans = SCREEN[row]
            assert name.startswith(f"Entry {row.split()[0]},")
            assert float(sharpe) == value
            assert (net == "yes") is after_costs_too
            assert had == f"{available(spans):.2f}"
            assert need == f"{needed(value, NEXT_TEST):.2f}"
            assert ratio == f"{rows[row]:.2f}"
            later = rows[row]
            if row in TRADES_AT_THE_OPEN:
                later = available(since_1992(spans)) / needed(value, NEXT_TEST)
            assert late == (f"{later:.2f}" if row in TRADES_AT_THE_OPEN else "same")
            enough_late += later >= 1
        assert enough_late == 14
        assert "**Fourteen of the eighteen keep enough years" in DOCUMENT

    def test_no_new_row_has_even_odds_at_half_its_ratio(self) -> None:
        """Half a Sharpe ratio needs four times the years. The five rows that had the
        years at 5.200 are left out, and the largest of the rest is Example 4.4."""
        had = set(reaching(N, True))
        new = set(reaching(NEXT_TEST, True) + reaching(NEXT_TEST, False)) - had
        ratios = {r: available(SCREEN[r][2]) / needed(SCREEN[r][0], NEXT_TEST) for r in new}
        assert len(had) == 5 and len(new) == 13
        assert max(ratios, key=ratios.get) == "19 Example 4.4 opens"
        assert max(ratios.values()) < 4

    def test_the_rows_pinned_as_a_t_at_the_next_tests_mark(self) -> None:
        found = [
            r
            for r, (t, y, sp) in T_SCREEN.items()
            if available(sp) >= needed_from_t(t, y, NEXT_TEST)
        ]
        assert found == ["48 low beta, second ceiling"]
        t, measured, _ = T_SCREEN[found[0]]
        assert needed_from_t(t, measured, NEXT_TEST) == pytest.approx(36.06, abs=0.005)

    def test_the_kalman_and_gap_rules_at_the_next_tests_mark(self) -> None:
        """The commission that leaves the short gap rule even odds, read off a straight
        line between the 12 and 66 bp ratios ``tests/test_buy_on_gap.py`` pins."""
        root = math.sqrt(available(EWA_EWC))
        chance = [NORMAL.cdf(k * 1.4971 * root - hurdle(NEXT_TEST)) for k in (1, 0.5)]
        assert chance == pytest.approx([1.00, 0.55], abs=0.005)
        span, eighths = years(MAY_DAY, GAP_END), years(MAY_DAY, date(1997, 6, 23))

        def blend(eighth: float, sixteenth: float) -> float:
            return (eighth * eighths + sixteenth * (span - eighths)) / span

        at_12, at_66 = blend(0.8953, 1.1381), blend(-1.1829, -0.9457)
        even = hurdle(NEXT_TEST) / math.sqrt(span)
        assert 12 + 54 * (at_12 - even) / (at_12 - at_66) == pytest.approx(21, abs=0.5)

    def test_the_forward_years_table(self) -> None:
        rows = {
            "Entry 19, Example 4.4": "19 Example 4.4 opens",
            "Entry 44, S&P 600 at the open": "44b S&P 600 opens",
            "Entry 50, rebuilt S&P 600 at the open": "50d S&P 600 control opens",
            "Entry 18, short on gap": "18 short on gap",
            "Entry 32, Kalman EWA and EWC": "32 Kalman EWA/EWC",
            "Entry 18, buy on gap": "18 buy on gap",
            "Entry 19, row 10": "19 row 10 S&P 500 closes",
        }
        printed = table(DOCUMENT, "Years of forward data each row needs")
        assert [name for name, _, _ in printed] == list(rows)
        for name, sharpe, now in printed:
            value = SCREEN[rows[name]][0]
            assert (sharpe, now) == (str(value), f"{needed(value):.1f}")
        assert needed(1.0, NEXT_TEST) / needed(1.0) == pytest.approx(0.28, abs=0.005)
        assert "would need 28 percent of the years above" in flat(DOCUMENT)

    def test_what_the_narrow_hurdle_adds(self) -> None:
        assert reaching(N_NARROW, after_costs=False) == ["31 CL reversal and momentum"]
        added = set(reaching(N_NARROW, after_costs=True)) - set(reaching(N, after_costs=True))
        assert added == {
            "19 Example 4.4 opens",
            "25 AUD.USD and CAD.USD",
            "28 VX against ES",
            "35 VX calendar B3",
        }

    def test_the_narrow_hurdle_lets_opens_from_1992_test_the_short_gap_rule(self) -> None:
        assert needed(1.6175, N_NARROW) < available(SP500_OPENS) < needed(1.3359, N_NARROW)


class TestTheCrossSectionalMomentumRow:
    def test_its_sharpe_over_every_day_the_script_trades_is_negative(self) -> None:
        """Entry 17 pins three windows. Over all their days, 2007-05-15 to
        2012-04-24, the script's own reading loses, so no span can rescue it."""
        values = cross_sectional_momentum.read_closes()[1]
        days = pd.DatetimeIndex(values.index)
        daily = cross_sectional_momentum.script_as_printed(values.to_numpy(dtype=float))
        inside = (days >= pd.Timestamp("2007-05-15")) & (days <= pd.Timestamp("2012-04-24"))
        r = daily[inside]
        assert len(r) == 1247
        sharpe = np.sqrt(252) * cross_sectional_momentum.smartmean(r)
        sharpe /= cross_sectional_momentum.smartstd_book_two(r)
        assert sharpe == pytest.approx(-0.4800, abs=5e-5)


class TestTheSeasonalMomentumRow:
    def test_its_gross_sharpe_over_the_span_entry_52_read(self) -> None:
        _, series = long_short_returns("MomSeasonShort")
        loaded = series[series.index >= "1965-01-01"] / 100
        assert len(loaded) == 720
        sharpe = loaded.mean() / loaded.std() * math.sqrt(12)
        assert sharpe == pytest.approx(0.8096, abs=5e-5)

    def test_the_ruling_leaves_it_no_unloaded_span(self) -> None:
        """The screen's row uses this figure, so this pins the link between them.
        Before the ruling, 1927 to 1964 gave 38.00 years, short of 41.25 even
        before costs."""
        assert SCREEN["52 MomSeasonShort"][0] == 0.8096
        assert available(MOM_SEASON) == 0
        assert years(date(1927, 1, 1), date(1964, 12, 31)) < needed(0.8096)
