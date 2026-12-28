"""Pins for the figures ``docs/rule-search.md`` derives rather than quotes.

The search of issue 848 loaded no price and computed no candidate's return. It
read published figures and did arithmetic on them: the Sharpe ratio a span of
unread years would need, the odds of a pass, and what a published ratio leaves
once a cost is charged. This file is the authority for that arithmetic.

Each published input is copied from its source, which the document links. No
test here can notice a wrong copy.

The two pass marks, the counts behind them and the last day a vendor could supply
come from ``tests/test_candidate_ranking.py``, so a change there fails here.
``hurdle(N)`` is the mark for years already searched, and ``hurdle(NEXT_TEST)`` the
mark for the next one-time test on unread years.
"""

from __future__ import annotations

import csv
import hashlib
import math
import statistics
from datetime import date
from pathlib import Path

import pytest

from tests.test_candidate_ranking import (
    NEXT_TEST,
    NORMAL,
    SCREEN,
    SPAN_END,
    N,
    available,
    flat,
    hurdle,
    needed,
    table,
    years,
)

#: The day US shares finished moving to decimal prices.
DECIMALS = date(2001, 1, 29)


def required(span: float, bar: float, odds: float = 0.5) -> float:
    """The Sharpe ratio that passes ``bar`` on ``span`` years with these odds."""
    return (bar + NORMAL.inv_cdf(odds)) / math.sqrt(span)


def odds(sharpe: float, span: float, bar: float) -> float:
    """The chance a test on ``span`` years passes, if ``sharpe`` held exactly."""
    return NORMAL.cdf(sharpe * math.sqrt(span) - bar)


class TestTheBar:
    def test_the_mark_for_years_already_searched(self) -> None:
        assert N == 228_274
        assert hurdle(N) == pytest.approx(5.200, abs=5e-4)

    @pytest.mark.parametrize(
        ("span", "even", "four_in_five"),
        [
            (5, 2.33, 2.70),
            (10, 1.64, 1.91),
            (15, 1.34, 1.56),
            (20, 1.16, 1.35),
            (years(DECIMALS, SPAN_END), 1.03, 1.19),
            (40, 0.82, 0.96),
        ],
    )
    def test_the_sharpe_ratio_each_span_requires(
        self, span: float, even: float, four_in_five: float
    ) -> None:
        assert required(span, hurdle(N)) == pytest.approx(even, abs=5e-3)
        assert required(span, hurdle(N), 0.8) == pytest.approx(four_in_five, abs=5e-3)

    @pytest.mark.parametrize(
        ("span", "even", "four_in_five"),
        [
            (5, 1.24, 1.61),
            (10, 0.87, 1.14),
            (15, 0.71, 0.93),
            (20, 0.62, 0.81),
            (years(DECIMALS, SPAN_END), 0.55, 0.71),
            (40, 0.44, 0.57),
        ],
    )
    def test_the_same_at_the_next_tests_mark(
        self, span: float, even: float, four_in_five: float
    ) -> None:
        bar = hurdle(NEXT_TEST)
        assert required(span, bar) == pytest.approx(even, abs=5e-3)
        assert required(span, bar, 0.8) == pytest.approx(four_in_five, abs=5e-3)

    def test_the_span_since_decimals(self) -> None:
        assert years(DECIMALS, SPAN_END) == pytest.approx(25.67, abs=5e-3)

    def test_the_bar_by_the_number_of_tests_run(self) -> None:
        assert hurdle(NEXT_TEST) == pytest.approx(2.77, abs=5e-3)
        assert hurdle(20) == pytest.approx(3.05, abs=5e-3)
        assert hurdle(50) == pytest.approx(3.32, abs=5e-3)

    def test_the_chance_a_worthless_rule_passes(self) -> None:
        assert 1 - NORMAL.cdf(hurdle(NEXT_TEST)) == pytest.approx(1 / 350, abs=5e-5)
        assert 1 / (1 - NORMAL.cdf(hurdle(N))) == pytest.approx(1.0e7, rel=0.01)

    def test_why_the_platforms_bar_was_lower(self) -> None:
        """One test at the 5 percent level over 14.1 years, against the ranking's bar."""
        assert NORMAL.inv_cdf(0.95) / math.sqrt(14.1) == pytest.approx(0.44, abs=5e-3)
        assert 0.40 * math.sqrt(14.1) == pytest.approx(1.50, abs=5e-3)
        assert hurdle(N) / math.sqrt(14.1) == pytest.approx(1.38, abs=5e-3)
        assert hurdle(NEXT_TEST) / math.sqrt(14.1) == pytest.approx(0.74, abs=5e-3)


