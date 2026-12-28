"""The pins for Bollinger bands on GLD and USO, *Algorithmic Trading*'s Example 3.2.

This file is the single authority for every number any prose surface quotes
about this repository's runs of Example 3.2, with four exceptions. ``tests/test_bollinger_kelly.py``
holds the band's Kelly size. The other three are all in ``blog/bollinger-band-lessons.md``.
The labels of its two charts of this file are held by ``tests/test_bollinger_figures.py``, its
two whiteboard sketches' labels by ``tests/test_bollinger_whiteboard.py``, and what the post
says about the file itself, its 67 ETFs, by ``tests/test_series.py``. The post also quotes
Example 3.1's figures, which ``tests/test_price_spread.py`` holds, and a sibling
repository's figures for the band, from its backtest on Chan's file, that backtest with its
lookback or one threshold moved, its simulations and its one test on later years.
``tests/test_bollinger_later.py`` holds the copies.
README lists what the post says that nothing asserts. ``docs/replication-log.md``
carries the verdicts and points here row by row.

Every pin on the committed file reads one vintage and one specification, so
both are stated once here and carried in every figure's failure message as
:data:`SPEC`.

- **Vintage.** ``inputdata_etf/gld.csv`` and ``inputdata_etf/uso.csv``, two of
  the 67 ETFs lifted from Chan's ``inputData_ETF.mat``, chan-mat, adjusted,
  saved 2012-04-10, 1,500 days from 2006-04-26 to 2012-04-09.
  ``tests/test_price_spread.py`` holds the members to the row of
  ``LIFTED_SOURCES`` in ``tests/support/committed_vintages.py``.
- **Specification.** ``bollinger.m`` at the mirror commit :mod:`chan.bollinger`
  names. Example 3.1's price spread, its 20-row rolling hedge ratio from
  ``ols(y, [x ones])`` and its first 20 rows dropped, then the 20-row z-score
  from ``movingAvg`` and ``movingStd``. One unit long below −1 until above 0,
  one unit short above 1 until below 0, carried forward by ``fillMissingData``.
  The return is profit over gross dollars with a NaN day set to 0, the APR is
  compounded over 252 days a year and the Sharpe ratio uses MATLAB's n − 1
  ``std``, over 1,480 rows.

Each figure is pinned twice. Once at the six decimals the script's ``%f``
prints, against the comment under its ``fprintf``, and once at eight, so a later change
cannot move it inside the printed digits unnoticed. The book's own rounding at
location 1559 is pinned beside them.

Exploratory. Reproducing Chan's figures spends the 2006 to 2012 sample on a
rule he chose. It first ran here on 2026-10-05.
"""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from chan import bollinger as module
from chan import price_spread
from chan.bollinger import (
    BOOK_BOLLINGER,
    ENTRY_ZSCORE,
    EXIT_ZSCORE,
    SCRIPT_BOLLINGER,
    ExampleThreeTwo,
    band_units,
    bollinger_band,
    example_three_two,
    in_whole_shares,
    main,
    run,
    traded_later,
)
from chan.khandani_lo import TRADING_DAYS
from chan.matlab_helpers import (
    calculate_max_dd,
    drawdown_path,
    moving_avg,
    smart_moving_avg,
    smart_moving_std,
)
from chan.price_spread import (
    LOOKBACK,
    SCRIPT_PRICE_SPREAD,
    SOURCE_FILE,
    X_SYMBOL,
    Y_SYMBOL,
    daily_returns,
    read_sources,
    zscore,
)
from chan.series import WindowCrossesScaleBreak
from chan.vintage import VintageUnavailable
from tests.support.committed_vintages import LIFTED_SOURCES

SPEC = (
    "inputdata_etf/ GLD and USO closes over 1,500 days, 20-row rolling hedge ratio, "
    "first 20 rows dropped, one unit entered beyond a 20-row z-score of 1 from movingAvg "
    "and movingStd and exited at 0, profit over gross dollars, compounded APR, n - 1 "
    "Sharpe ratio, 1,480 rows"
)

# --- the committed file --------------------------------------------------------


@pytest.fixture(scope="module")
def sources():
    return read_sources()


@pytest.fixture(scope="module")
def result(sources) -> ExampleThreeTwo:
    return example_three_two(sources[1])


@pytest.fixture(scope="module")
def by_n(sources) -> ExampleThreeTwo:
    """The run with ``smartMovingStd``, which divides by n, in place of ``movingStd``."""
    _, closes = sources
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(price_spread, "moving_std", smart_moving_std)
        return example_three_two(closes)


def _zero_padded_lag(x: np.ndarray) -> np.ndarray:
    """A ``lag`` that pads its first row with 0 rather than NaN."""
    values = np.asarray(x, dtype=float)
    shifted = np.zeros_like(values)
    shifted[1:] = values[:-1]
    return shifted


class TestTheSpecification:
    def test_the_bands_are_the_scripts(self) -> None:
        """``entryZscore = 1`` and ``exitZscore = 0``, as location 1559 states."""
        assert (ENTRY_ZSCORE, EXIT_ZSCORE, LOOKBACK) == (1, 0, 20)

    def test_the_run_trades_example_3_1s_price_spread(self, sources, result) -> None:
        """``bollinger.m`` keeps ``PriceSpread.m``'s spread, hedge ratio and z-score."""
        _, closes = sources
        spread = price_spread.example_three_one(closes).price_spread
        signal = result.bollinger.signal
        np.testing.assert_array_equal(signal.value, spread.signal.value)
        np.testing.assert_array_equal(signal.unit_dollars, spread.signal.unit_dollars)
        np.testing.assert_array_equal(result.zscore, zscore(spread.signal.value))
        np.testing.assert_array_equal(result.linear.daily, spread.daily)

    def test_the_runs_keep_1480_rows_from_2006_05_24(self, result: ExampleThreeTwo) -> None:
        days = result.bollinger.signal.days
        assert len(days) == len(result.bollinger.daily) == 1480, SPEC
        assert (str(days[0].date()), str(days[-1].date())) == ("2006-05-24", "2012-04-09"), SPEC

    def test_the_units_are_only_ever_minus_1_0_or_1(self, result: ExampleThreeTwo) -> None:
        """One unit at most, long or short, as location 1548 says. Over the 1,480 rows the
        run holds a short on 547, nothing on 334 and a long on 599."""
        values, counts = np.unique(result.bollinger.units, return_counts=True)
        assert list(values) == [-1.0, 0.0, 1.0], SPEC
        assert list(counts) == [547, 334, 599], SPEC

    def test_the_band_changes_its_units_on_162_days(self, result: ExampleThreeTwo) -> None:
        """Example 3.1's linear rule moves its units on every day after its first."""
        assert int(np.count_nonzero(np.diff(result.bollinger.units))) == 162, SPEC
        assert int(np.count_nonzero(np.diff(result.linear.units[LOOKBACK - 1 :]))) == 1460, SPEC

    def test_the_162_changes_are_77_entries_76_exits_and_9_turns(
        self, result: ExampleThreeTwo
    ) -> None:
        """An entry goes from flat to a unit, an exit from a unit to flat, and a turn from
        one side to the other in a single day, which
        ``TestBandUnits::test_a_long_becomes_a_short_in_one_day`` shows these thresholds
        allow. The run starts flat and ends holding a unit, so entries outnumber exits by
        one."""
        units = result.bollinger.units
        before, after = units[:-1], units[1:]
        entries = int(((before == 0) & (after != 0)).sum())
        exits = int(((before != 0) & (after == 0)).sum())
        turns = int((before * after == -1).sum())
        assert (entries, exits, turns) == (77, 76, 9), SPEC
        assert entries + exits + turns == int(np.count_nonzero(np.diff(units))) == 162, SPEC
        assert (units[0], units[-1] != 0) == (0.0, True), SPEC

    def test_62_of_the_334_flat_days_have_a_hedge_ratio_below_zero(
        self, result: ExampleThreeTwo
    ) -> None:
        """Two counts over the same 1,480 days that are both 334 but count different days.

        The band is flat on 334 days, and the 20-day hedge ratio is below zero on 334,
        which ``tests/test_price_spread.py`` pins for Example 3.1. Only 62 days are both.
        """
        flat = result.bollinger.units == 0
        negative = result.bollinger.signal.hedge < 0
        assert (int(flat.sum()), int(negative.sum())) == (334, 334), SPEC
        assert int((flat & negative).sum()) == 62, SPEC

    def test_the_hedge_ratio_changes_on_every_one_of_the_1479_steps(
        self, result: ExampleThreeTwo
    ) -> None:
        """So a held unit's GLD leg is resized every day, even on a day its units stand still.

        The 20-row hedge ratio is refitted on every one of the 1,480 kept rows of
        ``inputdata_etf/`` GLD and USO, and no two neighbouring fits are equal. That covers
        the 1,060 days the band holds a unit unchanged from the day before.
        """
        hedge = result.bollinger.signal.hedge
        assert len(hedge) == 1480, SPEC
        assert int(np.count_nonzero(np.diff(hedge))) == 1479, SPEC
        units = result.bollinger.units
        held = (units[1:] == units[:-1]) & (units[1:] != 0)
        assert int(held.sum()) == 1060, SPEC
        assert (np.diff(hedge)[held] != 0).all(), SPEC


