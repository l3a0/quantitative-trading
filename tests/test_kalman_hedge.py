"""The pins for *Algorithmic Trading*'s Kalman filter hedge ratio on EWA and EWC.

The script is ``KF_beta_EWA_EWC.m``, at Kindle locations 1633 to 1726.

This file is the single authority for every number a prose surface quotes
about this replication and the findings beside it, with two exceptions,
both in ``blog/kalman-hedge-lessons.md``. The post's figure has its own pins
in ``tests/test_kalman_hedge_figures.py``. Its two sketches' figures, the day
of 2007-05-15 among them, have theirs in
``tests/test_kalman_hedge_whiteboard.py``. ``TestWhatThePostQuotes`` reads
at least one copy in the post of each run figure it quotes against the run. README
lists what the post says that nothing pins. ``docs/replication-log.md``
Entry 32 carries the verdicts and points here row by row.

Every pin reads one vintage and one specification, so both are stated once
here and carried in every figure's failure message as :data:`SPEC`.

- **Vintage.** ``inputdata_etf/ewa.csv`` and ``inputdata_etf/ewc.csv``, two of
  the 67 ETFs lifted from Chan's ``inputData_ETF.mat``, git blob ``261718b``,
  chan-mat, adjusted, saved 2012-04-10, 1,500 days from 2006-04-26 to
  2012-04-09, read through ``chan.series.load_panel``.
- **Specification.** ``KF_beta_EWA_EWC.m``, git blob ``e2f8a62`` at
  EpchanPreview ``e4bc46f``, as ``chan.kalman_hedge`` transcribes it. EWC's
  close regressed on EWA's close and a column of ones by a Kalman filter with
  ``delta`` 0.0001 and ``Ve`` 0.001, its state and covariance starting at 0.
  One unit long while the forecast error is below ``−sqrt(Q)``, one unit
  short while it is above ``sqrt(Q)``, each exiting on its own entry band,
  carried forward by ``fillMissingData``. Positions are ``[−slope, 1]`` of
  EWA and EWC. The return is profit over gross dollars with a NaN day set to
  0, the APR is compounded over 252 days a year and the Sharpe ratio uses
  MATLAB's n − 1 ``std``, over all 1,500 rows.

Each figure is pinned twice. Once at the six decimals the script's comment
prints, and once at eight, so a later change cannot move it inside the printed
digits unnoticed. The book's rounding at location 1726 is pinned beside them.

Location 1726's two claims about the filter's state carry no verdict, by the
owner's ruling of 2026-10-06 on issue 342, because the only criteria available
for them were written after a run. ``TestTheSlopeFinding`` and
``TestTheInterceptFinding`` pin what can be read against them.

Exploratory. Reproducing Chan's figures spends the 2006 to 2012 sample on a
rule he chose. It first ran here on 2026-10-06.
"""

from __future__ import annotations

import io
import re
from contextlib import redirect_stdout

import numpy as np
import pandas as pd
import pytest
from ithildincore.timeseries import ols

from chan import after_costs, paths
from chan import kalman_hedge as module
from chan.kalman_hedge import (
    BOOK_APR_PERCENT,
    BOOK_SHARPE,
    DELTA,
    QUIET_ROWS,
    ROLLING_DAYS,
    SCRIPT_APR,
    SCRIPT_SHARPE,
    SOURCE_FILE,
    VE,
    KalmanHedge,
    X,
    Y,
    band_signals,
    intercept_findings,
    kalman_filter,
    kalman_hedge,
    main,
    read_sources,
    rolling_falls,
    run,
    slope_findings,
    trade,
)
from chan.khandani_lo import ONE_WAY_COST, TRADING_DAYS, plain_sharpe
from chan.khandani_lo_book_two import compounded_apr, matches
from chan.series import WindowCrossesScaleBreak, load_panel
from chan.vintage import VintageUnavailable
from tests.support.committed_vintages import LIFTED_SOURCES
from tests.support.post_tables import either_way, not_found_once, tables

POST = paths.REPO_ROOT / "blog" / "kalman-hedge-lessons.md"

SPEC = (
    "inputdata_etf/ EWA and EWC closes over 1,500 days, KF_beta_EWA_EWC.m's Kalman filter "
    "with delta 0.0001 and Ve 0.001 from a zero start, one unit entered beyond +/- sqrt(Q) "
    "and exited on the same band, profit over gross dollars, compounded APR, n - 1 Sharpe "
    "ratio, 1,500 rows"
)


@pytest.fixture(scope="module")
def sources():
    return read_sources()


@pytest.fixture(scope="module")
def closes(sources) -> pd.DataFrame:
    return sources[1]


@pytest.fixture(scope="module")
def result(closes) -> KalmanHedge:
    return kalman_hedge(closes)


@pytest.fixture
def no_arguments(monkeypatch):
    """``main`` parses ``sys.argv``, which under pytest holds pytest's own arguments."""
    monkeypatch.setattr("sys.argv", ["chan.kalman_hedge"])