# Patro, Piccotti and Wu, "Exploiting Closed-End Fund Discounts", working paper
# of 2014. Yearly return, Sharpe ratio and turnover of the long-short portfolio
# over February 1998 to December 2011, before any cost: Table V for the plain
# sort, Table VI for the version that regresses each fund's return on its
# premium. The turnover is the average of the two legs, 2.126 and 2.543 for the
# plain sort, so a cost is charged on both.
PLAIN = (0.149, 1.519, 2.335)
REGRESSION = (0.173, 1.862, 2.939)

#: Spread as a share of price, whether the printed turnover counts one side of a
#: trade or buys and sells together, and an assumed yearly fee on the short leg.
#: 0.72 percent is Hughen, Mathew and Ragan's average of 24 funds in January
#: 2003. 1.3 percent is Flynn's at an ordinary discount over 1985 to 2001.
KIND = (0.0072, "both", 0.0)
MIDDLE = (0.0072, "one", 0.01)
HARSH = (0.013, "one", 0.01)

CLOSED_END = years(date(2012, 1, 1), SPAN_END)

#: What is left if the study of 2010 to 2015 ran the same rule.
SHORTER = years(date(2016, 1, 1), SPAN_END)


def after_cost(
    version: tuple[float, float, float], case: tuple[float, str, float], kept: float = 1.0
) -> float:
    """The published ratio less a cost charged on both legs, at the same volatility.

    ``kept`` is the share of the return before costs that survives. A weaker edge
    still pays the full cost, so it shrinks the return and never the cost.
    """
    mean, sharpe, turnover = version
    spread, sides, borrow = case
    round_trips = turnover if sides == "one" else turnover / 2
    volatility = mean / sharpe
    return (kept * mean - 2 * round_trips * spread - borrow) / volatility