class TestTheFigures:
    """The APR and the Sharpe ratio, beside the script's comment and the book."""

    def test_the_apr_is_chans_0_178249(self, result: ExampleThreeTwo) -> None:
        apr = result.bollinger.apr
        assert apr == pytest.approx(0.17824928, abs=5e-9), SPEC
        assert f"{apr:f}" == SCRIPT_BOLLINGER[0] == "0.178249", SPEC
        assert round(100 * apr, 1) == BOOK_BOLLINGER[0] == 17.8, SPEC

    def test_the_sharpe_ratio_is_chans_0_964673(self, result: ExampleThreeTwo) -> None:
        sharpe = result.bollinger.sharpe
        assert sharpe == pytest.approx(0.96467289, abs=5e-9), SPEC
        assert f"{sharpe:f}" == SCRIPT_BOLLINGER[1] == "0.964673", SPEC
        assert round(sharpe, 2) == BOOK_BOLLINGER[1] == 0.96, SPEC

    def test_the_first_position_is_held_into_2006_06_22(self, result: ExampleThreeTwo) -> None:
        """``movingStd`` first fills on the 20th kept row, 2006-06-21, and the band enters
        there. Its position earns from the next close, the same days as Example 3.1's."""
        run_ = result.bollinger
        first_z = np.flatnonzero(np.isfinite(result.zscore))[0]
        first_units = np.flatnonzero(run_.units)[0]
        first_return = np.flatnonzero(run_.daily)[0]
        assert first_z == first_units == LOOKBACK - 1, SPEC
        assert str(run_.signal.days[first_units].date()) == "2006-06-21", SPEC
        assert str(run_.signal.days[first_return].date()) == "2006-06-22", SPEC

    def test_no_kept_row_sits_exactly_on_a_band(self, result: ExampleThreeTwo) -> None:
        """So no figure here can tell a strict comparison from an inclusive one, and only
        ``TestTheBandOnASignal::test_a_z_score_on_a_band_edge_trades_as_the_script_does``
        reaches the edges through the rule."""
        z = result.zscore
        assert int(np.isnan(z).sum()) == LOOKBACK - 1, SPEC
        assert not np.isin(z, [-1.0, 0.0, 1.0]).any(), SPEC


class TestTheClaim:
    """Location 1559: "quite an improvement from the linear mean reversal strategy".

    The criterion, written on issue 341 after the first transcription ran: the APR and
    the Sharpe ratio are both above Example 3.1's price spread, 0.108335 and 0.589651.
    """

    def test_both_figures_are_above_the_linear_rules(self, result: ExampleThreeTwo) -> None:
        linear = result.linear
        assert (f"{linear.apr:f}", f"{linear.sharpe:f}") == SCRIPT_PRICE_SPREAD, SPEC
        assert result.bollinger.apr > linear.apr, SPEC
        assert result.bollinger.sharpe > linear.sharpe, SPEC

    def test_the_band_leads_by_0_069915_and_0_375022(self, result: ExampleThreeTwo) -> None:
        """The criterion asks for no margin. These gaps are what a margin would have faced."""
        apr_gap = result.bollinger.apr - result.linear.apr
        sharpe_gap = result.bollinger.sharpe - result.linear.sharpe
        assert (f"{apr_gap:+f}", f"{sharpe_gap:+f}") == ("+0.069915", "+0.375022"), SPEC


class TestTheDrawdowns:
    """``calculateMaxDD`` on each rule's ``cumprod(1 + ret) − 1``, with where each one falls.

    The book prints neither rule's. ``blog/bollinger-band-lessons.md`` sets them beside the
    two figures location 1559 compares, as a second view of the same claim. Both rules'
    longest spells start the day after one high, 2008-12-05, and each trough falls
    inside its own spell.
    """

    @pytest.mark.parametrize(
        ("rule", "deepest", "percent", "trough", "longest", "spell"),
        [
            (
                "bollinger",
                -0.21831770065726175,
                "-21.83",
                "2009-05-21",
                252,
                ("2008-12-05", "2008-12-08", "2009-12-07"),
            ),
            (
                "linear",
                -0.34239469001295364,
                "-34.24",
                "2009-01-06",
                640,
                ("2008-12-05", "2008-12-08", "2011-06-22"),
            ),
        ],
    )
    def test_the_deepest_drawdown_and_the_longest_spell_below_a_high(
        self, result: ExampleThreeTwo, rule, deepest, percent, trough, longest, spell
    ) -> None:
        run_ = getattr(result, rule)
        days = run_.signal.days
        cumret = np.cumprod(1 + run_.daily) - 1
        found, rows = calculate_max_dd(cumret)
        assert found == pytest.approx(deepest, abs=1e-10), SPEC
        assert f"{100 * found:.2f}" == percent, SPEC
        assert rows == longest, SPEC
        _, drawdown, duration = drawdown_path(cumret)
        bottom = int(np.argmin(drawdown))
        assert drawdown[bottom] == found
        assert str(days[bottom].date()) == trough, SPEC
        last = int(np.argmax(duration))
        first = last - rows + 1
        assert drawdown[first - 1] == 0 and drawdown[first] < 0
        assert tuple(str(days[row].date()) for row in (first - 1, first, last)) == spell, SPEC
        assert first <= bottom <= last

    def test_the_band_falls_less_far_and_regains_its_high_in_under_half_the_time(
        self, result: ExampleThreeTwo
    ) -> None:
        band, linear = (
            calculate_max_dd(np.cumprod(1 + run_.daily) - 1)
            for run_ in (result.bollinger, result.linear)
        )
        assert band[0] > linear[0] and 2 * band[1] < linear[1], SPEC