class TestAfterCosts:
    """Entry 32 after 5 bp a side, exploratory, on the span the entry already read."""

    def test_the_sharpe_ratio_at_5_bp_a_side(self, closes) -> None:
        row = after_costs.kalman_pair(closes)
        assert row.before == pytest.approx(2.361162, abs=5e-7), SPEC
        assert row.after == pytest.approx(1.4971, abs=5e-5), SPEC
        assert row.break_even == pytest.approx(0.001289, abs=5e-7), SPEC
        assert row.traded.mean() == pytest.approx(0.7329, abs=5e-5), SPEC

    def test_a_little_more_cost_takes_it_under_the_ratio_its_span_needs(self, closes) -> None:
        """The ranking needs 1.35, which the row crosses between 5.8 and 5.9 bp a side."""
        row = after_costs.kalman_pair(closes)
        assert row.after_at(0.00058) == pytest.approx(1.3528, abs=5e-5), SPEC
        assert row.after_at(0.00059) == pytest.approx(1.3346, abs=5e-5), SPEC
        assert row.after_at(0.0010) == pytest.approx(0.5673, abs=5e-5), SPEC

    @pytest.mark.parametrize(
        ("tick", "after"), [(1 / 8, -3.9884), (1 / 16, -0.4602), (0.02, 1.5360), (0.01, 1.9574)]
    )
    def test_at_half_a_price_step_a_side(self, closes, tick, after) -> None:
        """What it keeps on this span at the steps of 1996 to 2001, then at one and two cents."""
        row = after_costs.kalman_pair(closes, tick=tick)
        assert row.after == pytest.approx(after, abs=5e-5), SPEC

    def test_the_filters_settings_are_in_dollars(self, closes) -> None:
        """Its two variances are fixed numbers, so the same returns at a lower price
        level make a different rule. A vendor's dividend adjustment moves that level."""
        after = {f: after_costs.kalman_pair(closes * f).after for f in (0.9, 0.8, 0.6)}
        assert after == pytest.approx({0.9: 1.4207, 0.8: 1.2881, 0.6: 1.0691}, abs=5e-5), SPEC

    def test_trading_one_close_late_loses_the_edge(self, closes) -> None:
        """The rule earns from the close it signals on. Holding the same shares from
        the next close keeps 0.4372 of the 2.3612 before costs and loses after them."""
        late = after_costs.kalman_pair(closes, closes_late=1)
        assert late.before == pytest.approx(0.4372, abs=5e-5), SPEC
        assert late.after == pytest.approx(-0.5120, abs=5e-5), SPEC

    def test_the_years_after_2009_lose_after_costs(self, closes) -> None:
        """The last three calendar years of the file, cut from the one run."""
        row = after_costs.kalman_pair(closes)
        net = pd.Series(row.daily - ONE_WAY_COST * row.traded, index=closes.index)
        by_year = net.groupby(net.index.year).agg(plain_sharpe)
        assert (net.index.year == 2012).sum() == 67
        assert by_year.round(2).to_dict() == {
            2006: 2.85,
            2007: 1.43,
            2008: 3.16,
            2009: 1.01,
            2010: -0.30,
            2011: -0.63,
            2012: -3.28,
        }, SPEC


class TestTheVintage:
    def test_the_members_are_the_pinned_source(self, sources) -> None:
        members, _ = sources
        vendor, basis, saved, folder, _ = LIFTED_SOURCES[SOURCE_FILE]
        assert {(m.vendor, m.price_basis, m.obtained) for m in members} == {(vendor, basis, saved)}
        assert sorted(m.path for m in members) == [f"{folder}/ewa.csv", f"{folder}/ewc.csv"]
        assert (vendor, basis, saved) == ("chan-mat", "adjusted", "2012-04-10")

    def test_both_legs_are_priced_on_all_1500_rows(self, closes) -> None:
        assert list(closes.columns) == [X, Y] == ["EWA", "EWC"]
        assert len(closes) == 1500
        assert (str(closes.index[0].date()), str(closes.index[-1].date())) == (
            "2006-04-26",
            "2012-04-09",
        )
        assert not closes.isna().any().any()


class TestTheSpecification:
    def test_the_constants_are_the_scripts(self) -> None:
        """``delta=0.0001`` and ``Ve=0.001``."""
        assert (DELTA, VE) == (0.0001, 0.001)

    def test_the_band_is_plus_or_minus_sqrt_q_with_each_exit_on_its_entry(self) -> None:
        error = np.array([-2.0, -0.5, 0.5, 2.0, 1.0, -1.0])
        variance = np.ones(6)
        longs_entry, longs_exit, shorts_entry, shorts_exit = band_signals(error, variance)
        assert list(longs_entry) == [True, False, False, False, False, False]
        assert list(longs_exit) == [False, True, True, True, True, False]
        assert list(shorts_entry) == [False, False, False, True, False, False]
        assert list(shorts_exit) == [True, True, True, False, False, True]

    def test_a_quiet_start_silences_all_four_arrays(self) -> None:
        signals = band_signals(np.array([5.0, -5.0, 5.0]), np.ones(3), quiet_rows=2)
        assert all(not each[:2].any() for each in signals)
        assert signals[2][2]

    def test_the_positions_hold_minus_the_slope_of_ewa_against_one_ewc(self, closes) -> None:
        """``numUnits.*[-beta(1,:)' ones].*[EWA EWC]``, so a short on row 1 holds EWC alone."""
        prices = closes[[X, Y]].to_numpy(dtype=float)
        filtered = kalman_filter(closes.index, prices[:, 0], prices[:, 1])
        traded = trade(prices, filtered)
        units = traded.units
        held_rows = [t for t in range(1, len(units)) if units[t - 1] != 0]
        assert {units[t - 1] for t in held_rows} == {-1.0, 1.0}
        for t in held_rows:
            held = units[t - 1] * np.array([-filtered.slope[t - 1], 1.0]) * prices[t - 1]
            move = (prices[t] - prices[t - 1]) / prices[t - 1]
            expected = (held * move).sum() / np.abs(held).sum()
            assert traded.daily[t] == pytest.approx(expected, rel=1e-12, abs=1e-15)

    def test_no_row_is_dropped(self, result) -> None:
        assert len(result.trade.daily) == len(result.trade.units) == 1500, SPEC


class TestTheGain:
    def test_after_row_1_each_update_closes_most_of_the_miss(self, closes, result) -> None:
        """At the day's EWA close, the update moves the forecast a share ``1 - Ve/Q``
        of the way to EWC's close. After row 1 that share never falls below 87
        percent, which is what the post means by a filter that never becomes
        confident. The slope still moves only about 0.009 on a median day."""
        f = result.filter
        x = closes[X].to_numpy()
        before = f.slope[:-1] * x[1:] + f.intercept[:-1]
        after = f.slope[1:] * x[1:] + f.intercept[1:]
        share = 1 - VE / f.variance[1:]
        np.testing.assert_allclose((after - before) / f.error[1:], share, rtol=0, atol=1e-9)
        assert share.min() == pytest.approx(0.8722, abs=5e-5), SPEC
        assert share.max() == pytest.approx(0.9891, abs=5e-5), SPEC
        assert np.median(share) == pytest.approx(0.9793, abs=5e-5), SPEC
        assert np.median(np.abs(np.diff(f.slope)[1:])) == pytest.approx(0.009361, abs=5e-7), SPEC

    def test_on_a_median_day_the_drift_takes_back_what_the_update_added(
        self, closes, result
    ) -> None:
        """Along the next day's EWA row, the drift adds back the variance the
        day's update took off, to four digits on a median day. That is the post's
        "On a typical day that drift takes back all the certainty the update
        added". The loop rebuilds the state covariance, and each forecast
        variance it gives must equal the run's ``Q``."""
        rows = np.column_stack([closes[X].to_numpy(dtype=float), np.ones(len(closes))])
        drift = DELTA / (1 - DELTA) * np.eye(2)
        state = np.zeros((2, 2))
        ratios = []
        for t in range(1, len(rows) - 1):
            predicted = state + drift
            variance = rows[t] @ predicted @ rows[t] + VE
            assert variance == pytest.approx(result.filter.variance[t], rel=1e-12)
            gain = predicted @ rows[t] / variance
            state = predicted - np.outer(gain, rows[t]) @ predicted
            ahead = rows[t + 1]
            ratios.append(ahead @ drift @ ahead / (ahead @ (predicted - state) @ ahead))
        assert np.median(ratios) == pytest.approx(0.9999, abs=5e-5), SPEC