class TestTheClosedEndFundRule:
    def test_the_unread_years(self) -> None:
        assert CLOSED_END == pytest.approx(14.75, abs=5e-3)

    @pytest.mark.parametrize(
        ("version", "case", "sharpe", "need", "held"),
        [
            (REGRESSION, KIND, 1.63, 10.1, 0.86),
            (REGRESSION, MIDDLE, 1.30, 16.0, 0.42),
            (REGRESSION, HARSH, 0.93, 31.1, 0.05),
            (PLAIN, KIND, 1.35, 14.9, 0.49),
            (PLAIN, MIDDLE, 1.07, 23.4, 0.14),
            (PLAIN, HARSH, 0.80, 42.4, 0.02),
        ],
    )
    def test_each_version_at_the_pass_mark(
        self,
        version: tuple[float, float, float],
        case: tuple[float, str, float],
        sharpe: float,
        need: float,
        held: float,
    ) -> None:
        net = after_cost(version, case)
        assert net == pytest.approx(sharpe, abs=5e-3)
        assert needed(net) == pytest.approx(need, abs=0.05)
        assert odds(net, CLOSED_END, hurdle(N)) == pytest.approx(held, abs=5e-3)

    @pytest.mark.parametrize(
        ("version", "case", "held", "down_26", "halved"),
        [
            (REGRESSION, KIND, 1.00, 0.95, 0.47),
            (REGRESSION, MIDDLE, 0.99, 0.64, 0.09),
            (REGRESSION, HARSH, 0.79, 0.15, 0.00),
            (PLAIN, KIND, 0.99, 0.81, 0.31),
            (PLAIN, MIDDLE, 0.91, 0.44, 0.06),
            (PLAIN, HARSH, 0.62, 0.11, 0.00),
        ],
    )
    def test_each_version_at_the_next_tests_mark(
        self,
        version: tuple[float, float, float],
        case: tuple[float, str, float],
        held: float,
        down_26: float,
        halved: float,
    ) -> None:
        found = [
            odds(after_cost(version, case, kept), CLOSED_END, hurdle(NEXT_TEST))
            for kept in (1.0, 0.74, 0.5)
        ]
        assert found == pytest.approx([held, down_26, halved], abs=5e-3)

    def test_a_quarter_off_the_edge_at_the_pass_mark(self) -> None:
        kept = after_cost(REGRESSION, MIDDLE, 0.74)
        assert odds(kept, CLOSED_END, hurdle(N)) == pytest.approx(0.02, abs=5e-3)
        kind = after_cost(REGRESSION, KIND, 0.74)
        assert odds(kind, CLOSED_END, hurdle(N)) == pytest.approx(0.22, abs=5e-3)

    def test_the_kind_case_rests_on_free_borrowing(self) -> None:
        """The same case with the 1 percent fee the other two assume."""
        borrowed = (0.0072, "both", 0.01)
        found = [
            odds(after_cost(REGRESSION, borrowed, kept), CLOSED_END, hurdle(N))
            for kept in (1.0, 0.74)
        ]
        assert found == pytest.approx([0.75, 0.12], abs=5e-3)
        assert needed(after_cost(REGRESSION, borrowed)) == pytest.approx(11.6, abs=0.05)

    def test_the_spread_at_which_the_work_stops(self) -> None:
        net = after_cost(REGRESSION, (0.01, "one", 0.01), 0.74)
        assert odds(net, CLOSED_END, hurdle(NEXT_TEST)) == pytest.approx(0.38, abs=5e-3)

    def test_the_spread_flynn_measured_at_deep_discounts(self) -> None:
        net = after_cost(REGRESSION, (0.023, "one", 0.01))
        assert odds(net, CLOSED_END, hurdle(NEXT_TEST)) == pytest.approx(0.05, abs=5e-3)

    def test_how_far_each_cost_clears_the_years_needed_at_the_next_tests_mark(self) -> None:
        """Years available over years needed, the owner's order, against the perpetual gap."""
        found = [
            CLOSED_END / needed(after_cost(REGRESSION, case), NEXT_TEST)
            for case in (KIND, MIDDLE, HARSH)
        ]
        assert found == pytest.approx([5.15, 3.25, 1.67], abs=5e-3)

    def test_the_years_needed_at_the_next_tests_mark(self) -> None:
        found = [needed(after_cost(REGRESSION, case), NEXT_TEST) for case in (KIND, MIDDLE, HARSH)]
        assert found == pytest.approx([2.9, 4.5, 8.8], abs=0.05)

    def test_only_the_kind_case_of_the_regression_version_has_the_years(self) -> None:
        reached = [
            (version, case)
            for version in (REGRESSION, PLAIN)
            for case in (KIND, MIDDLE, HARSH)
            if needed(after_cost(version, case)) <= CLOSED_END
        ]
        assert reached == [(REGRESSION, KIND)]

    def test_a_fall_as_large_as_the_average_after_publication(self) -> None:
        """McLean and Pontiff's 58 percent, taken off the middle case."""
        kept = after_cost(REGRESSION, MIDDLE, 0.42)
        assert odds(kept, CLOSED_END, hurdle(NEXT_TEST)) == pytest.approx(0.03, abs=5e-3)

    def test_the_span_if_a_2017_study_ran_the_same_rule(self) -> None:
        """Alexander and Peterson's sample is 2010 to 2015, and its text was not read."""
        assert SHORTER == pytest.approx(10.75, abs=5e-3)
        found = [
            odds(after_cost(REGRESSION, MIDDLE, kept), SHORTER, hurdle(NEXT_TEST))
            for kept in (1.0, 0.74, 0.5)
        ]
        assert found == pytest.approx([0.93, 0.46, 0.06], abs=5e-3)