class TestTheDivisor:
    """``smartMovingStd`` divides by n where ``movingStd`` divides by n − 1.

    Example 3.1's linear rule cannot see the difference, because a constant on every
    unit cancels out of profit over gross dollars. This rule compares the z-score with a
    fixed threshold, so the same constant changes which days trade. ``bollinger.m`` calls
    ``movingStd``, so n − 1 is the transcription and n is a diagnostic.
    """

    def test_dividing_by_n_gives_0_183306_and_0_984872(self, by_n: ExampleThreeTwo) -> None:
        """Rounded as the book rounds, that is 18.3 percent and 0.98, against 17.8 and 0.96."""
        assert by_n.bollinger.apr == pytest.approx(0.18330633, abs=5e-9), SPEC
        assert by_n.bollinger.sharpe == pytest.approx(0.98487233, abs=5e-9), SPEC
        assert (f"{by_n.bollinger.apr:f}", f"{by_n.bollinger.sharpe:f}") != SCRIPT_BOLLINGER
        assert (round(100 * by_n.bollinger.apr, 1), round(by_n.bollinger.sharpe, 2)) == (
            18.3,
            0.98,
        ), SPEC

    def test_dividing_by_n_moves_the_apr_by_0_005057_and_the_sharpe_ratio_by_0_020199(
        self, result: ExampleThreeTwo, by_n: ExampleThreeTwo
    ) -> None:
        apr_gap = by_n.bollinger.apr - result.bollinger.apr
        sharpe_gap = by_n.bollinger.sharpe - result.bollinger.sharpe
        assert (f"{apr_gap:+f}", f"{sharpe_gap:+f}") == ("+0.005057", "+0.020199"), SPEC

    def test_dividing_by_n_scales_every_z_score_by_the_root_of_20_over_19(
        self, result: ExampleThreeTwo, by_n: ExampleThreeTwo
    ) -> None:
        """A 20-row deviation over n is the one over n − 1 times √(19/20), so every z-score
        grows by √(20/19), about 1.0260, and none changes sign."""
        finite = np.isfinite(result.zscore)
        np.testing.assert_array_equal(np.isfinite(by_n.zscore), finite)
        np.testing.assert_allclose(
            by_n.zscore[finite], result.zscore[finite] * np.sqrt(20 / 19), rtol=1e-12, atol=0
        )
        assert f"{np.sqrt(20 / 19):.4f}" == "1.0260"

    def test_dividing_by_n_puts_21_more_days_beyond_the_band_and_moves_15_days_units(
        self, result: ExampleThreeTwo, by_n: ExampleThreeTwo
    ) -> None:
        """Of the 1,461 days with a z-score, 756 sit beyond ±1 under n − 1 and 777 under n.
        Twelve of the 21 extra days fall while the run divided by n already holds the side
        they would enter, and on each of the other nine that run opens a position from
        flat. The units differ on 15 of the 1,480 days, which is all it takes to move both
        figures. Seven are the short only the run divided by n holds, from 2007-05-29 to
        the day before its exit on 2007-06-07. On the other eight that run enters a
        position from flat one day before the n − 1 run enters the same side."""

        def beyond(z: np.ndarray) -> int:
            return int((np.abs(z[np.isfinite(z)]) > ENTRY_ZSCORE).sum())

        assert int(np.isfinite(result.zscore).sum()) == 1461, SPEC
        assert (beyond(result.zscore), beyond(by_n.zscore)) == (756, 777), SPEC
        differ = np.flatnonzero(result.bollinger.units != by_n.bollinger.units)
        assert len(differ) == 15, SPEC
        finite = np.isfinite(result.zscore)
        z, zn = np.where(finite, result.zscore, 0), np.where(finite, by_n.zscore, 0)
        assert not (np.abs(z) > ENTRY_ZSCORE)[np.abs(zn) <= ENTRY_ZSCORE].any(), SPEC
        extra = np.flatnonzero((np.abs(zn) > ENTRY_ZSCORE) & (np.abs(z) <= ENTRY_ZSCORE))
        assert len(extra) == 21, SPEC
        side = -np.sign(zn[extra])
        held = by_n.bollinger.units[extra - 1] == side
        assert int(held.sum()) == 12, SPEC
        quiet = extra[held]
        np.testing.assert_array_equal(result.bollinger.units[quiet], by_n.bollinger.units[quiet])
        entered = extra[~held]
        assert all(
            by_n.bollinger.units[i] == side_ for i, side_ in zip(entered, side[~held], strict=True)
        )
        assert set(entered.tolist()) <= set(differ.tolist()), SPEC
        days = result.bollinger.signal.days
        short = [i for i in differ if "2007-05-29" <= str(days[i].date()) < "2007-06-07"]
        assert len(short) == 7, SPEC
        assert all(by_n.bollinger.units[i] == -1 and result.bollinger.units[i] == 0 for i in short)
        early = [i for i in differ if i not in short]
        assert len(early) == 8, SPEC
        for i in early:
            assert result.bollinger.units[i] == 0 and by_n.bollinger.units[i - 1] == 0, SPEC
            assert by_n.bollinger.units[i] != 0, SPEC
            assert result.bollinger.units[i + 1] == by_n.bollinger.units[i], SPEC

    def test_the_exit_test_passes_on_the_same_days_but_one_more_exit_happens(
        self, result: ExampleThreeTwo, by_n: ExampleThreeTwo
    ) -> None:
        """A positive factor keeps every z-score's sign, so ``z > 0`` and ``z < 0`` hold on
        the same rows under either divisor. A position has to be open to close, though.
        All 76 exits under n − 1 fall on the same rows under n, and the run divided by n
        has a 77th on 2007-06-07. It closes a short entered on 2007-05-29 that the n − 1
        run never opened."""
        with np.errstate(invalid="ignore"):
            for test in (np.greater, np.less):
                np.testing.assert_array_equal(
                    test(by_n.zscore, EXIT_ZSCORE), test(result.zscore, EXIT_ZSCORE)
                )

        def exits(units: np.ndarray) -> set[int]:
            return set((np.flatnonzero((units[:-1] != 0) & (units[1:] == 0)) + 1).tolist())

        under_n_less_1, under_n = exits(result.bollinger.units), exits(by_n.bollinger.units)
        assert (len(under_n_less_1), len(under_n)) == (76, 77), SPEC
        assert under_n_less_1 < under_n, SPEC
        (extra,) = under_n - under_n_less_1
        days = result.bollinger.signal.days
        assert str(days[extra].date()) == "2007-06-07", SPEC
        held = by_n.bollinger.units[:extra]
        entered = int(np.flatnonzero(held != -1)[-1]) + 1
        assert str(days[entered].date()) == "2007-05-29", SPEC
        assert held[entered - 1] == 0, SPEC
        assert not result.bollinger.units[entered:extra].any(), SPEC

    def test_swapping_the_average_too_moves_nothing_further(
        self, sources, by_n: ExampleThreeTwo
    ) -> None:
        _, closes = sources
        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(price_spread, "moving_std", smart_moving_std)
            patch.setattr(price_spread, "moving_avg", smart_moving_avg)
            both = example_three_two(closes)
        np.testing.assert_array_equal(both.bollinger.daily, by_n.bollinger.daily)
        # smartMovingAvg skips what is not finite and adds a window newest first, where
        # movingAvg adds it oldest first. The spread on the kept rows has nothing to skip,
        # so the two averages differ only in rounding, which moves no day's return.
        value = by_n.bollinger.signal.value
        assert np.isfinite(value).all(), SPEC
        gap = np.nanmax(np.abs(smart_moving_avg(value, LOOKBACK) - moving_avg(value, LOOKBACK)))
        assert 0 < gap < 1e-13, SPEC