class TestTheFirstRows:
    def test_row_1_has_a_zero_gain_and_q_equal_to_ve(self, result) -> None:
        f = result.filter
        assert (f.slope[0], f.intercept[0]) == (0.0, 0.0), SPEC
        assert f.variance[0] == VE, SPEC
        assert f.error[0] == pytest.approx(22.95, abs=5e-9), SPEC
        assert np.sqrt(f.variance[0]) == pytest.approx(0.031623, abs=5e-7), SPEC

    def test_row_2_equals_its_closed_form(self, closes, result) -> None:
        """``c*y*[x 1]'/(c*(x^2 + 1) + Ve)`` with ``c = delta/(1-delta)``."""
        x, y = closes[X].iloc[1], closes[Y].iloc[1]
        c = DELTA / (1 - DELTA)
        expected = c * y * np.array([x, 1.0]) / (c * (x**2 + 1) + VE)
        f = result.filter
        np.testing.assert_allclose([f.slope[1], f.intercept[1]], expected, rtol=0, atol=1e-12)
        assert f.slope[1] == pytest.approx(1.366666, abs=5e-7), SPEC
        assert f.error[1] == pytest.approx(22.78, abs=5e-9), SPEC
        assert np.sqrt(f.variance[1]) == pytest.approx(0.163213, abs=5e-7), SPEC

    def test_the_first_unit_is_a_short_held_while_the_slope_is_0(self, result) -> None:
        assert result.trade.units[0] == -1.0, SPEC
        assert str(result.filter.days[0].date()) == "2006-04-26"

    def test_the_first_nonzero_return_falls_on_2006_04_27(self, result) -> None:
        first = np.flatnonzero(result.trade.daily)[0]
        assert first == 1
        assert str(result.filter.days[first].date()) == "2006-04-27", SPEC

    def test_row_1s_forecast_error_is_ewcs_whole_close(self, closes, result) -> None:
        """The forecast is 0 on row 1, so the error is EWC's close of 22.95, exactly."""
        assert result.filter.error[0] == closes[Y].iloc[0], SPEC
        assert closes[Y].iloc[0] == 22.95, SPEC

    def test_the_short_on_ewc_alone_earns_0_0074074_on_2006_04_27(self, closes, result) -> None:
        """With the slope at 0 the EWA leg holds no dollars, so the return is EWC's fall
        from 22.95 to 22.78 as a share of 22.95, which is 0.74 percent in a day."""
        ewc = closes[Y].to_numpy()
        assert (ewc[0], ewc[1]) == (22.95, 22.78), SPEC
        assert result.trade.daily[1] == pytest.approx(-(ewc[1] - ewc[0]) / ewc[0], rel=1e-12)
        assert result.trade.daily[1] == pytest.approx(0.0074074, abs=5e-8), SPEC

    def test_the_two_runs_hold_the_same_units_from_row_3_on(self, result) -> None:
        """So the whole difference between them is the returns of 2006-04-27 and
        2006-04-28, which rows 1 and 2's units earn."""
        script, quiet = result.trade, result.quiet_start
        assert list(script.units[:2]) == [-1.0, -1.0], SPEC
        assert list(quiet.units[:2]) == [0.0, 0.0], SPEC
        np.testing.assert_array_equal(script.units[2:], quiet.units[2:])
        differ = np.flatnonzero(script.daily != quiet.daily)
        assert [str(result.filter.days[t].date()) for t in differ] == [
            "2006-04-27",
            "2006-04-28",
        ], SPEC


def gaining_days_that_move_the_rounding(daily) -> tuple[int, list[int], list[int]]:
    """The days the script gains on, those whose return set to 0 makes the APR
    round below the book's figure, and those that make the Sharpe ratio round below
    the book's figure too.

    Every one of the 1,500 returns stays in the count, as the script counts them.
    """
    gaining = np.flatnonzero(daily > 0)
    apr_below, both_below = [], []
    for t in gaining:
        zeroed = daily.copy()
        zeroed[t] = 0
        apr = round(100 * compounded_apr(zeroed), 1) < float(BOOK_APR_PERCENT)
        sharpe = round(plain_sharpe(zeroed), 1) < float(BOOK_SHARPE)
        assert apr or not sharpe, SPEC
        if apr:
            apr_below.append(int(t))
        if apr and sharpe:
            both_below.append(int(t))
    return len(gaining), apr_below, both_below