#: The average effective spread paid on each of 220 closed-end funds, in cents a
#: share, from Cboe's Rule 605 reports as downloaded on 2026-12-28. The 34 files,
#: about 100 MB, are not kept, and Cboe can restate them. Their hashes sit beside the
#: CSV, so a later download can be told from this one.
#:
#: Each file is ``.../regulation/605/bzx/BATS<yyyymm>.zip`` or ``edgx/EDGK<yyyymm>.zip``
#: under ``cdn.cboe.com/resources/us/equities``, for January and July from 201807 to
#: 202607. Fields split on ``|`` and count from 1: symbol 4, order type 5, size 6, shares
#: executed at the venue 10 and away 11, average effective spread in dollars 18. A line
#: counts when its order type is 11 or 12, market and marketable limit, and it executed
#: any shares. That leaves the size codes 21 to 24, 100 shares and up. Within a fund and
#: month the spread is weighted by those shares, over both venues. The fund's figure is
#: the plain mean of its months, times 100, to four decimals.
#:
#: The files for 202607 hold no Nasdaq-listed stock, so six funds have 16 months. Cboe has
#: withdrawn 202608 to 202610 as inaccurate. The tickers are open-familyoffice's list at
#: ``83fe98a``, which is not every closed-end fund.
SPREADS = Path(__file__).parent / "fixtures" / "closed_end_fund_spreads.csv"

SPREADS_SHA256 = "b4bff0de512b86ddc1f05537758e4254c4fc533307cf61498f3852b0b1bae34a"

#: The spread of the average fund at an assumed price of 10 dollars, the same project's
#: average read as half a spread, and the middle case's.
SPREADS_NOW = (0.0028, 0.0048, 0.0072)

#: The assumed fee, and the average of Interactive Brokers' list for 2026-12-27.
FEES_NOW = (0.01, 0.036)


def spreads() -> list[float]:
    with SPREADS.open(encoding="utf-8", newline="") as file:
        return sorted(float(row["cents"]) for row in csv.DictReader(file))