class TestTradedLater:
    """The same decisions traded one or two closes later, an exploratory check on the timing.

    ``bollinger.m`` reads a close and trades at that same close. Trading each
    decision's share counts one close later moves the mean daily return by less
    than a paired t-statistic of 2 would mark as more than chance, so the sample
    neither shows nor rules out a cost of the same-close trade. Two closes later
    the fall is not distinguishable from chance either. The check is
    exploratory: it spends the same sample, two delays were tried, and a day is not
    the few minutes a live order needs.
    """

    def test_one_close_later_gives_0_187184_and_1_015744(self, result: ExampleThreeTwo) -> None:
        later = traded_later(result.bollinger)
        assert later.apr == pytest.approx(0.18718411, abs=5e-9), SPEC
        assert later.sharpe == pytest.approx(1.01574417, abs=5e-9), SPEC
        assert (f"{later.apr:f}", f"{later.sharpe:f}") == ("0.187184", "1.015744"), SPEC

    def test_one_close_later_moves_the_apr_and_the_sharpe_ratio_up(
        self, result: ExampleThreeTwo
    ) -> None:
        band = result.bollinger
        later = traded_later(band)
        gaps = (later.apr - band.apr, later.sharpe - band.sharpe)
        assert (f"{gaps[0]:+f}", f"{gaps[1]:+f}") == ("+0.008935", "+0.051071"), SPEC

    def test_the_one_close_gain_has_a_paired_t_statistic_of_0_22(
        self, result: ExampleThreeTwo
    ) -> None:
        """The mean of the daily differences over its standard error, n − 1, 1,480 rows."""
        t = _paired_t(traded_later(result.bollinger).daily, result.bollinger.daily)
        assert t == pytest.approx(0.22101688, abs=5e-8), SPEC
        assert f"{t:.2f}" == "0.22"

    def test_two_closes_later_gives_0_091706_and_0_564122(self, result: ExampleThreeTwo) -> None:
        later = traded_later(result.bollinger, closes=2)
        assert later.apr == pytest.approx(0.09170573, abs=5e-9), SPEC
        assert later.sharpe == pytest.approx(0.56412244, abs=5e-9), SPEC
        t = _paired_t(later.daily, result.bollinger.daily)
        assert t == pytest.approx(-1.64622722, abs=5e-8), SPEC
        assert f"{t:.2f}" == "-1.65", SPEC
        assert (f"{later.apr:f}", f"{later.sharpe:f}") == ("0.091706", "0.564122"), SPEC

    @pytest.mark.parametrize("closes", [1, 2])
    def test_each_row_holds_the_shares_decided_closes_before(
        self, result: ExampleThreeTwo, closes: int
    ) -> None:
        band = result.bollinger
        later = traded_later(band, closes)
        prices = band.signal.prices
        assert np.isnan(later.positions[:closes]).all()
        np.testing.assert_allclose(
            later.positions[closes:] / prices[closes:],
            band.positions[:-closes] / prices[:-closes],
            equal_nan=True,
        )
        np.testing.assert_array_equal(later.units[closes:], band.units[:-closes])
        assert (later.units[:closes] == 0).all()

    def test_a_decision_earns_its_first_return_one_row_later(self, result: ExampleThreeTwo) -> None:
        band = result.bollinger
        first = int(np.flatnonzero(band.daily)[0])
        assert int(np.flatnonzero(traded_later(band).daily)[0]) == first + 1

    def test_no_delay_is_refused(self, result: ExampleThreeTwo) -> None:
        with pytest.raises(ValueError, match="at least one close"):
            traded_later(result.bollinger, closes=0)


class TestInWholeShares:
    """The band with GLD rounded to whole shares, an exploratory check on the rounding.

    Five sizes of unit were tried on the sample the rule was already run on, before costs, so
    the check says how much rounding moves the figures and not which size is best.
    """

    @pytest.mark.parametrize(
        ("y_shares", "apr", "sharpe"),
        [
            (1, "0.303890", "1.166332"),
            (10, "0.185074", "0.988697"),
            (38, "0.179456", "0.970705"),
            (100, "0.178020", "0.963912"),
            (1000, "0.178250", "0.964729"),
        ],
    )
    def test_the_figures_at_each_size(
        self, result: ExampleThreeTwo, y_shares: int, apr: str, sharpe: str
    ) -> None:
        rounded = in_whole_shares(result.bollinger, y_shares)
        assert (f"{rounded.apr:f}", f"{rounded.sharpe:f}") == (apr, sharpe), SPEC

    def test_every_leg_is_whole_and_within_half_a_share(self, result: ExampleThreeTwo) -> None:
        band = result.bollinger
        shares = in_whole_shares(band, 38).positions / band.signal.prices
        np.testing.assert_allclose(shares, np.round(shares), atol=1e-9)
        exact = 38 * band.positions / band.signal.prices
        np.testing.assert_allclose(shares[:, 1], exact[:, 1], atol=1e-9)
        gap = np.abs(shares[:, 0] - exact[:, 0]).max()
        assert 0.4 < gap <= 0.5 + 1e-9

    def test_one_share_holds_no_gld_on_685_of_the_1146_held_days(
        self, result: ExampleThreeTwo
    ) -> None:
        band = result.bollinger
        held = band.units != 0
        no_gld = in_whole_shares(band, 1).positions[:, 0] == 0
        assert (int((held & no_gld).sum()), int(held.sum())) == (685, 1146), SPEC
        np.testing.assert_array_equal(held & no_gld, held & (np.abs(band.signal.hedge) < 0.5))

    @pytest.mark.parametrize("y_shares", [0, -1, 1.5])
    def test_a_size_that_is_not_whole_or_is_below_one_is_refused(
        self, result: ExampleThreeTwo, y_shares: float
    ) -> None:
        with pytest.raises(ValueError, match="whole number"):
            in_whole_shares(result.bollinger, y_shares)

    def test_a_run_with_no_hedge_ratio_is_refused(self, sources) -> None:
        _, closes = sources
        x, y = closes[X_SYMBOL].to_numpy(dtype=float), closes[Y_SYMBOL].to_numpy(dtype=float)
        run_, _ = bollinger_band(price_spread.ratio(closes.index, x, y))
        with pytest.raises(ValueError, match="hedge ratio"):
            in_whole_shares(run_, 38)


class TestWhatMovesNothing:
    def test_lag_padding_with_0_or_nan_gives_the_same_returns(self, sources, result) -> None:
        """Neither mirror holds ``lag.m``. A NaN pad makes the first row's return NaN, and
        a zero pad divides by a price of 0, so the first row's profit is NaN over zero gross
        dollars. Either NaN is set to 0."""
        _, closes = sources
        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(price_spread, "lag1", _zero_padded_lag)
            zero_padded = example_three_two(closes)
        np.testing.assert_array_equal(zero_padded.bollinger.daily, result.bollinger.daily)


class TestTheRun:
    def test_it_prints_each_figure_beside_chans(self, sources, monkeypatch, capsys) -> None:
        monkeypatch.setattr(module, "read_sources", lambda *_a, **_k: sources)
        run()
        out = capsys.readouterr().out
        for line, figures in (
            ("Bollinger band, APR", ("0.178249", "0.178249", "17.8%")),
            ("Bollinger band, Sharpe ratio", ("0.964673", "0.964673", "0.96")),
            ("Linear rule, Example 3.1, APR", ("0.108335", "0.108335", "10.9%")),
            ("Linear rule, Example 3.1, Sharpe ratio", ("0.589651", "0.589651", "0.59")),
        ):
            row = next(r for r in out.splitlines() if r.strip().startswith(line + " "))
            assert row.split()[-3:] == list(figures), row
        lines = [r.strip() for r in out.splitlines()]
        header = lines.index(next(r for r in lines if r.startswith("Figure ")))
        assert lines[header].split() == ["Figure", "Computed", "Script", "Book"]
        assert lines[header + 1].startswith("Bollinger band, APR ")
        assert "inputdata_etf/gld.csv" in out and "inputdata_etf/uso.csv" in out
        assert out.count("lifted from inputData_ETF.mat") == 2
        assert "2006-05-24 to 2012-04-09, 1480 trading days after the first 20 are dropped" in out
        assert "z-score beyond 1 and exited at 0" in out
        assert "Exploratory" in out and "docs/replication-log.md carries the verdicts" in out


# --- the band on synthetic arrays ------------------------------------------------


def _bools(*rows: int, n: int = 6) -> np.ndarray:
    flags = np.zeros(n, dtype=bool)
    flags[list(rows)] = True
    return flags


NONE = _bools()