class TestTheFigures:
    """The APR and the Sharpe ratio, beside the script's comment and location 1726."""

    def test_the_apr_is_chans_0_262252(self, result) -> None:
        apr = result.trade.apr
        assert apr == pytest.approx(0.26225194, abs=5e-9), SPEC
        assert f"{apr:f}" == SCRIPT_APR == "0.262252", SPEC
        assert matches(100 * apr, BOOK_APR_PERCENT) and BOOK_APR_PERCENT == "26.2", SPEC

    def test_the_sharpe_ratio_is_chans_2_361162(self, result) -> None:
        sharpe = result.trade.sharpe
        assert sharpe == pytest.approx(2.36116164, abs=5e-9), SPEC
        assert f"{sharpe:f}" == SCRIPT_SHARPE == "2.361162", SPEC
        assert matches(sharpe, BOOK_SHARPE) and BOOK_SHARPE == "2.4", SPEC

    def test_no_signal_on_rows_1_and_2_over_all_1500_rows(self, result) -> None:
        """The four arrays false on rows 1 and 2, and every one of the 1,500 returns
        still annualised. The figures then round to 26.1 percent and 2.3, not the
        book's 26.2 and 2.4."""
        quiet = result.quiet_start
        assert len(quiet.daily) == 1500
        assert quiet.apr == pytest.approx(0.26066891, abs=5e-9), SPEC
        assert quiet.sharpe == pytest.approx(2.34946035, abs=5e-9), SPEC
        assert round(100 * quiet.apr, 1) == 26.1, SPEC
        assert round(quiet.sharpe, 1) == 2.3, SPEC
        assert 2.35 - quiet.sharpe == pytest.approx(0.00054, abs=5e-6), SPEC
        assert not matches(100 * quiet.apr, BOOK_APR_PERCENT), SPEC
        assert not matches(quiet.sharpe, BOOK_SHARPE), SPEC
        assert (quiet.daily[:2] == 0).all()

    def test_dropping_rows_1_and_2_from_the_returns_is_a_different_reading(self, result) -> None:
        """The pin above annualises all 1,500 rows. Dropping rows 1 and 2 as well
        gives 0.261059 and 2.351062, which round to 26.1 percent and the book's
        2.4, so only the reading that keeps every row moves the Sharpe ratio."""
        dropped = result.quiet_start.daily[2:]
        assert compounded_apr(dropped) == pytest.approx(0.26105886, abs=5e-9), SPEC
        assert plain_sharpe(dropped) == pytest.approx(2.35106158, abs=5e-9), SPEC
        assert round(100 * compounded_apr(dropped), 1) == 26.1, SPEC
        assert not matches(100 * compounded_apr(dropped), BOOK_APR_PERCENT), SPEC
        assert matches(plain_sharpe(dropped), BOOK_SHARPE), SPEC

    def test_252_of_412_gaining_days_move_the_apr_rounding_and_144_both(self, result) -> None:
        """Setting one day's return to 0 makes the APR round below the book's 26.2
        percent on 252 of the 412 days the script gains on, and on 144 of those the
        Sharpe ratio round below its 2.4 too. The first short's day is among the
        144, so what it moves is a rounding the figures sit close to."""
        gaining, apr_below, both_below = gaining_days_that_move_the_rounding(result.trade.daily)
        assert (gaining, len(apr_below), len(both_below)) == (412, 252, 144), SPEC
        assert 1 in both_below, SPEC


class TestTheHoldings:
    """How often the script holds a position and how often it changes its units,
    each a trade in both funds. Between those changes the EWA leg is resized to
    each day's slope, which is a trade too and is not counted here. The script
    charges for neither."""

    def test_it_is_long_on_358_short_on_350_and_flat_on_792_days(self, result) -> None:
        units = result.trade.units
        assert set(np.unique(units)) == {-1.0, 0.0, 1.0}
        counts = ((units > 0).sum(), (units < 0).sum(), (units == 0).sum())
        assert counts == (358, 350, 792), SPEC

    def test_its_units_change_from_one_day_to_the_next_875_times(self, result) -> None:
        """Counted over the 1,499 steps between rows, so the short entered on row 1
        from no position before the file is not among them."""
        units = result.trade.units
        assert int((np.diff(units) != 0).sum()) == 875, SPEC
        assert units[0] != 0


class TestTheSlopeFinding:
    """Location 1726's "oscillates around 1", carried with no verdict."""

    def test_the_median_rounds_to_1_0_and_the_mean_to_1_1(self, result) -> None:
        s = slope_findings(result.filter.slope)
        assert s.median == pytest.approx(1.04736740, abs=5e-9), SPEC
        assert s.mean == pytest.approx(1.08969304, abs=5e-9), SPEC
        assert (round(s.median, 1), round(s.mean, 1)) == (1.0, 1.1)
        assert 1.05 - s.median == pytest.approx(0.002633, abs=5e-7)

    def test_the_slope_sits_above_1_on_894_of_1500_rows(self, result) -> None:
        s = slope_findings(result.filter.slope)
        assert (s.rows_above_one, s.rows) == (894, 1500), SPEC
        assert round(100 * s.rows_above_one / s.rows, 1) == 59.6

    def test_the_slope_crosses_1_54_times(self, result) -> None:
        """One of the 54 is row 2, where the slope leaves its zero start."""
        slope = result.filter.slope
        assert slope_findings(slope).crossings == 54, SPEC
        assert slope[0] < 1 < slope[1]
        assert slope_findings(slope[1:]).crossings == 53, SPEC

    def test_a_crossing_is_a_change_of_side(self) -> None:
        assert slope_findings(np.array([0.0, 1.5, 1.2, 0.9, 0.8, 1.1])).crossings == 3

    def test_a_slope_of_exactly_1_is_not_above_1(self) -> None:
        assert slope_findings(np.array([0.0, 1.0, 1.5])).rows_above_one == 1


@pytest.fixture(scope="module")
def found(result):
    """The intercept findings, measured once for the class that reads them."""
    return intercept_findings(result.filter.days, result.filter.intercept)


class TestTheInterceptFinding:
    """Location 1726's "increases monotonically with time", carried with no verdict."""

    def test_every_yearly_mean_is_above_the_year_before(self, found) -> None:
        assert list(found.yearly.index) == list(range(2006, 2013))
        assert list(found.yearly.round(4)) == [
            0.1440,
            0.6336,
            2.5795,
            5.6350,
            6.0380,
            6.5851,
            6.7748,
        ], SPEC
        assert (found.by_year.falls, found.by_year.steps) == (0, 6), SPEC

    def test_it_falls_at_every_finer_grain(self, found) -> None:
        assert (found.by_quarter.falls, found.by_quarter.steps) == (3, 24), SPEC
        assert (found.by_month.falls, found.by_month.steps) == (9, 72), SPEC
        assert (found.by_day.falls, found.by_day.steps) == (513, 1499), SPEC

    def test_a_250_day_rolling_mean_falls_57_times_in_1250_steps(self, found) -> None:
        assert (found.rolling.falls, found.rolling.steps) == (57, 1250), SPEC

    def test_a_300_day_rolling_mean_falls_25_times_in_1200_steps(self, result) -> None:
        falls = rolling_falls(result.filter.intercept, 300)
        assert (falls.falls, falls.steps) == (25, 1200), SPEC

    def test_a_350_day_rolling_mean_never_falls_in_1150_steps(self, result) -> None:
        """Fifty days longer than the window above, and no step falls."""
        falls = rolling_falls(result.filter.intercept, 350)
        assert (falls.falls, falls.steps) == (0, 1150), SPEC

    def test_it_peaks_on_2011_09_08_above_its_last_value(self, found) -> None:
        assert str(found.peak_day.date()) == "2011-09-08", SPEC
        assert found.peak == pytest.approx(6.803488, abs=5e-7), SPEC
        assert found.last == pytest.approx(6.767360, abs=5e-7), SPEC

    def test_a_fall_is_a_step_down(self) -> None:
        days = pd.date_range("2006-01-02", periods=4, freq="D")
        found = intercept_findings(days, np.array([1.0, 0.5, 2.0, 1.5]))
        assert (found.by_day.falls, found.by_day.steps) == (2, 3)

    def test_a_flat_step_is_not_a_fall(self) -> None:
        days = pd.date_range("2006-01-02", periods=3, freq="D")
        found = intercept_findings(days, np.array([1.0, 1.0, 0.5]))
        assert (found.by_day.falls, found.by_day.steps) == (1, 2)

    def test_any_drop_however_small_is_a_fall(self) -> None:
        falls = rolling_falls(np.array([1.0, 1.0, 1.0 - 1e-14]), 1)
        assert (falls.falls, falls.steps) == (1, 2)