class TestWhatTheLookUpsFound:
    """Issue 854. Two inputs are second-hand, which the document says."""

    def test_the_funds_and_months_measured(self) -> None:
        with SPREADS.open(encoding="utf-8", newline="") as file:
            rows = list(csv.DictReader(file))
        assert len({row["symbol"] for row in rows}) == len(rows) == 220
        months = [int(row["months"]) for row in rows]
        assert (months.count(17), months.count(16)) == (214, 6)

    def test_the_file_is_the_one_measured(self) -> None:
        assert hashlib.sha256(SPREADS.read_bytes()).hexdigest() == SPREADS_SHA256

    def test_the_spread_table(self) -> None:
        cents = spreads()
        found = {
            "The middle fund": statistics.median(cents),
            "The average fund": statistics.mean(cents),
            "Dearer than nine in ten": cents[len(cents) * 9 // 10],
        }
        rows = printed("The spread paid on closed-end funds")
        assert rows == [
            [fund, f"{c:.2f}", *(f"{c / price:.2f}" for price in (5, 10, 20))]
            for fund, c in found.items()
        ]

    def test_the_average_fund_at_ten_dollars(self) -> None:
        assert statistics.mean(spreads()) / 100 / 10 == pytest.approx(SPREADS_NOW[0], abs=5e-5)

    def test_what_a_deep_discount_would_add(self) -> None:
        """Flynn's 2.3 percent over his 1.3, on the higher second-hand reading."""
        assert 2.3 / 1.3 == pytest.approx(1.77, abs=5e-3)
        assert SPREADS_NOW[1] * 2.3 / 1.3 == pytest.approx(0.0085, abs=5e-5)

    def test_the_odds_by_spread_and_fee(self) -> None:
        rows = printed("The chance in 100 that the regression version passes at 2.77")
        cases = [(spread, fee) for fee in FEES_NOW for spread in SPREADS_NOW]
        assert len(rows) == len(cases)
        asked = [(CLOSED_END, 1.0), (CLOSED_END, 0.74), (CLOSED_END, 0.5), (SHORTER, 0.74)]
        for (shown, charged, *cells), (spread, fee) in zip(rows, cases, strict=True):
            middle = ", the middle case" if (spread, "one", fee) == MIDDLE else ""
            assert shown == f"{100 * spread:.2f} percent{middle}"
            assert charged == f"{100 * fee:g} percent"
            nets = [(after_cost(REGRESSION, (spread, "one", fee), kept), s) for s, kept in asked]
            assert cells == [f"{100 * odds(net, s, hurdle(NEXT_TEST)):.0f}" for net, s in nets]

    def test_a_ten_dollar_fund_costs_the_same_as_the_middle_case(self) -> None:
        """At the average spread and the average fee. The price is assumed, not measured."""
        case = (SPREADS_NOW[0], "one", FEES_NOW[1])
        found = [after_cost(REGRESSION, case, kept) for kept in (1.0, 0.74, 0.5)]
        middle = [after_cost(REGRESSION, MIDDLE, kept) for kept in (1.0, 0.74, 0.5)]
        assert found == pytest.approx(middle, abs=5e-3)

    def test_the_ranges_a_quarter_off_the_edge_leaves(self) -> None:
        """At each fee, over the two spreads found and both spans."""
        ranges = []
        for fee in FEES_NOW:
            chances = [
                odds(after_cost(REGRESSION, (spread, "one", fee), 0.74), span, hurdle(NEXT_TEST))
                for spread in SPREADS_NOW[:2]
                for span in (CLOSED_END, SHORTER)
            ]
            ranges.append(f"{100 * min(chances):.0f} to {100 * max(chances):.0f}")
        assert (
            f"it has {ranges[0]} chances with the 1 percent borrowing fee the search assumed, "
            f"and {ranges[1]} with the 3.6 percent average" in flat(DOCUMENT)
        )

    def test_the_stop_line_at_the_higher_fee(self) -> None:
        """The spread that costs, with the fee found, what 1 percent costs with the fee assumed."""
        turnover, (assumed, found) = REGRESSION[2], FEES_NOW
        spread = 0.01 - (found - assumed) / (2 * turnover)
        at_line = after_cost(REGRESSION, (0.01, "one", assumed), 0.74)
        assert after_cost(REGRESSION, (spread, "one", found), 0.74) == pytest.approx(at_line)
        assert f"come at a spread of {100 * spread:.2f} percent." in flat(DOCUMENT)
        assert f"or {100 * spread:.2f} percent at 3.6." in flat(DOCUMENT)


# He, Manela, Ross and von Wachter, arXiv 2212.06888 v7: the t of the average
# return the market does not explain, after fees and spread, from the first day
# of each coin's data to 2024-03-11.
PERPETUALS = {
    "BTC": (5.85, date(2020, 1, 8)),
    "ETH": (5.77, date(2020, 1, 8)),
    "BNB": (5.82, date(2020, 2, 10)),
}
PERPETUAL_UNREAD = years(date(2024, 3, 12), SPAN_END)


class TestThePerpetualRule:
    def test_the_unread_years(self) -> None:
        assert PERPETUAL_UNREAD == pytest.approx(2.55, abs=5e-3)

    @pytest.mark.parametrize(
        ("coin", "sharpe", "need", "at_next", "held", "halved"),
        [
            ("BTC", 2.86, 3.3, 0.93, 0.96, 0.32),
            ("ETH", 2.82, 3.4, 0.96, 0.96, 0.31),
            ("BNB", 2.88, 3.3, 0.92, 0.97, 0.32),
        ],
    )
    def test_each_coin_from_its_own_t(
        self, coin: str, sharpe: float, need: float, at_next: float, held: float, halved: float
    ) -> None:
        t, start = PERPETUALS[coin]
        implied = t / math.sqrt(years(start, date(2024, 3, 11)))
        assert implied == pytest.approx(sharpe, abs=5e-3)
        if coin == "BTC":
            assert years(start, date(2024, 3, 11)) == pytest.approx(4.17, abs=5e-3)
        assert needed(implied) == pytest.approx(need, abs=0.05)
        assert needed(implied, NEXT_TEST) == pytest.approx(at_next, abs=5e-3)
        bar = hurdle(NEXT_TEST)
        assert odds(implied, PERPETUAL_UNREAD, bar) == pytest.approx(held, abs=5e-3)
        assert odds(implied / 2, PERPETUAL_UNREAD, bar) == pytest.approx(halved, abs=5e-3)

    def test_its_years_over_the_years_needed_at_the_next_tests_mark(self) -> None:
        t, start = PERPETUALS["BTC"]
        implied = t / math.sqrt(years(start, date(2024, 3, 11)))
        found = PERPETUAL_UNREAD / needed(implied, NEXT_TEST)
        assert found == pytest.approx(2.74, abs=5e-3)

    @pytest.mark.parametrize(
        ("span", "spread", "ahead"),
        [
            (CLOSED_END, 0.0072, True),
            (CLOSED_END, 0.0085, True),
            (CLOSED_END, 0.009, False),
            (SHORTER, 0.0072, False),
        ],
    )
    def test_when_the_closed_end_fund_rule_stays_ahead_of_it(
        self, span: float, spread: float, ahead: bool
    ) -> None:
        """The owner's order, on a turnover read as one side and a 1 percent fee."""
        t, start = PERPETUALS["BTC"]
        implied = t / math.sqrt(years(start, date(2024, 3, 11)))
        fund = after_cost(REGRESSION, (spread, "one", 0.01))
        found = span / needed(fund, NEXT_TEST) > PERPETUAL_UNREAD / needed(implied, NEXT_TEST)
        assert found is ahead

    @pytest.mark.parametrize(
        ("spread", "below", "above"),
        [
            (SPREADS_NOW[0], 0.0455, 0.0465),
            (SPREADS_NOW[1], 0.0335, 0.0345),
            (SPREADS_NOW[2], 0.0195, 0.0205),
        ],
    )
    def test_the_borrowing_fee_that_puts_the_perpetual_gap_first(
        self, spread: float, below: float, above: float
    ) -> None:
        """About 4.6, 3.4 and 2.0 percent a year, on the full 14.75 years."""
        t, start = PERPETUALS["BTC"]
        implied = t / math.sqrt(years(start, date(2024, 3, 11)))
        gap = PERPETUAL_UNREAD / needed(implied, NEXT_TEST)
        ratios = [
            CLOSED_END / needed(after_cost(REGRESSION, (spread, "one", fee)), NEXT_TEST)
            for fee in (below, above)
        ]
        assert ratios[0] > gap > ratios[1]

    def test_its_ratio_on_the_shorter_span(self) -> None:
        fund = after_cost(REGRESSION, MIDDLE)
        assert SHORTER / needed(fund, NEXT_TEST) == pytest.approx(2.37, abs=5e-3)

    def test_the_printed_ratio_would_have_the_years(self) -> None:
        """BTC's 3.27 is scaled from hours, and it needs just under the span."""
        assert needed(3.27) == pytest.approx(2.53, abs=5e-3)
        assert needed(3.27) < PERPETUAL_UNREAD


#: Years before 1989 from 1980, where one vendor's futures begin, and from the
#: end of the latest study of the rule.
CURVE_UNREAD = years(date(1980, 1, 1), date(1989, 1, 1)) + years(date(2019, 7, 1), SPAN_END)
SLOPE_UNREAD = years(date(1980, 1, 1), date(1992, 1, 1)) + years(date(2019, 7, 1), SPAN_END)


class TestTheOtherCandidates:
    @pytest.mark.parametrize(
        ("sharpe", "need", "at_next"),
        [
            (0.99, 27.6, 7.8),  # curve momentum, cheapest cost case
            (0.82, 40.2, 11.4),  # curve momentum, dearest cost case
            (1.04, 25.0, 7.1),  # slope spreads, cheapest cost case
            (0.44, 139.7, 39.5),  # slope spreads, the other two
            (2.75, 3.6, 1.0),  # the Goldman roll
            (1.33, 15.3, 4.3),  # the noise-area rule on SPY
            (1.44, 13.0, 3.7),  # stock residuals
            (0.88, 34.9, 9.9),  # value, momentum and profitability, and basis momentum
            (1.45, 12.9, 3.6),  # value and momentum everywhere
            (1.0, 27.0, 7.6),  # short calls, hedged daily
            (0.76, 46.8, 13.2),  # trend since 1880
            (0.110 / 0.097, 21.0, 5.9),  # the same before fund fees
            (1.07, 23.6, 6.7),  # month-end Treasuries
            (0.95, 30.0, 8.5),  # the auction cycle
            (0.66, 62.1, 17.6),  # opening range breakout at one cent a share
            (1.11, 21.9, 6.2),  # stock and bond rebalancing
            (1.73, 9.0, 2.6),  # the last half hour, equity futures
            (1.1, 22.3, 6.3),  # the overnight drift
            (1.14, 20.8, 5.9),  # the day before a Fed meeting
            (1.2, 18.8, 5.3),  # carry
            (1.65, 9.9, 2.8),  # the noise-area rule on 33 futures
            (1.5, 12.0, 3.4),  # trend across coins
            (1.60, 10.6, 3.0),  # trend on less-traded markets
            (0.41, 160.9, 45.5),  # earnings drift after costs
            (0.57, 83.2, 23.5),  # merger arbitrage
            (0.6, 75.1, 21.2),  # the dated bitcoin basis
        ],
    )
    def test_the_years_each_needs(self, sharpe: float, need: float, at_next: float) -> None:
        assert needed(sharpe) == pytest.approx(need, abs=0.05)
        assert needed(sharpe, NEXT_TEST) == pytest.approx(at_next, abs=0.05)

    def test_the_ratios_worked_out_from_a_printed_t(self) -> None:
        """Novy-Marx and Velikov's t after costs, over the span of each table."""
        assert 6.19 / math.sqrt(49.5) == pytest.approx(0.88, abs=5e-3)
        assert 2.58 / math.sqrt(40) == pytest.approx(0.41, abs=5e-3)

    def test_what_an_extra_basis_point_a_side_costs_the_noise_area_rule(self) -> None:
        """7,668 trades in 17 years, two sides each, at a volatility of 14.3 percent."""
        assert 7_668 / 17 * 2 * 0.0001 / 0.143 == pytest.approx(0.63, abs=5e-3)

    def test_the_unread_years_after_2017(self) -> None:
        assert years(date(2018, 1, 1), SPAN_END) == pytest.approx(8.74, abs=5e-3)

    def test_the_unread_years_of_the_last_half_hour(self) -> None:
        span = years(date(2021, 1, 1), SPAN_END)
        assert span == pytest.approx(5.74, abs=5e-3)
        assert needed(1.73, NEXT_TEST) < span < needed(1.73)

    def test_the_unread_years_of_the_commodity_curve_rules(self) -> None:
        assert CURVE_UNREAD == pytest.approx(16.25, abs=5e-3)
        assert SLOPE_UNREAD == pytest.approx(19.25, abs=5e-3)

    def test_curve_momentum_at_the_next_tests_mark(self) -> None:
        bar = hurdle(NEXT_TEST)
        assert odds(0.99, CURVE_UNREAD, bar) == pytest.approx(0.89, abs=5e-3)
        assert odds(0.82, CURVE_UNREAD, bar) == pytest.approx(0.71, abs=5e-3)
        assert odds(0.41, CURVE_UNREAD, bar) == pytest.approx(0.13, abs=5e-3)
        since = years(date(2019, 7, 1), SPAN_END)
        assert since == pytest.approx(7.25, abs=5e-3)
        assert needed(0.99, NEXT_TEST) > since

    def test_the_goldman_roll_has_the_years_on_its_old_ratio(self) -> None:
        span = years(date(2020, 1, 1), SPAN_END)
        assert span == pytest.approx(6.75, abs=5e-3)
        assert required(span, hurdle(N)) == pytest.approx(2.00, abs=5e-3)
        assert needed(2.75) < span


DOCUMENT = (Path(__file__).parents[1] / "docs" / "rule-search.md").read_text("utf-8")


def printed(title: str) -> list[list[str]]:
    return table(DOCUMENT, title)


class TestTheDocumentsTables:
    """The search's own tables of odds and ratios, cell by cell."""

    def test_the_sharpe_ratio_by_length(self) -> None:
        rows = printed("The Sharpe ratio after costs a test needs")
        assert len(rows) == 6
        for head, *cells in rows:
            decimals = head.startswith("25.67")
            span = years(DECIMALS, SPAN_END) if decimals else float(head)
            bars = (hurdle(N), hurdle(NEXT_TEST))
            assert cells == [f"{required(span, bar, p):.2f}" for bar in bars for p in (0.5, 0.8)]

    def test_the_odds_by_cost(self) -> None:
        rows = printed("The odds on 14.75 unread years")
        assert len(rows) == 6
        versions = {"Regression": REGRESSION, "Plain": PLAIN}
        cases = {"kind": KIND, "middle": MIDDLE, "harsh": HARSH}
        for head, *cells in rows:
            version, case = head.split(", ")
            nets = [after_cost(versions[version], cases[case], kept) for kept in (1, 0.74, 0.5)]
            chances = [odds(nets[0], CLOSED_END, hurdle(N))]
            chances += [odds(net, CLOSED_END, hurdle(NEXT_TEST)) for net in nets]
            shown = ["under 1" if c < 0.005 else f"{100 * c:.0f}" for c in chances]
            expected = [f"{nets[0]:.2f}", f"{needed(nets[0]):.1f}", *shown]
            assert [cell.removesuffix(" in 100") for cell in cells] == expected

    def test_the_odds_in_the_answer(self) -> None:
        rows = printed("The chance in 100 that the closest rule passes")
        cases = [(REGRESSION, 1.0), (REGRESSION, 0.74), (REGRESSION, 0.5), (PLAIN, 1.0)]
        assert len(rows) == len(cases)
        for (_, *cells), (version, kept) in zip(rows, cases, strict=True):
            net = after_cost(version, MIDDLE, kept)
            chances = [
                odds(net, span, hurdle(n)) for n in (N, NEXT_TEST) for span in (CLOSED_END, SHORTER)
            ]
            assert cells == ["under 1" if c < 0.01 else f"{100 * c:.0f}" for c in chances]

    def test_the_three_bars(self) -> None:
        *_, searched, next_one = printed("The three bars on the same 14.1 years")
        root = math.sqrt(14.1)
        assert searched[2:] == [f"{hurdle(N):.3f}", f"{hurdle(N) / root:.2f}"]
        assert next_one[2:] == [f"{hurdle(NEXT_TEST):.2f}", f"{hurdle(NEXT_TEST) / root:.2f}"]


@pytest.mark.parametrize(
    ("case", "expected"),
    [
        (MIDDLE, ["19 Example 4.4 opens", "25 AUD.USD and CAD.USD"]),
        (
            (SPREADS_NOW[1], "one", FEES_NOW[1]),
            [
                "19 Example 4.4 opens",
                "25 AUD.USD and CAD.USD",
                "28 VX against ES",
                "31 CL reversal and momentum",
            ],
        ),
    ],
)
def test_the_ranking_rows_ahead_of_the_closed_end_fund_rule(
    case: tuple[float, str, float], expected: list[str]
) -> None:
    """Of the rows whose case was not read past the screen, by the owner's order."""
    fund = CLOSED_END / needed(after_cost(REGRESSION, case), NEXT_TEST)
    ratios = {row: available(sp) / needed(s, NEXT_TEST) for row, (s, _, sp) in SCREEN.items()}
    read = {"18 short on gap", "18 buy on gap", "46 drift run B1", "12 drift", "32 Kalman EWA/EWC"}
    ahead = [row for row, ratio in ratios.items() if ratio > fund and row not in read]
    assert sorted(ahead) == expected