class TestBandUnits:
    """``band_units`` on arrays no real row reaches, for the rule and for issue 342."""

    def test_a_long_is_held_from_its_entry_until_its_exit(self) -> None:
        units = band_units(_bools(1), _bools(4), NONE, NONE)
        assert list(units) == [0, 1, 1, 1, 0, 0]

    def test_a_short_is_the_mirror_at_minus_1(self) -> None:
        units = band_units(NONE, NONE, _bools(2), _bools(3))
        assert list(units) == [0, 0, -1, 0, 0, 0]

    def test_a_row_with_no_signal_holds_yesterdays_units(self) -> None:
        """``fillMissingData``: a repeated entry changes nothing, and nothing decays."""
        units = band_units(_bools(1, 3), NONE, NONE, NONE)
        assert list(units) == [0, 1, 1, 1, 1, 1]

    def test_an_exit_with_nothing_held_holds_nothing(self) -> None:
        units = band_units(NONE, _bools(0, 2), NONE, _bools(1))
        assert list(units) == [0, 0, 0, 0, 0, 0]

    def test_an_exit_wins_a_row_that_also_enters(self) -> None:
        """``bollinger.m`` sets the entry and then the exit, so the exit is written last."""
        units = band_units(_bools(1, 3), _bools(3), NONE, NONE)
        assert list(units) == [0, 1, 1, 0, 0, 0]

    def test_an_entry_on_the_first_row_overwrites_its_0(self) -> None:
        """Row 1 is set to 0 before the entries are written, so an entry there stands."""
        assert band_units(_bools(0), NONE, NONE, NONE)[0] == 1
        assert band_units(NONE, NONE, _bools(0), NONE)[0] == -1

    def test_a_long_becomes_a_short_in_one_day(self) -> None:
        """At these thresholds a z-score above 1 also clears 0, so the long's exit and the
        short's entry fall on one row."""
        z = np.array([np.nan, -1.5, -0.5, 1.5, 0.5, -0.5])
        units = band_units(z < -1, z > 0, z > 1, z < 0)
        assert list(units) == [0, 1, 1, -1, -1, 0]

    def test_a_short_becomes_a_long_in_one_day(self) -> None:
        """The mirror: a z-score below −1 also clears 0, so the short's exit and the long's
        entry fall on one row."""
        z = np.array([np.nan, 1.5, 0.5, -1.5, -0.5, 0.5])
        units = band_units(z < -1, z > 0, z > 1, z < 0)
        assert list(units) == [0, -1, -1, 1, 1, 0]

    def test_a_long_and_a_short_held_together_net_to_0(self) -> None:
        """Bands whose exits sit beyond the other side's entry can hold both at once."""
        units = band_units(_bools(1), NONE, _bools(2), NONE)
        assert list(units) == [0, 1, 0, 0, 0, 0]

    def test_a_z_score_of_exactly_minus_1_or_1_enters_nothing(self) -> None:
        z = np.array([0.5, -1.0, 1.0, -1.0, 1.0, 0.5])
        units = band_units(z < -1, z > 0, z > 1, z < 0)
        assert list(units) == [0, 0, 0, 0, 0, 0]

    def test_a_z_score_of_exactly_0_exits_nothing(self) -> None:
        z = np.array([0.5, -1.5, 0.0, 0.0, 1.5, 0.0])
        units = band_units(z < -1, z > 0, z > 1, z < 0)
        assert list(units) == [0, 1, 1, 1, -1, -1]

    def test_a_nan_z_score_holds_yesterdays_units(self) -> None:
        """A NaN compares false on all four, so a NaN row signals nothing."""
        z = np.array([np.nan, -1.5, np.nan, np.nan, 0.5, np.nan])
        with np.errstate(invalid="ignore"):
            units = band_units(z < -1, z > 0, z > 1, z < 0)
        assert list(units) == [0, 1, 1, 1, 0, 0]

    def test_the_kalman_filters_exits_on_the_entry_band(self) -> None:
        """``KF_beta_EWA_EWC.m`` exits a long at ``e > -sqrt(Q)``, its own entry band."""
        e = np.array([0.0, -2.0, -1.5, -0.5, 2.0, 0.5])
        root_q = np.ones(6)
        units = band_units(e < -root_q, e > -root_q, e > root_q, e < root_q)
        assert list(units) == [0, 1, 1, 0, -1, 0]

    def test_four_arrays_of_another_length_are_refused(self) -> None:
        with pytest.raises(ValueError, match="one length"):
            band_units(_bools(), _bools(), _bools(), _bools(n=5))

    def test_a_two_dimensional_array_is_refused(self) -> None:
        flags = np.zeros((3, 2), dtype=bool)
        with pytest.raises(ValueError, match="one-dimensional"):
            band_units(flags, flags, flags, flags)

    @pytest.mark.parametrize("slot", range(4))
    @pytest.mark.parametrize("dtype", [int, float])
    def test_an_array_of_0s_and_1s_in_place_of_a_boolean_is_refused(self, slot, dtype) -> None:
        """An integer array indexes by position, so ``[0, 1, 0, 0, 0, 0]`` would set rows 0
        and 1 rather than row 1, silently. Every slot is checked, entries and exits both."""
        arrays = [NONE, NONE, NONE, NONE]
        arrays[slot] = _bools(1).astype(dtype)
        with pytest.raises(ValueError, match="four boolean arrays"):
            band_units(*arrays)


DAYS = pd.bdate_range("2020-01-01", periods=8)


class TestTheBandOnASignal:
    def test_the_thresholds_reach_the_comparisons(self) -> None:
        """Every real-data pin runs at 1 and 0, so a band that dropped either would hide."""
        x = np.arange(1.0, 9.0)
        signal = price_spread.price_spread(
            DAYS, x, 3.0 * x + np.array([0.1, -0.2, 0.3, 0.0, -0.1, 0.2, -0.3, 0.1]), 3
        )
        z = zscore(signal.value, 3)
        with np.errstate(invalid="ignore"):
            for entry, exit_ in ((1, 0), (0.5, 0), (0.5, -0.5), (2, 1)):
                run_, traded = bollinger_band(signal, 3, entry, exit_)
                np.testing.assert_array_equal(traded, z)
                np.testing.assert_array_equal(
                    run_.units, band_units(z < -entry, z > -exit_, z > entry, z < exit_)
                )
                np.testing.assert_array_equal(
                    run_.positions, run_.units[:, None] * signal.unit_dollars
                )

    @pytest.mark.parametrize(
        ("z", "units"),
        [
            ([np.nan, -1.0, 1.0, -1.0, 1.0], [0, 0, 0, 0, 0]),
            ([np.nan, -1.5, 0.0, 1.5, 0.0], [0, 1, 1, -1, -1]),
        ],
    )
    def test_a_z_score_on_a_band_edge_trades_as_the_script_does(
        self, monkeypatch, z, units
    ) -> None:
        """``bollinger.m`` compares strictly, so exactly −1 or 1 enters nothing and exactly
        0 exits nothing. No real row lands on an edge, so the z-score is planted."""
        x = np.arange(1.0, 9.0)
        signal = price_spread.price_spread(DAYS, x, 3.0 * x + 0.1 * (-1.0) ** x, 3)
        monkeypatch.setattr(module, "zscore", lambda *_a, **_k: np.array(z))
        run_, _ = bollinger_band(signal, 3)
        assert list(run_.units) == units

    def test_another_lookback_reaches_the_z_score_and_the_linear_rule(self, sources) -> None:
        _, closes = sources
        result = example_three_two(closes, lookback=10)
        assert len(result.bollinger.daily) == 1490
        assert np.flatnonzero(np.isfinite(result.zscore))[0] == 9
        np.testing.assert_array_equal(
            result.linear.daily,
            price_spread.linear_mean_reversion(result.bollinger.signal, 10).daily,
        )


class TestTheRefusals:
    def test_main_lets_any_other_error_through_as_itself(self, monkeypatch) -> None:
        def fail(*_a, **_k):
            raise ValueError("a bug, not a refusal")

        monkeypatch.setattr(module, "read_sources", fail)
        monkeypatch.setattr("sys.argv", ["bollinger"])
        with pytest.raises(ValueError, match="a bug, not a refusal"):
            main()

    @pytest.mark.parametrize(
        "refusal",
        [
            VintageUnavailable("no committed vintage is lifted from inputData_ETF.mat"),
            WindowCrossesScaleBreak("inputdata_etf/uso.csv changes scale on 2009-01-02"),
        ],
    )
    def test_main_prints_a_refusal_as_one_line(self, monkeypatch, refusal) -> None:
        def refuse(*_a, **_k):
            raise refusal

        monkeypatch.setattr(module, "read_sources", refuse)
        monkeypatch.setattr("sys.argv", ["bollinger"])
        with pytest.raises(SystemExit) as stopped:
            main()
        assert str(stopped.value) == str(refusal)