class TestTheGuardAndTheReads:
    def test_read_sources_guards_both_legs_over_the_whole_file(self, monkeypatch) -> None:
        """``tests/test_scale_breaks.py`` holds that neither ETF is flagged, so a test of
        that alone passes with the call deleted. The call is recorded instead."""
        seen = []

        def record(legs, *, start, end):
            seen.append(([entry.symbol for entry, _ in legs], start, end))

        monkeypatch.setattr(module, "refuse_window_crossing_a_break", record)
        read_sources()
        assert seen == [([X, Y], pd.Timestamp("2006-04-26"), pd.Timestamp("2012-04-09"))]

    @pytest.mark.parametrize("symbol", [X, Y])
    @pytest.mark.parametrize("row", [1, 750, 1499])
    def test_either_leg_changing_scale_anywhere_is_refused(self, symbol, row, monkeypatch) -> None:
        members, closes = load_panel(SOURCE_FILE)
        broken = closes.copy()
        broken.loc[broken.index[row:], symbol] *= 10
        monkeypatch.setattr(module, "load_panel", lambda *_a, **_k: (members, broken))
        with pytest.raises(WindowCrossesScaleBreak, match=f"{symbol.lower()}.csv"):
            read_sources()

    def test_run_reads_the_directory_it_is_given(self, tmp_path) -> None:
        with pytest.raises(VintageUnavailable, match="inputData_ETF.mat"):
            run(tmp_path)

    def test_run_reads_the_default_directory(self, monkeypatch, capsys) -> None:
        seen = []
        real = module.read_sources

        def record(data_dir=None):
            seen.append(data_dir)
            return real(data_dir)

        monkeypatch.setattr(module, "read_sources", record)
        run(paths.DATA_DIR)
        assert seen == [paths.DATA_DIR]

    @pytest.mark.parametrize(
        "refusal",
        [
            VintageUnavailable("no committed vintage is lifted from inputData_ETF.mat"),
            WindowCrossesScaleBreak("inputdata_etf/ewc.csv changes scale on 2009-01-02"),
        ],
    )
    def test_main_prints_a_refusal_as_one_line(self, monkeypatch, no_arguments, refusal) -> None:
        def refuse(*_a, **_k):
            raise refusal

        monkeypatch.setattr(module, "read_sources", refuse)
        with pytest.raises(SystemExit) as stopped:
            main()
        assert str(stopped.value) == str(refusal)

    def test_main_turns_a_missing_vintage_into_one_line(
        self, monkeypatch, tmp_path, no_arguments
    ) -> None:
        monkeypatch.setattr(paths, "DATA_DIR", tmp_path)
        with pytest.raises(SystemExit, match="inputData_ETF.mat"):
            main()

    def test_main_lets_any_other_error_through_as_itself(self, monkeypatch, no_arguments) -> None:
        def fail(*_a, **_k):
            raise ValueError("a bug, not a refusal")

        monkeypatch.setattr(module, "read_sources", fail)
        with pytest.raises(ValueError, match="a bug, not a refusal"):
            main()

    def test_a_miss_is_reported_as_one(self) -> None:
        assert module._verdict(0.262252, "0.262252") == "reproduced"
        assert module._verdict(26.07, "26.2") == "did not reproduce, gap -0.1"
        assert module._verdict(26.33, "26.2") == "did not reproduce, gap +0.1"


@pytest.fixture(scope="module")
def printed() -> str:
    """What ``run`` prints, captured once for the tests that read it."""
    out = io.StringIO()
    with redirect_stdout(out):
        assert isinstance(run(), KalmanHedge)
    return out.getvalue()


class TestTheReport:
    def test_it_prints_each_figure_beside_the_script_s_and_the_book_s(self, printed) -> None:
        for label, figures in (
            ("APR", ["0.26225194", "0.262252", "26.2", "reproduced"]),
            ("Sharpe ratio", ["2.36116164", "2.361162", "2.4", "reproduced"]),
        ):
            row = next(r for r in printed.splitlines() if r.strip().startswith(label + " "))
            assert row.split()[-4:] == figures, row
        assert "inputdata_etf/" in printed
        assert "inputData_ETF.mat: EWA, EWC" in printed
        assert "2006-04-26 to 2012-04-09, 1500 days" in printed
        assert "delta 0.0001, Ve 0.001" in printed

    def test_a_book_figure_that_misses_is_printed_as_a_miss(self, monkeypatch, capsys) -> None:
        """Both precisions must match for the row to read reproduced."""
        monkeypatch.setattr(module, "BOOK_APR_PERCENT", "26.1")
        run()
        row = next(r for r in capsys.readouterr().out.splitlines() if r.strip().startswith("APR "))
        assert row.endswith("did not reproduce, gap +0.1, reproduced"), row

    def test_it_prints_the_first_rows_and_the_quiet_start(self, printed) -> None:
        assert "first units -1 on 2006-04-26 with the slope at 0" in printed
        assert "first return on 2006-04-27" in printed
        assert "all 1500 rows annualised: APR 0.26066891, Sharpe ratio 2.34946035" in printed

    def test_it_prints_the_findings_with_no_verdict(self, printed) -> None:
        assert "carried as findings with no verdict" in printed
        assert (
            "median 1.047367, mean 1.089693, above 1 on 894 of 1500 rows (59.6 percent)"
        ) in printed
        assert "54 crossings of 1" in printed
        assert "2006 0.1440" in printed and "2012 6.7748" in printed
        for line in (
            "yearly steps falling: 0 of 6",
            "quarterly steps falling: 3 of 24",
            "monthly steps falling: 9 of 72",
            "250-day rolling steps falling: 57 of 1250",
            "daily steps falling: 513 of 1499",
            "peak 6.803488 on 2011-09-08, last 6.767360",
        ):
            assert line in printed

    def test_it_says_the_run_is_exploratory(self, printed) -> None:
        assert "Exploratory." in printed


#: The two longer windows Lesson 3 sets beside the 250-day mean.
LONGER, LONGEST = 300, 350


class TestWhatThePostQuotes:
    """At least one copy of each run figure ``blog/kalman-hedge-lessons.md`` quotes.

    The classes above pin each figure once, and the post copies it by hand.
    Here each figure is built from the run at the precision the post prints
    it, and looked for in a short fragment holding the number and the few
    words that name one place in the post. Each fragment must occur exactly
    once, so it cannot match a second copy. A typo in a copy that is read, or
    a re-pin that leaves the post behind, fails here, while rewording the
    prose between two figures does not. A few sentences that hold no number
    are read whole too, where a word in them states a fact the run decides,
    such as the side of the first trade, or where a round of the review
    fixed their wording, so rewording one of those fails. The post's four tables are each read
    whole, as the grid of its cells with its row labels and column heads.
    They are Lesson 1's figures, Lesson 2's three runs, and Lesson 3's yearly
    means and grains. So a cell changed, added, dropped or moved fails, and so
    does a label or head swapped, while the same table turned on its side
    still passes. The grain table's label for the rolling mean reads as its
    250, because ``tables`` reads a number inside a label as the cell.

    The post states several figures more than once. The class reads at least
    one copy of each, and a few in more than one sentence that needs its own
    check. Where a figure repeats, the copies read include these.

    1. **The file.** The saved date and the two ends of its 1,500 days are read
       in the section on the prices and the script, and so are the two funds
       the dividend method was checked on. Both definitions of a unit are read
       for which leg is long and which is short.
    2. **Lesson 2.** Row 1's date, 2006-04-26, is read again where row 1 is
       worked, and its 22.95 and 0.031623 there and in the sentence that
       compares them. Row 2's 22.78 is read where
       row 2 is worked, and its 1.366666 there and in Lesson 3's count of
       crossings. Both closes are read again where the first return is
       worked. Row 1's 22.95 is read again in the third way round the zero
       start, and row 2's sides and its 1.366666 where its position is
       sized. The claim that the first trade moves the APR under either
       count, and the Sharpe ratio only while all 1,500 days count, is read
       in the subtitle and in Lesson 2. The two days the runs differ on,
       2006-04-27 and 2006-04-28, are read where the run with no signal is
       set beside the script and again where the post names them as the
       opening short's first two returns, and 2006-04-27 twice more, where
       row 2 is worked and where the first return falls.
    3. **Lesson 3.** The 57 of 1,250 and the 513 of 1,499 are read in the
       prose and in the grain table. The intercept's last value, 6.767360, is
       read where the intercept peaks. The whole-file regression's 0.9624 and
       6.4113 are rebuilt from the closes as ``tests/test_etf_cointegration.py``
       builds them. Both are read in Lesson 3's prose, and the 6.4113 again
       in the section on what this replication cannot say.
    4. **Lesson 4.** The constants 0.0001 and 0.001 are read in Lesson 4's
       first reason.

    The figure's alt text gets its own reading. Its exact figures are read
    there as a second copy, among them its 513 of 1,499 and its 0.260669 and
    2.349460. Its readings of the lines, such as "about 1.4", are not.

    The copies left unread include the book's 26.2 percent and 2.4 in
    Lesson 1's prose, the 6.767360 in the paragraph on the whole-file
    regression, the 1,500 days in the caption, and the 0.0001 and 0.001 in
    the section on the constants. The earlier post's 20 days are
    ``tests/test_price_spread.py``'s.
    Nothing checks Chan's words against their source, the page numbers or the
    references, and ``README.md`` lists them.
    """

    @pytest.fixture(scope="class")
    @classmethod
    def text(cls) -> str:
        return POST.read_text(encoding="utf-8")

    def test_the_post_holds_four_tables(self, text) -> None:
        assert len(tables(text)) == 4

    def test_lesson_1s_table_turned_on_its_side_still_passes(self, result, text) -> None:
        """The class docstring's claim, made on the post's own first table.

        Its rows become columns, so its labels become the head row, and the
        rest of the post is left as it is.
        """
        body = re.search(r"\\begin\{array\}\{[^}]*\}\n(.*?)\n\\end\{array\}", text, flags=re.S)[1]
        rows = [[cell.strip() for cell in row.split("&")] for row in re.split(r"\\\\.*\n", body)]
        turned = " \\\\\n".join(" & ".join(column) for column in zip(*rows, strict=True))
        assert turned != body
        self.test_lesson_1(result, text.replace(body, turned, 1))

    def test_the_opening_and_the_file(self, sources, closes, result, text) -> None:
        members, _ = sources
        (saved,) = {m.obtained for m in members}
        share = 1 - VE / result.filter.variance[1:]
        fragments = [
            f"“a reasonable APR of {BOOK_APR_PERCENT} percent and a Sharpe ratio of {BOOK_SHARPE}”",
            f"`{SOURCE_FILE}`, saved on {saved} and",
            f"EWA and EWC are both priced on all {len(closes):,} trading days from "
            f"{closes.index[0].date()} to {closes.index[-1].date()}.",
            f"and all {len(result.trade.daily):,} rows count toward the figures.",
            f"closing {100 * np.median(share):.0f} percent of the miss on a median day.",
            f"about {np.median(np.abs(np.diff(result.filter.slope)[1:])):.3f} on a median day.",
            "A change in the slope moves the updated forecast by that change times EWA’s close,",
        ]
        # A unit holds ``units * [-slope, 1]`` of EWA and EWC, which
        # ``test_the_positions_hold_minus_the_slope_of_ewa_against_one_ewc`` holds
        # the run to. Reading both definitions catches a swap of long and short,
        # which no figure check sees.
        side = {1.0: "long", -1.0: "short"}
        ewa, ewc = np.sign([-result.filter.slope[1], 1.0])
        fragments += [
            f"One long unit is {side[ewa]} a number of EWA shares equal to the slope and "
            f"{side[ewc]} one share of EWC.",
            f"A short unit is {side[-ewa]} a number of EWA shares equal to the slope and "
            f"{side[-ewc]} one share of EWC.",
        ]
        # The funds the file's dividend method was checked on are the ones
        # ``tests/test_series.py``'s ``TestTheETFFileSubtractsEachDividend`` measures,
        # so a fund measured there and named nowhere here fails. Both reads
        # see only a symbol written as a quoted argument inside that class.
        series_tests = (paths.REPO_ROOT / "tests" / "test_series.py").read_text(encoding="utf-8")
        dividends = series_tests.split("class TestTheETFFileSubtractsEachDividend", 1)[1]
        dividends = dividends.split("\nclass ", 1)[0]
        checked = list(dict.fromkeys(re.findall(r'gap_and_dividends\(\s*"([A-Z]+)"', dividends)))
        assert len(checked) == 2 and X not in checked and Y not in checked
        either_leg = rf'(?:gap_and_dividends|load_close)\(\s*"(?:{X}|{Y})"'
        assert not re.search(either_leg, dividends), SPEC
        fragments.append(
            f"This repository checked that method on two other funds in the file, {checked[0]} "
            f"and {checked[1]}, and not on {X} or {Y}."
        )
        assert not_found_once(text, fragments) == []

    def test_lesson_1(self, result, text) -> None:
        apr, sharpe = result.trade.apr, result.trade.sharpe
        assert (f"{apr:.6f}", f"{sharpe:.6f}") == (SCRIPT_APR, SCRIPT_SHARPE)
        assert matches(100 * apr, BOOK_APR_PERCENT) and matches(sharpe, BOOK_SHARPE)
        fragments = [
            f"The APR is the compounded annual return over {TRADING_DAYS} trading days a year.",
        ]
        assert not_found_once(text, fragments) == []
        table = [
            ["Source", "APR", "Sharpe ratio"],
            ["Computed", f"{apr:.8f}", f"{sharpe:.8f}"],
            ["Script's comment", SCRIPT_APR, SCRIPT_SHARPE],
            ["Book", BOOK_APR_PERCENT, BOOK_SHARPE],
        ]
        assert tables(text)[0] in either_way(table)

    def test_lesson_2(self, closes, result, text) -> None:
        f, script, quiet = result.filter, result.trade, result.quiet_start
        days = f.days
        ewc = closes[Y].to_numpy()
        band = np.sqrt(f.variance)
        first = int(np.flatnonzero(script.daily)[0])
        differ = [str(days[t].date()) for t in np.flatnonzero(script.daily != quiet.daily)]
        threshold = float(BOOK_SHARPE) - 0.05
        assert quiet.sharpe < threshold and round(threshold + 1e-9, 1) == float(BOOK_SHARPE)
        dropped = quiet.daily[QUIET_ROWS:]
        assert matches(plain_sharpe(dropped), BOOK_SHARPE), SPEC
        assert not matches(100 * compounded_apr(dropped), BOOK_APR_PERCENT), SPEC
        assert script.units[0] < 0 and script.units[1] == script.units[0], SPEC
        assert ewc[1] < ewc[0], SPEC
        assert not matches(100 * quiet.apr, BOOK_APR_PERCENT), SPEC
        below = max(round(100 * quiet.apr, 1), round(100 * compounded_apr(dropped), 1))
        assert below < float(BOOK_APR_PERCENT), SPEC
        assert not quiet.units[:QUIET_ROWS].any() and not quiet.daily[:QUIET_ROWS].any(), SPEC
        held = int(np.flatnonzero(script.units != script.units[0])[0])
        earns = [str(days[t].date()) for t in range(1, held + 1)]
        assert script.units[held] == 0 and earns[:QUIET_ROWS] == differ, SPEC
        same_from = int(np.flatnonzero(script.units != quiet.units)[-1]) + 1
        forecast_zero = np.flatnonzero(ewc - f.error == 0)
        assert list(forecast_zero) == list(range(QUIET_ROWS)), SPEC
        assert script.units[:QUIET_ROWS].all(), SPEC
        words = {2: "two", 3: "three"}
        side = {1.0: "long", -1.0: "short"}
        row_2 = script.units[1] * np.array([-f.slope[1], 1.0])
        gaining, apr_below, both_below = gaining_days_that_move_the_rounding(script.daily)
        fragments = [
            f"That one trade changes the APR as the book rounds it, and the Sharpe ratio too when "
            f"all {len(quiet.daily):,} trading days count",
            f"**Row 1, {days[0].date()}.**",
            f"The forecast error is EWC’s whole close of {f.error[0]:.2f}.",
            f"the band is its square root, {band[0]:.6f}.",
            f"An error of {f.error[0]:.2f} against a band of {band[0]:.6f} is far above",
            f"**Row 2, {days[1].date()}.**",
            f"moves the slope from {f.slope[0]:.0f} to {f.slope[1]:.6f}.",
            f"the forecast error is EWC’s whole close of {f.error[1]:.2f}, against a band of "
            f"{band[1]:.6f}.",
            f"The first nonzero return falls on {days[first].date()}.",
            "is far above the upper band, so the rule enters a short.",
            "So on its first day the strategy shorts EWC alone, with no hedge at all.",
            "The short stays on.",
            f"It comes from the short on EWC alone, held as EWC fell from {ewc[0]:.2f} to "
            f"{ewc[1]:.2f}.",
            f"That is a gain of {script.daily[first]:.7f}, or {100 * script.daily[first]:.2f} "
            "percent in a day,",
            f"From row {QUIET_ROWS + 1} on, each forecast uses a slope that has moved off 0.",
            f"That run holds exactly the same units as the script from row {same_from + 1} on.",
            f"the returns of {differ[0]} and {differ[1]}, the two days",
            f"which annualises all {len(quiet.daily):,} days as the script does.",
            f"Its figures round to {100 * quiet.apr:.1f} percent and {quiet.sharpe:.1f}, not the "
            f"book’s {BOOK_APR_PERCENT} and {BOOK_SHARPE}.",
            f"Two days out of {len(script.daily):,} move both figures",
            f"They are {differ[0]} and {differ[1]}, the first two of the {words[held]} days on "
            f"which the opening short, held on rows 1 to {held}, earns a return.",
            "That so few days move both figures says more about how close the script’s figures "
            "sit to the book’s rounding than about how large the trade is.",
            "So without the first trade, the APR rounds below the book’s "
            f"{BOOK_APR_PERCENT} percent whichever way the returns are counted,",
            f"The {words[QUIET_ROWS]} rows the chart leaves out are the {words[QUIET_ROWS]} on "
            "which the filter forecasts EWC at 0, and the strategy trades on both.",
            f"widens row 1’s band past the error of {f.error[0]:.2f}, so row 1 enters no trade.",
            f"Under that reading the APR still rounds to {100 * compounded_apr(dropped):.1f} "
            f"percent, but the Sharpe ratio rounds to the book’s {plain_sharpe(dropped):.1f}.",
            f"the Sharpe ratio rounds below the book’s {BOOK_SHARPE} only while all "
            f"{len(quiet.daily):,} days count,",
            f"The Sharpe ratio lands {threshold - quiet.sharpe:.5f} below {threshold:.2f}, the "
            f"value at which it would round to the book’s {BOOK_SHARPE}.",
            "The middle run holds nothing on those rows and earns 0 on them, so dropping them "
            "changes only how many days the figures average over.",
            "The position is sized after the update, "
            f"so on row 2 the {side[script.units[1]]} unit is {side[np.sign(row_2[0])]} "
            f"{abs(row_2[0]):.6f} EWA shares and {side[np.sign(row_2[1])]} one EWC share.",
            f"The script gains on {gaining} days. On {len(apr_below)} of them, setting that day’s "
            f"return to 0 also makes the APR round below the book’s {BOOK_APR_PERCENT} percent, "
            f"and on {len(both_below)} of those it makes the Sharpe ratio round below "
            f"{BOOK_SHARPE} as well.",
        ]
        assert not_found_once(text, fragments) == []
        quiet_rows = f"No signal on rows 1 and {QUIET_ROWS},"
        table = [
            ["Run", "APR", "Sharpe ratio"],
            ["The script", f"{script.apr:.8f}", f"{script.sharpe:.8f}"],
            [
                f"{quiet_rows} all {len(quiet.daily):,} rows",
                f"{quiet.apr:.8f}",
                f"{quiet.sharpe:.8f}",
            ],
            [
                f"{quiet_rows} the two rows dropped",
                f"{compounded_apr(dropped):.8f}",
                f"{plain_sharpe(dropped):.8f}",
            ],
        ]
        assert tables(text)[1] in either_way(table)

    def test_lesson_3(self, closes, result, found, text) -> None:
        slope = result.filter.slope
        x, y = closes[X].to_numpy(dtype=float), closes[Y].to_numpy(dtype=float)
        whole_slope, whole_intercept = ols(y, np.column_stack([x, np.ones(len(x))])).beta
        s = slope_findings(slope)
        longer = rolling_falls(result.filter.intercept, LONGER)
        longest = rolling_falls(result.filter.intercept, LONGEST)
        assert longest.falls == 0
        threshold = round(s.median, 1) + 0.05
        assert round(s.median, 1) != round(s.mean, 1)
        finer = (found.by_quarter, found.by_month, found.rolling, found.by_day)
        assert found.by_year.falls == 0 and all(g.falls > 0 for g in finer), SPEC
        fragments = [
            "The yearly means of the intercept rise every year.",
            "At every finer grain, some steps fall.",
            "A reader who picks the yearly grain says the claim holds.",
            "Its brass steps never go down.",
            f"Lengthen the window from {ROLLING_DAYS} days to {LONGER} and the number of falls "
            f"shrinks from {found.rolling.falls} of {found.rolling.steps:,} steps to "
            f"{longer.falls} of {longer.steps:,}.",
            f"At {LONGEST} days, none of the {longest.steps:,} steps falls.",
            f"The intercept also peaks at {found.peak:.6f} on {found.peak_day.date()}, above its "
            f"last value of {found.last:.6f} on the file’s final day.",
            f"it fails, on {found.by_day.falls} of {found.by_day.steps:,} steps.",
            f"The slope’s median is {s.median:.6f} and its mean is {s.mean:.6f}.",
            f"At one decimal the median rounds to {s.median:.1f} and the mean to {s.mean:.1f}.",
            f"The median sits {threshold - s.median:.6f} below {threshold:.2f}, the threshold "
            f"where it too would round to {s.mean:.1f}.",
            f"The slope sits above 1 on {s.rows_above_one} of the {s.rows:,} days, "
            f"{100 * s.rows_above_one / s.rows:.1f} percent of them.",
            f"It crosses 1 a total of {s.crossings} times.",
            f"jumps from its zero start to {slope[1]:.6f}, so "
            f"{slope_findings(slope[1:]).crossings} crossings remain",
            f"found a slope of {whole_slope:.4f} and an intercept of {whole_intercept:.4f}.",
            f"The single regression over the whole file puts it at {whole_intercept:.4f}.",
        ]
        assert not_found_once(text, fragments) == []
        yearly = [["Year", "Mean intercept"]] + [
            [str(year), f"{mean:.4f}"] for year, mean in found.yearly.items()
        ]
        grains = [["Grain", "Steps", "Steps that fall"]] + [
            [label, f"{falls.steps:,}", f"{falls.falls:,}"]
            for label, falls in (
                ("Year", found.by_year),
                ("Quarter", found.by_quarter),
                ("Month", found.by_month),
                (str(ROLLING_DAYS), found.rolling),
                ("Day", found.by_day),
            )
        ]
        assert tables(text)[2] in either_way(yearly)
        assert tables(text)[3] in either_way(grains)

    def test_lesson_4(self, result, text) -> None:
        units = result.trade.units
        fragments = [
            f"`delta` is {DELTA} and `Ve` is {VE}.",
            f"Over the {len(units):,} days the script holds a long on {int((units > 0).sum())}, "
            f"a short on {int((units < 0).sum())} and nothing on {int((units == 0).sum())}.",
            f"Its units change from one day to the next {int((np.diff(units) != 0).sum())} times.",
        ]
        assert not_found_once(text, fragments) == []

    def test_the_figures_alt_text(self, result, found, text) -> None:
        f, script, quiet = result.filter, result.trade, result.quiet_start
        s = slope_findings(f.slope)
        fragments = [
            f"A red dot marks its start at {f.slope[0]:.0f} on {f.days[0].date()}.",
            f"The heading gives a median of {s.median:.6f}, a mean of {s.mean:.6f}, and "
            f"{s.rows_above_one} of {s.rows:,} days above 1.",
            f"A red dot marks the highest value, {found.peak:.6f} on {found.peak_day.date()}.",
            f"the yearly mean falls on {found.by_year.falls} of {found.by_year.steps} steps and "
            f"the daily intercept falls on {found.by_day.falls} of {found.by_day.steps:,} steps.",
            f"plots the forecast error from {f.days[QUIET_ROWS].date()} on,",
            f"sit off the axis at {f.error[0]:.2f}, EWC’s whole close, and {f.error[1]:.2f},",
            f"The legend gives an APR of {script.apr:.6f} and a Sharpe ratio of "
            f"{script.sharpe:.6f} for the script, and {quiet.apr:.6f} and {quiet.sharpe:.6f} for "
            "the dashed run.",
        ]
        assert not_found_once(text, fragments) == []