POST = Path(__file__).resolve().parents[1] / "blog" / "bollinger-band-lessons.md"


def _paired_t(later: np.ndarray, base: np.ndarray) -> float:
    """The mean daily return difference over its standard error, with n − 1."""
    difference = later - base
    return float(difference.mean() / (difference.std(ddof=1) / np.sqrt(len(difference))))


def _exit_rows(units: np.ndarray) -> set[int]:
    return set((np.flatnonzero((units[:-1] != 0) & (units[1:] == 0)) + 1).tolist())


class TestThePostQuotesThePins:
    """One copy of each figure the post takes from the run, read from the post itself.

    That includes the file's save date, its 67 ETFs, its 1,500 days and their span,
    and the rule's thresholds. Other copies of the same figure elsewhere in the post
    are not always read, and neither are its alt text and caption. The tests above
    derive these numbers and the prose states them, so before this class a typo in
    the post passed every test. Round 1 of the post's review changed 71 of its
    numbers one at a time, and none failed a test.

    Of Example 3.1's figures, only those the band's run recomputes are read here: the
    linear rule's computed APR and Sharpe ratio, its deepest drawdown and longest spell
    below a high, its 1,460 changes of units and the hedge ratio's 334 days below zero.
    The book's figures and Kindle locations are not read here.
    """

    text = POST.read_text("utf-8")

    def test_the_file(self, sources) -> None:
        legs, closes = sources
        (saved,) = {leg.saved_date for leg in legs}
        *_, count = LIFTED_SOURCES[SOURCE_FILE]
        words = {2: "two"}
        assert (
            f"`{SOURCE_FILE}`, saved on {saved}, which this repository split into one CSV per "
            f"ETF. It holds {count} ETFs over {len(closes):,} trading days, from "
            f"{closes.index[0].date()} to {closes.index[-1].date()}, and the script reads "
            f"{words[len(legs)]} of them."
        ) in self.text

    def test_the_rule_s_thresholds(self) -> None:
        entry, exit_ = f"{ENTRY_ZSCORE:g}", f"{EXIT_ZSCORE:g}"
        assert (
            f"Buy one unit when the z-score falls below −{entry}. Sell one unit short when it "
            f"rises above {entry}."
        ) in self.text
        assert (
            f"Close a long when the z-score rises above {exit_}, which is where the spread "
            f"crosses back through its average. Close a short when the z-score falls below "
            f"{exit_}."
        ) in self.text

    def test_the_band_s_figures(self, result: ExampleThreeTwo) -> None:
        band = result.bollinger
        assert (
            "The transcription reproduces both figures the script prints to six decimals, "
            f"an APR of {band.apr:.6f} and a Sharpe ratio of {band.sharpe:.6f}."
        ) in self.text
        assert f"\\text{{Computed}} & {band.apr:.6f} & {band.sharpe:.6f}" in self.text

    def test_the_traded_days(self, result: ExampleThreeTwo) -> None:
        days = result.bollinger.signal.days
        first_z = int(np.flatnonzero(np.isfinite(result.zscore))[0])
        first_return = int(np.flatnonzero(result.bollinger.daily)[0])
        assert result.bollinger.units[first_z] != 0
        assert f"so its returns run over the {len(days):,} days from {days[0].date()}." in self.text
        assert (
            f"The z-score’s {LOOKBACK}-day standard deviation is taken of the spread, so it needs "
            f"{first_z + 1} spreads and first exists on {days[first_z].date()}. The band enters "
            "its first position that day, and the position earns its first return on "
            f"{days[first_return].date()}"
        ) in self.text
        assert (
            f"So the first {first_return} of the {len(days):,} days, from {days[0].date()} to "
            f"{days[first_return - 1].date()}, earn nothing"
        ) in self.text

    def test_the_formulas_for_the_apr_and_the_sharpe_ratio(self, result: ExampleThreeTwo) -> None:
        band = result.bollinger
        daily, year = band.daily, TRADING_DAYS
        days = len(daily)
        growth = float(np.prod(1 + daily))
        mean, deviation = float(daily.mean()), float(daily.std(ddof=1))
        # The two equations as the post writes them, against what the run computes.
        assert growth ** (year / days) - 1 == pytest.approx(band.apr, abs=1e-12), SPEC
        assert np.sqrt(year) * mean / deviation == pytest.approx(band.sharpe, abs=1e-12), SPEC
        assert f"`N` is the number of days, {days:,} on Chan’s file" in self.text
        assert f"The script takes a year as {year} trading days." in self.text
        assert f"(1 + r_t) \\right)^{{{year}/N}} - 1" in self.text
        assert f"\\text{{Sharpe}} &= \\sqrt{{{year}}} \\cdot \\frac{{\\bar{{r}}}}{{s}}" in self.text
        assert "s &= \\sqrt{\\frac{1}{N-1} \\sum_{t=1}^{N} (r_t - \\bar{r})^2}" in self.text
        assert (
            f"\\$1 grows to \\${growth:.4f} over the {days:,} days, which is about "
            f"{days / year:.2f} years. Raising {growth:.4f} to the power `{year}/{days}` and "
            f"subtracting 1 gives {band.apr:.3f}, the {band.apr:.1%}".replace("%", " percent.")
        ) in self.text
        assert (
            f"the daily returns average {mean * 100:.4f} percent, and their standard deviation is "
            f"{deviation * 100:.4f} percent. The first divided by the second is "
            f"{mean / deviation:.4f}, and multiplying by `√{year}`, about "
            f"{np.sqrt(year):.2f}, gives {band.sharpe:.2f}."
        ) in self.text

    def test_the_square_root_of_a_year(self, result: ExampleThreeTwo) -> None:
        daily, year = result.bollinger.daily, TRADING_DAYS
        yearly, deviation = year * daily.mean(), np.sqrt(year) * daily.std(ddof=1)
        assert yearly / deviation == pytest.approx(result.bollinger.sharpe, abs=1e-12), SPEC
        assert f"### Why the Sharpe ratio multiplies by `√{year}`\n" in self.text
        assert f"\\text{{yearly return}} &= {year} \\cdot \\bar{{r}}" in self.text
        assert f"&= \\sqrt{{{year} \\cdot s^2}} \\\\\n&= \\sqrt{{{year}}} \\cdot s\n" in self.text
        assert (
            f"leaves `{year}/√{year}` in front of `r̄/s`, and that fraction equals `√{year}`."
        ) in self.text
        assert (
            f"the yearly return is {year} times the daily average, or {yearly * 100:.2f} percent, "
            f"and the yearly standard deviation is `√{year}` times the daily one, or "
            f"{deviation * 100:.2f} percent. Their ratio is the same {yearly / deviation:.2f}."
        ) in self.text

    def test_lesson_4_s_whole_shares(self, result: ExampleThreeTwo) -> None:
        band = result.bollinger
        day = band.signal.days.get_loc("2008-05-21")
        hedge = band.signal.hedge[day]
        x, y = band.signal.prices[day]
        assert f"On {band.signal.days[day].date()} it was {hedge:.4f}. An account" in self.text
        one, some = round(hedge), round(38 * hedge)
        assert (
            f"the GLD leg rounds from {hedge:.2f} shares to {one}, which is off by "
            f"{abs(one / hedge - 1) * 100:.0f} percent."
        ) in self.text
        assert (
            f"it rounds from {38 * hedge:.2f} shares to {some}, which is off by "
            f"{abs(some / (38 * hedge) - 1) * 100:.1f} percent. That bundle’s gross value was "
            f"\\${38 * y + some * x:,.0f}"
        ) in self.text
        rows = [("Not rounded", band)]
        rows += [(f"{size:,}", in_whole_shares(band, size)) for size in (1000, 100, 38, 10, 1)]
        table = " \\\\\n".join(
            f"\\text{{{label}}} & {run_.apr * 100:.1f}\\% & {run_.sharpe:.2f}"
            for label, run_ in rows
        )
        assert f"\\hline\n{table}\n\\end{{array}}" in self.text
        held = band.units != 0
        no_gld = in_whole_shares(band, 1).positions[:, 0] == 0
        assert (
            f"that happens on {int((held & no_gld).sum())} of the {int(held.sum()):,} days the "
            "band holds a unit."
        ) in self.text

    def test_a_turn_to_the_other_side(self, result: ExampleThreeTwo) -> None:
        band = result.bollinger
        units, days = band.units, band.signal.days
        turns = np.flatnonzero(np.abs(np.diff(units)) == 2) + 1
        day = turns[0]
        # The sketch draws the sixteen days from 2006-07-27 and rings the twelfth.
        assert day - days.get_loc("2006-07-27") == 11
        assert (units[day - 1], units[day]) == (1, -1)
        uso = 100
        before, after = (round(uso * band.signal.hedge[i]) for i in (day - 1, day))
        assert (
            f"On {days[day].date()}, the day the sketch above rings, the band turned from long to "
            f"short. With a unit of {uso} USO shares, it held {uso} USO long and {before} GLD "
            f"short after the close before. It wanted {uso} USO short and {after} GLD long, so "
            "the orders were:"
        ) in self.text
        assert (
            f"- **USO:** sell {2 * uso} shares. The first {uso} close the long, and the next "
            f"{uso} open a short,"
        ) in self.text
        assert (
            f"- **GLD:** buy {before + after} shares. The first {before} close the short, and the "
            f"next {after} open a long."
        ) in self.text
        assert f"Chan’s file has {len(turns)} such turns in {len(units):,} days." in self.text

    def test_the_size_the_cap_bounds(self, result: ExampleThreeTwo) -> None:
        band = result.bollinger
        assert set(np.unique(band.units)) == {-1.0, 0.0, 1.0}
        assert "The band only ever holds −1, 0 or 1 unit." in self.text
        day = band.signal.days.get_loc("2008-05-21")
        z, milder = result.zscore.copy(), -1.5
        assert band.units[day] == 1
        # The same day at a milder z-score still past the entry holds the same unit.
        z[day] = milder
        with np.errstate(invalid="ignore"):
            units = band_units(
                z < -ENTRY_ZSCORE, z > -EXIT_ZSCORE, z > ENTRY_ZSCORE, z < EXIT_ZSCORE
            )
        assert units[day] == band.units[day]
        size = f"{abs(result.zscore[day]):.2f}"
        assert result.zscore[day] < 0
        assert (
            f"On {band.signal.days[day].date()}, for example, the z-score was −{size} and the band "
            f"held one unit. At a z-score of −{abs(milder):.2f} it would have held the same one "
            "unit. That unit’s gross value, the dollar size of its two legs added together, was "
            f"\\${np.abs(band.positions[day]).sum():.0f}."
        ) in self.text

    def test_lesson_2_s_comparison(self, result: ExampleThreeTwo) -> None:
        band, linear = result.bollinger, result.linear
        assert (
            f"The APR rises from {linear.apr:.6f} to {band.apr:.6f}, by "
            f"{band.apr - linear.apr:.6f}. The Sharpe ratio rises from {linear.sharpe:.6f} to "
            f"{band.sharpe:.6f}, by {band.sharpe - linear.sharpe:.6f}."
        ) in self.text

    @pytest.mark.parametrize(
        ("rule", "name"), [("bollinger", "The band"), ("linear", "The linear rule")]
    )
    def test_lesson_2_s_drawdowns(self, result: ExampleThreeTwo, rule, name) -> None:
        run_ = getattr(result, rule)
        days = run_.signal.days
        cumret = np.cumprod(1 + run_.daily) - 1
        deepest, rows = calculate_max_dd(cumret)
        _, drawdown, duration = drawdown_path(cumret)
        last = int(np.argmax(duration))
        first = last - rows + 1
        trough = days[int(np.argmin(drawdown))].date()
        assert (
            f"**{name}.** Its deepest drawdown is −{-100 * deepest:.2f} percent, with its trough "
            f"on {trough}. Its longest spell below a high lasts {rows} trading days, from "
            f"{days[first].date()} to {days[last].date()}."
        ) in self.text
        assert f"the same high, on {days[first - 1].date()}." in self.text

    def test_lesson_2_s_spells(self, result: ExampleThreeTwo) -> None:
        (band, band_rows), (linear, linear_rows) = (
            calculate_max_dd(np.cumprod(1 + run_.daily) - 1)
            for run_ in (result.bollinger, result.linear)
        )
        assert band > linear and 2 * band_rows < linear_rows
        assert (
            "The band falls less far and regains its high in less than half the time."
        ) in self.text

    def test_lesson_3_s_divisor(self, result: ExampleThreeTwo, by_n: ExampleThreeTwo) -> None:
        n = LOOKBACK
        assert (
            f"Over {n} days, the standard deviation with divisor `n` equals the one with divisor "
            f"`n − 1` multiplied by `√({n - 1}/{n})`."
        ) in self.text
        assert (
            "so every z-score built with divisor `n` is the one built with `n − 1` multiplied by "
            f"`√({n}/{n - 1})`."
        ) in self.text
        assert (
            f"&= \\frac{{\\sqrt{{{n}}}}}{{\\sqrt{{{n - 1}}}}}\\; z^{{(n-1)}}_t \\\\\n"
            f" &= \\sqrt{{\\tfrac{{{n}}}{{{n - 1}}}}}\\; z^{{(n-1)}}_t "
            f"\\approx {np.sqrt(n / (n - 1)):.4f}\\, z"
        ) in self.text

        def beyond(z: np.ndarray) -> int:
            return int((np.abs(z[np.isfinite(z)]) > ENTRY_ZSCORE).sum())

        assert (
            f"the z-score exists on {int(np.isfinite(result.zscore).sum()):,} of the "
            f"{len(result.zscore):,} days. It sits beyond ±1 on {beyond(result.zscore)} of them "
            f"with divisor `n − 1` and on {beyond(by_n.zscore)} with divisor `n`."
        ) in self.text
        days = result.bollinger.signal.days
        n_less_1, n = _exit_rows(result.bollinger.units), _exit_rows(by_n.bollinger.units)
        (extra,) = n - n_less_1
        held = by_n.bollinger.units[:extra]
        entered = int(np.flatnonzero(held != held[-1])[-1]) + 1
        assert (
            f"All {len(n_less_1)} exits with divisor `n − 1` fall on the same days with "
            f"divisor `n`, but the run with divisor `n` has a {len(n)}th, on {days[extra].date()}. "
            f"It closes a "
            f"short entered on {days[entered].date()}"
        ) in self.text
        finite = np.isfinite(result.zscore)
        z, zn = np.abs(np.where(finite, result.zscore, 0)), np.abs(np.where(finite, by_n.zscore, 0))
        only_n = np.flatnonzero((zn > ENTRY_ZSCORE) & (z <= ENTRY_ZSCORE))
        side_n = -np.sign(by_n.zscore[only_n])
        already = int((by_n.bollinger.units[only_n - 1] == side_n).sum())
        words = {12: "Twelve"}
        assert (
            f"on {beyond(by_n.zscore)} with divisor `n`. {words[already]} of the {len(only_n)} "
            "extra days fall while a unit is already held on the side they would enter, so they "
            "change nothing."
        ) in self.text
        opened = only_n[by_n.bollinger.units[only_n - 1] != side_n]
        assert len(opened) == len(only_n) - already
        assert not by_n.bollinger.units[opened - 1].any()
        assert by_n.bollinger.units[opened].all()
        assert not result.bollinger.units[opened].any()
        words = {9: "nine"}
        assert (
            f"On each of the other {words[len(opened)]}, the run with divisor `n` opens a "
            "position from flat while the run with divisor `n − 1` stays flat that day."
        ) in self.text
        differ = int((result.bollinger.units != by_n.bollinger.units).sum())
        short = extra - entered
        words = {7: "seven", 8: "eight"}
        assert (
            f"The units differ on {differ} days. On {words[short]} of them, the run with "
            f"divisor `n` holds that short. On the other {words[differ - short]}, it enters a "
            f"position one day before the run with divisor `n − 1` does. Those {differ} days are "
            "enough to move both figures."
        ) in self.text
        band, moved = result.bollinger, by_n.bollinger
        assert (
            f"**The APR** becomes {moved.apr:.6f}, up by {moved.apr - band.apr:.6f}. The book’s "
            f"rounding would print it as {100 * moved.apr:.1f} percent."
        ) in self.text
        assert (
            f"**The Sharpe ratio** becomes {moved.sharpe:.6f}, up by "
            f"{moved.sharpe - band.sharpe:.6f}. The book would print {moved.sharpe:.2f}."
        ) in self.text

    def test_lesson_3_s_factor_cancels(
        self, result: ExampleThreeTwo, by_n: ExampleThreeTwo
    ) -> None:
        n, less_1, with_n = LOOKBACK, result.linear, by_n.linear
        factor = np.sqrt(n / (n - 1))
        # The equations as the post writes them, against what the two linear runs hold and earn.
        assert np.allclose(less_1.units, -result.zscore, rtol=1e-12, equal_nan=True), SPEC
        assert np.allclose(with_n.units, factor * less_1.units, rtol=1e-9, equal_nan=True), SPEC
        prices, one_unit = less_1.signal.prices, less_1.signal.unit_dollars
        profit = (one_unit[:-1] * (prices[1:] / prices[:-1] - 1)).sum(axis=1)
        gross = np.abs(one_unit[:-1]).sum(axis=1)
        for run_ in (less_1, with_n):
            held = run_.units[:-1]
            traded = np.isfinite(held)
            assert traded.sum() > 1_400
            earned = held[traded] * profit[traded] / (np.abs(held[traded]) * gross[traded])
            assert np.allclose(run_.daily[1:][traded], earned, atol=1e-12), SPEC
        assert np.allclose(with_n.daily, less_1.daily, atol=1e-12), SPEC
        root = f"\\sqrt{{\\tfrac{{{n}}}{{{n - 1}}}}}"
        assert (
            "u^{(n)}_t &= -z^{(n)}_t \\\\\n"
            f" &= -{root}\\; z^{{(n-1)}}_t \\\\\n"
            f" &= {root}\\; u^{{(n-1)}}_t \\\\\n"
            "r^{(n)}_t &= \\frac{u^{(n)}_{t-1}\\, P_t}"
            "{\\left|u^{(n)}_{t-1}\\right| G_{t-1}} \\\\\n"
            f" &= \\frac{{{root}\\; u^{{(n-1)}}_{{t-1}}\\, P_t}}"
            f"{{{root}\\, \\left|u^{{(n-1)}}_{{t-1}}\\right| G_{{t-1}}}} \\\\\n"
            " &= \\frac{u^{(n-1)}_{t-1}\\, P_t}"
            "{\\left|u^{(n-1)}_{t-1}\\right| G_{t-1}} \\\\\n"
            " &= r^{(n-1)}_t\n"
        ) in self.text

    def test_lesson_3_s_absolute_value(self, result: ExampleThreeTwo) -> None:
        # The invented example, through the code that computes the return: one ETF, held short.
        units, gross, gain = -2, 250, 5
        prices = np.array([[gross], [gross + gain]], dtype=float)
        loss = daily_returns(units * prices, prices)[1]
        assert loss == pytest.approx(units * gain / (abs(units) * gross), abs=1e-15)
        assert loss == pytest.approx(-0.02, abs=1e-15)
        assert units * gain / (units * gross) == abs(units * gain) / (abs(units) * gross) == 0.02
        assert (
            f"Suppose the rule is two units short, one unit’s gross dollars are \\${gross}, and "
            f"one unit then gains \\${gain}. The position loses \\${-units * gain} on "
            f"\\${-units * gross}, a return of −{-loss * 100:.0f} percent. With no absolute value, "
            f"−{-units * gain} divided by −{-units * gross} would show that loss as a gain of "
            f"{-loss * 100:.0f} percent."
        ) in self.text
        # On Chan's file, the linear rule earns the sign of its units times one unit's return.
        run_ = result.linear
        one_unit = daily_returns(run_.signal.unit_dollars, run_.signal.prices)[1:]
        held = run_.units[:-1]
        traded = np.isfinite(held)
        assert {-1, 1} == set(np.sign(held[traded]))
        assert np.allclose(
            run_.daily[1:][traded], np.sign(held[traded]) * one_unit[traded], atol=1e-12
        ), SPEC
        assert (
            "\\frac{u_{t-1}\\, P_t}{\\left|u_{t-1}\\right| G_{t-1}} = "
            "\\operatorname{sign}(u_{t-1})\\, \\frac{P_t}{G_{t-1}}\n"
        ) in self.text

    def test_lesson_3_s_averages(self, by_n: ExampleThreeTwo) -> None:
        value = by_n.bollinger.signal.value
        gap = np.nanmax(np.abs(smart_moving_avg(value, LOOKBACK) - moving_avg(value, LOOKBACK)))
        assert 1e-14 < gap < 1e-13
        assert "That leaves them less than 10⁻¹³ apart on every day" in self.text

    def test_lesson_4_s_counts(self, result: ExampleThreeTwo) -> None:
        units = result.bollinger.units
        assert (
            f"Over the {len(units):,} days its returns run over, it is short on "
            f"{int((units == -1).sum())}, flat on {int((units == 0).sum())} and long on "
            f"{int((units == 1).sum())}. The {int((units == 0).sum())} flat days include the "
            f"{int(np.isnan(result.zscore).sum())} before the z-score first exists."
        ) in self.text
        negative = result.bollinger.signal.hedge < 0
        assert f"the hedge ratio below zero on {int(negative.sum())} days of the same" in self.text
        both = int(((units == 0) & negative).sum())
        assert f"flat with the hedge ratio below zero on only {both} days." in self.text
        linear = result.linear.units
        changes = int(np.count_nonzero(np.diff(units)))
        linear_changes = int(np.count_nonzero(np.diff(linear[np.isfinite(linear)])))
        assert (
            f"The band’s units change on {changes} days, against {linear_changes:,} for the "
            "linear rule"
        ) in self.text
        before, after = units[:-1], units[1:]
        entries = int(((before == 0) & (after != 0)).sum())
        exits = int(((before != 0) & (after == 0)).sum())
        assert f"**{entries} entries**" in self.text
        assert f"**{exits} exits**" in self.text
        assert f"**{int((before * after == -1).sum())} turns**" in self.text
        assert units[0] == 0 and units[-1] != 0
        words = {1: "one"}
        assert (
            "The run starts flat and ends holding a unit, so it has "
            f"{words[entries - exits]} more entry than exit."
        ) in self.text

    def test_the_closes_are_yahoo_s(self, sources) -> None:
        """Every GLD close in Chan's file equals the committed raw yfinance close to the cent."""
        _, closes = sources
        yahoo = pd.read_csv(
            POST.parents[1] / "data" / "gld_20yr_prices_unadjusted.csv",
            skiprows=3,
            header=None,
            index_col=0,
            parse_dates=True,
        )[1]
        chan = closes["GLD"]
        both = pd.concat([chan, yahoo.reindex(chan.index)], axis=1).dropna()
        assert len(both) == len(chan) == 1500
        assert (both.iloc[:, 0].round(2) == both.iloc[:, 1].round(2)).all()
        assert (
            f"All {len(both):,} of the file’s GLD closes equal Yahoo Finance’s close for the "
            "same day to the cent"
        ) in self.text

    def test_the_count_of_questions_matches_the_list(self) -> None:
        """The closing list's opening sentence names as many questions as it holds."""
        section = self.text.split("## What this replication cannot say", 1)[1]
        section = section.split("\n## ", 1)[0]
        items = [line for line in section.splitlines() if re.match(r"\d+\. \*\*", line)]
        words = {4: "Four", 5: "Five", 6: "Six"}
        assert f"{words[len(items)]} questions are beyond it." in section
