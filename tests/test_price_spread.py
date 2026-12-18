"""The pins for the price spread, log price spread and ratio, *Algorithmic Trading*'s Example 3.1.

This file is the single authority for every number any prose surface quotes
about Example 3.1, with three exceptions, all in
``blog/price-spread-ratio-lessons.md``. The post's figure has its own pins in
``tests/test_price_spread_figures.py``, its whiteboard sketch's two windows
have theirs in ``tests/test_price_spread_whiteboard.py``, and what the post
says about the file itself, its 67 ETFs, its dividends subtracted in dollars
and GLD paying none, is held in ``tests/test_series.py``. README lists what the post says that
nothing pins. ``docs/replication-log.md`` Entry 21 carries the verdicts and
points here row by row.

Every pin on the committed file reads one vintage and one specification, so
both are stated once here and carried in every figure's failure message as
:data:`SPEC`.

- **Vintage.** ``inputdata_etf/gld.csv`` and ``inputdata_etf/uso.csv``, two of
  the 67 ETFs lifted from Chan's ``inputData_ETF.mat``, chan-mat, adjusted,
  saved 2012-04-10, 1,500 days from 2006-04-26 to 2012-04-09. Its identity is
  the row of ``LIFTED_SOURCES`` in ``tests/support/committed_vintages.py``,
  which ``TestTheVintages`` holds the members to.
- **Specification.** ``PriceSpread.m``, ``LogPriceSpread.m`` and ``Ratio.m``
  at the mirror commit :mod:`chan.price_spread` names. A 20-row rolling hedge
  ratio from ``ols(y, [x ones])``, the first 20 rows dropped, ``numUnits`` the
  negative 20-row z-score from ``movingAvg`` and ``movingStd``, the return as
  profit over gross dollars with a NaN day set to 0, the APR compounded over
  252 days a year and the Sharpe ratio with MATLAB's n − 1 ``std``, over 1,480
  rows.

Each figure is pinned twice. Once at the six decimals the script's ``%f``
prints, against its closing comment, and once at eight, so a later change
cannot move it inside the printed digits unnoticed. The book's own rounding at
location 1505 is pinned beside them.

``TestTheRatio`` holds the miss and its cause. ``Ratio.m`` as published does
not land its comment's figures, and the same script with GLD and USO swapped
lands both. The swap was the third reading tried after the miss, and the other
two are pinned beside it, as
[issue 340](https://github.com/l3a0/quantitative-trading/issues/340) named
them.

``TestThePairDoesNotCointegrate`` holds location 1505's statement that the
pair does not cointegrate, and what the 20-day fit does instead: its hedge
ratio changes sign, and the spread the scripts trade never subtracts the fit's
intercept, which carries almost all of it.

Exploratory. Reproducing Chan's figures spends the 2006 to 2012 sample on a
rule he chose. It first ran here on 2026-10-05.
"""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from ithildincore.timeseries import EG_CRIT_N2, ols

from chan import price_spread as module
from chan.matlab_helpers import smart_moving_avg, smart_moving_std
from chan.pair_cointegration import engle_granger
from chan.price_spread import (
    BOOK_LOG_PRICE_SPREAD,
    BOOK_PRICE_SPREAD,
    LOOKBACK,
    SCRIPT_LOG_PRICE_SPREAD,
    SCRIPT_PRICE_SPREAD,
    SCRIPT_RATIO,
    SOURCE_FILE,
    X_SYMBOL,
    Y_SYMBOL,
    ExampleThreeOne,
    Run,
    Signal,
    daily_returns,
    example_three_one,
    linear_mean_reversion,
    linear_units,
    log_price_spread,
    main,
    price_spread,
    ratio,
    read_sources,
    rolling_hedge_ratio,
    rolling_intercept,
    run,
    zscore,
)
from chan.series import WindowCrossesScaleBreak, scale_breaks
from chan.vintage import VintageUnavailable
from tests.support.committed_vintages import LIFTED_SOURCES

SPEC = (
    "inputdata_etf/ GLD and USO closes over 1,500 days, 20-row rolling hedge ratio, "
    "first 20 rows dropped, numUnits minus the 20-row z-score with movingAvg and "
    "movingStd, profit over gross dollars, compounded APR, n - 1 Sharpe ratio, 1,480 rows"
)

# --- the committed file --------------------------------------------------------


@pytest.fixture(scope="module")
def sources():
    return read_sources()


@pytest.fixture(scope="module")
def result(sources) -> ExampleThreeOne:
    return example_three_one(sources[1])


def _zero_padded_lag(x: np.ndarray) -> np.ndarray:
    """A ``lag`` that pads its first row with 0 rather than NaN."""
    values = np.asarray(x, dtype=float)
    shifted = np.zeros_like(values)
    shifted[1:] = values[:-1]
    return shifted


def _runs(result: ExampleThreeOne) -> list[Run]:
    return [result.price_spread, result.log_price_spread, result.ratio, result.swapped_ratio]


class TestTheSpecification:
    def test_the_rule_is_the_three_scripts(self) -> None:
        assert (X_SYMBOL, Y_SYMBOL, LOOKBACK) == ("GLD", "USO", 20)

    def test_the_source_is_the_file_the_scripts_load(self) -> None:
        """Each script runs ``load('inputData_ETF', 'tday', 'syms', 'cl')``."""
        assert SOURCE_FILE == "inputData_ETF.mat"


class TestTheVintages:
    def test_the_members_are_the_pinned_source(self, sources) -> None:
        members, closes = sources
        vendor, basis, saved, folder, _ = LIFTED_SOURCES[SOURCE_FILE]
        assert {(m.vendor, m.price_basis, m.obtained) for m in members} == {(vendor, basis, saved)}
        assert [m.path for m in members] == [f"{folder}/gld.csv", f"{folder}/uso.csv"]
        assert list(closes.columns) == [X_SYMBOL, Y_SYMBOL]

    def test_both_legs_are_priced_on_all_1500_days(self, sources) -> None:
        _, closes = sources
        assert closes.shape == (1500, 2)
        assert not closes.isna().any().any()
        assert (str(closes.index[0].date()), str(closes.index[-1].date())) == (
            "2006-04-26",
            "2012-04-09",
        )

    def test_the_runs_keep_1480_rows_from_2006_05_24(self, result: ExampleThreeOne) -> None:
        for each in _runs(result):
            days = each.signal.days
            assert len(days) == len(each.daily) == 1480, each.signal.name
            assert str(days[0].date()) == "2006-05-24", each.signal.name
            assert str(days[-1].date()) == "2012-04-09", each.signal.name


class TestTheFigures:
    """The price spread and the log price spread, beside each script's comment and the book."""

    def test_the_price_spread_apr_is_chans_0_108335(self, result: ExampleThreeOne) -> None:
        apr = result.price_spread.apr
        assert apr == pytest.approx(0.10833467, abs=5e-9), SPEC
        assert f"{apr:f}" == SCRIPT_PRICE_SPREAD[0] == "0.108335", SPEC

    def test_the_books_about_10_9_percent_is_not_its_scripts_figure_rounded(
        self, result: ExampleThreeOne
    ) -> None:
        """Location 1505 prints "about 10.9 percent". The script's own 0.108335 rounds
        to 10.8, so the book's figure does not follow from what its script printed, and the
        run lands the script."""
        apr = result.price_spread.apr
        assert round(100 * apr, 1) == 10.8, SPEC
        assert round(100 * float(SCRIPT_PRICE_SPREAD[0]), 1) == 10.8
        assert BOOK_PRICE_SPREAD[0] == 10.9

    def test_the_price_spread_sharpe_ratio_is_chans_0_589651(self, result: ExampleThreeOne) -> None:
        sharpe = result.price_spread.sharpe
        assert sharpe == pytest.approx(0.58965098, abs=5e-9), SPEC
        assert f"{sharpe:f}" == SCRIPT_PRICE_SPREAD[1] == "0.589651", SPEC
        assert round(sharpe, 2) == BOOK_PRICE_SPREAD[1] == 0.59, SPEC

    def test_the_log_price_spread_apr_is_chans_0_088863(self, result: ExampleThreeOne) -> None:
        apr = result.log_price_spread.apr
        assert apr == pytest.approx(0.08886345, abs=5e-9), SPEC
        assert f"{apr:f}" == SCRIPT_LOG_PRICE_SPREAD[0] == "0.088863", SPEC
        assert round(100 * apr) == BOOK_LOG_PRICE_SPREAD[0] == 9, SPEC

    def test_the_log_price_spread_sharpe_ratio_is_chans_0_504153(
        self, result: ExampleThreeOne
    ) -> None:
        sharpe = result.log_price_spread.sharpe
        assert sharpe == pytest.approx(0.50415292, abs=5e-9), SPEC
        assert f"{sharpe:f}" == SCRIPT_LOG_PRICE_SPREAD[1] == "0.504153", SPEC
        assert round(sharpe, 1) == BOOK_LOG_PRICE_SPREAD[1] == 0.5, SPEC

    def test_the_first_position_is_held_into_2006_06_22(self, result: ExampleThreeOne) -> None:
        """``movingStd`` first fills on the 20th kept row, 2006-06-21, and its position
        earns from the next close. Every row before returns the script's zero-filled 0."""
        for each in _runs(result):
            first_units = np.flatnonzero(np.isfinite(each.units))[0]
            first_return = np.flatnonzero(each.daily)[0]
            assert first_units == LOOKBACK - 1, each.signal.name
            assert str(each.signal.days[first_units].date()) == "2006-06-21", each.signal.name
            assert str(each.signal.days[first_return].date()) == "2006-06-22", each.signal.name


class TestTheRatio:
    """``Ratio.m`` as published misses its comment, and the swapped legs land it."""

    def test_the_published_script_misses_both_figures(self, result: ExampleThreeOne) -> None:
        apr, sharpe = result.ratio.apr, result.ratio.sharpe
        assert apr == pytest.approx(-0.13460781, abs=5e-9), SPEC
        assert sharpe == pytest.approx(-0.70252227, abs=5e-9), SPEC
        assert (f"{apr:f}", f"{sharpe:f}") == ("-0.134608", "-0.702522"), SPEC
        assert (f"{apr:f}", f"{sharpe:f}") != SCRIPT_RATIO, SPEC

    def test_the_script_with_gld_and_uso_swapped_lands_both(self, result: ExampleThreeOne) -> None:
        apr, sharpe = result.swapped_ratio.apr, result.swapped_ratio.sharpe
        assert apr == pytest.approx(-0.14152186, abs=5e-9), SPEC
        assert sharpe == pytest.approx(-0.74666317, abs=5e-9), SPEC
        assert (f"{apr:f}", f"{sharpe:f}") == SCRIPT_RATIO == ("-0.141522", "-0.746663"), SPEC

    def test_keeping_the_first_20_days_matches_neither_figure(self, sources) -> None:
        """The first reading tried after the miss: ``Ratio.m`` without its three deletions."""
        _, closes = sources
        signal = ratio(closes.index, closes[X_SYMBOL], closes[Y_SYMBOL], 0)
        run = linear_mean_reversion(signal, LOOKBACK)
        assert len(run.daily) == 1500, SPEC
        assert (f"{run.apr:f}", f"{run.sharpe:f}") == ("-0.140674", "-0.744310"), SPEC
        assert (f"{run.apr:f}", f"{run.sharpe:f}") != SCRIPT_RATIO

    def test_chans_python_port_matches_neither_figure(self, sources) -> None:
        """The second reading: ``Ratio.py`` from Chan's ``PythonCodesAndData.zip``, whose
        ``inputData_GLD_USO.csv`` equals the committed closes. It drops no rows, pandas
        skips the NaN returns in the product, the mean and the deviation, which ``np.std``
        on a pandas series takes over n rather than n − 1, and the APR still divides by
        all 1,500 rows."""
        _, closes = sources
        prices = closes[[X_SYMBOL, Y_SYMBOL]]
        value = prices[Y_SYMBOL] / prices[X_SYMBOL]
        units = -(value - value.rolling(LOOKBACK).mean()) / value.rolling(LOOKBACK).std()
        positions = pd.DataFrame(np.outer(units, [-1.0, 1.0]), index=prices.index)
        pnl = np.sum(positions.shift().to_numpy() * prices.pct_change().to_numpy(), axis=1)
        daily = pd.Series(pnl, index=prices.index) / positions.shift().abs().sum(axis=1)
        apr = np.prod(1 + daily) ** (252 / len(daily)) - 1
        sharpe = np.sqrt(252) * np.mean(daily) / np.std(daily)
        assert (f"{apr:f}", f"{sharpe:f}") == ("-0.140674", "-0.749583"), SPEC
        assert (f"{apr:f}", f"{sharpe:f}") != SCRIPT_RATIO

    def test_the_ratio_never_returns_above_0_45_after_2008(self, result: ExampleThreeOne) -> None:
        signal = result.ratio.signal
        assert round(float(signal.value[signal.days > "2008-12-31"].max()), 2) == 0.44, SPEC

    def test_uso_ends_at_a_quarter_of_its_starting_ratio_to_gld(
        self, result: ExampleThreeOne
    ) -> None:
        """Figure 3.2's ratio over the traded days, from 1.03 to 0.24, never back above 1.3."""
        value = result.ratio.signal.value
        assert (round(float(value[0]), 2), round(float(value[-1]), 2)) == (1.03, 0.24), SPEC
        assert round(float(value.max()), 2) == 1.30, SPEC
        assert value.max() < 1.3, SPEC

    def test_the_swap_trades_gld_over_uso_and_buys_gld_on_a_positive_unit(
        self, sources, result: ExampleThreeOne
    ) -> None:
        _, closes = sources
        swapped = result.swapped_ratio.signal
        np.testing.assert_array_equal(
            swapped.value, (closes[X_SYMBOL] / closes[Y_SYMBOL]).to_numpy()[LOOKBACK:]
        )
        np.testing.assert_array_equal(
            swapped.prices, closes[[Y_SYMBOL, X_SYMBOL]].to_numpy()[LOOKBACK:]
        )
        assert (swapped.unit_dollars == [-1.0, 1.0]).all()


class TestTheClaims:
    """Location 1505's two claims, with the criteria issue 340 wrote after the first
    transcription ran. Each is the sentence's own word, so no threshold was left to choose."""

    def test_the_ratio_loses_13_5_or_14_2_percent_a_year(self, result: ExampleThreeOne) -> None:
        """Entry 21's conclusion quotes both APRs at one decimal of a percent."""
        assert round(100 * result.ratio.apr, 1) == -13.5, SPEC
        assert round(100 * result.swapped_ratio.apr, 1) == -14.2, SPEC

    def test_the_ratio_loses_money(self, result: ExampleThreeOne) -> None:
        """Location 1505: "perform poorly, with a negative APR". It holds on the script as published
        and on the swapped legs both."""
        assert result.ratio.apr < 0, SPEC
        assert result.swapped_ratio.apr < 0, SPEC

    def test_the_log_price_spread_is_below_the_price_spread_on_both_figures(
        self, result: ExampleThreeOne
    ) -> None:
        """Location 1505: "The APR of 9 percent and Sharpe ratio of 0.5 are actually lower"."""
        assert result.log_price_spread.apr < result.price_spread.apr, SPEC
        assert result.log_price_spread.sharpe < result.price_spread.sharpe, SPEC


class TestThePairDoesNotCointegrate:
    """Location 1505 says GLD and USO "are not, in fact, cointegrated", and the rule trades
    them anyway on a hedge ratio refitted every day over the last 20 days.

    The test is :func:`chan.pair_cointegration.engle_granger` at one lag, USO regressed on
    GLD with an intercept over all 1,500 days, its residual's ADF statistic compared with
    the Engle-Granger critical values for two series. It is the test
    ``blog/price-spread-mean-reversion.md`` teaches, here on Chan's own ETF file.
    """

    def test_engle_granger_does_not_reject_at_10_percent(self, sources) -> None:
        _, closes = sources
        result = engle_granger(closes[Y_SYMBOL].to_numpy(), closes[X_SYMBOL].to_numpy())
        assert result.adf_stat == pytest.approx(-1.5150, abs=5e-5), SPEC
        assert result.hedge_ratio == pytest.approx(-0.2669, abs=5e-5), SPEC
        assert EG_CRIT_N2["10%"] == -3.04
        assert result.adf_stat > EG_CRIT_N2["10%"], SPEC

    def test_engle_granger_does_not_reject_whichever_leg_is_regressed(self, sources) -> None:
        _, closes = sources
        result = engle_granger(closes[X_SYMBOL].to_numpy(), closes[Y_SYMBOL].to_numpy())
        assert result.adf_stat > EG_CRIT_N2["10%"], SPEC

    def test_the_spread_is_almost_all_the_fits_intercept(
        self, sources, result: ExampleThreeOne
    ) -> None:
        """The 20-day regression fits ``USO = c + h·GLD + e``, and the scripts trade
        ``USO − h·GLD``, which is ``c + e``. The intercept ``c`` moves with the window, and
        it carries all but a quarter of a percent of the spread's variance. Traded alone by
        the same rule, the leftover ``e`` earns close to nothing."""
        signal = result.price_spread.signal
        gld, uso = sources[1][X_SYMBOL].to_numpy(), sources[1][Y_SYMBOL].to_numpy()
        intercept = rolling_intercept(uso, gld)[LOOKBACK:]
        np.testing.assert_allclose(
            signal.value - intercept,
            [
                ols(u, np.column_stack([g, np.ones(LOOKBACK)])).resid[-1]
                for g, u in (
                    (
                        sources[1][X_SYMBOL].to_numpy()[t - LOOKBACK + 1 : t + 1],
                        sources[1][Y_SYMBOL].to_numpy()[t - LOOKBACK + 1 : t + 1],
                    )
                    for t in range(LOOKBACK, 1500)
                )
            ],
            atol=1e-9,
        )
        leftover = signal.value - intercept
        assert round(float(np.corrcoef(signal.value, intercept)[0, 1]), 4) == 0.9987, SPEC
        assert round(float(signal.value.std(ddof=1)), 2) == 45.37, SPEC
        assert round(float(leftover.std(ddof=1)), 2) == 2.27, SPEC
        assert round(float(leftover.var(ddof=1) / signal.value.var(ddof=1)), 4) == 0.0025, SPEC
        alone = linear_mean_reversion(
            Signal(
                "leftover", signal.days, signal.prices, signal.hedge, leftover, signal.unit_dollars
            )
        )
        assert (f"{alone.apr:f}", f"{alone.sharpe:f}") == ("-0.005130", "0.082065"), SPEC

    def test_the_20_day_hedge_ratio_changes_sign(self, result: ExampleThreeOne) -> None:
        """Below zero, one unit is long USO and long GLD, so the spread is not a hedge."""
        hedge = result.price_spread.signal.hedge
        assert np.isfinite(hedge).all(), SPEC
        assert (round(float(hedge.min()), 3), round(float(hedge.max()), 3)) == (-0.948, 2.168), SPEC
        assert int((hedge < 0).sum()) == 334, SPEC
        assert len(hedge) == 1480, SPEC


class TestWhatMovesNothing:
    """Two choices a port could get wrong that no Example 3.1 figure can see.

    Each is held here so a reader does not mistake these figures for evidence
    about them. ``tests/test_matlab_helpers.py`` holds each helper on its own.
    """

    def test_lag_padding_with_0_or_nan_gives_the_same_returns(self, sources) -> None:
        """Neither mirror holds ``lag.m``. A NaN pad makes the first row's return NaN, and
        a zero pad divides by a price of 0, so the first row's profit is NaN over zero gross
        dollars. Either NaN is set to 0."""
        _, closes = sources
        nan_padded = example_three_one(closes)
        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(module, "lag1", _zero_padded_lag)
            zero_padded = example_three_one(closes)
        for nan_run, zero_run in zip(_runs(nan_padded), _runs(zero_padded), strict=True):
            np.testing.assert_array_equal(nan_run.daily, zero_run.daily)

    def test_the_standard_deviations_divisor_cancels_out_of_the_return(self, sources) -> None:
        """The return is profit over gross dollars, so scaling every unit by one factor
        leaves it where it was. Book two's ``smartMovingStd``, which divides by n, gives
        the same figures as ``movingStd``. Example 3.2's thresholds do not cancel."""
        _, closes = sources
        plain = example_three_one(closes)
        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(module, "moving_std", smart_moving_std)
            patch.setattr(module, "moving_avg", smart_moving_avg)
            smart = example_three_one(closes)
        for plain_run, smart_run in zip(_runs(plain), _runs(smart), strict=True):
            assert not np.allclose(plain_run.units[LOOKBACK:], smart_run.units[LOOKBACK:])
            np.testing.assert_allclose(plain_run.daily, smart_run.daily, rtol=0, atol=1e-12)


class TestTheScaleBreakDecision:
    def test_neither_leg_carries_a_flagged_day(self, sources) -> None:
        """``tests/test_scale_breaks.py`` pins 58 closes in eight other ETFs of this file."""
        _, closes = sources
        assert scale_breaks(closes[X_SYMBOL]) == []
        assert scale_breaks(closes[Y_SYMBOL]) == []

    @pytest.mark.parametrize("symbol", [X_SYMBOL, Y_SYMBOL])
    @pytest.mark.parametrize("row", [1, 700, 1499])
    def test_either_leg_changing_scale_anywhere_in_the_span_is_refused(
        self, sources, monkeypatch, symbol, row
    ) -> None:
        """The guard reads both legs over every day, the second and the last included."""
        members, closes = sources
        broken = closes.copy()
        broken.loc[broken.index[row:], symbol] *= 10
        monkeypatch.setattr(module, "load_panel", lambda *_a, **_k: (members, broken))
        with pytest.raises(WindowCrossesScaleBreak, match=f"{symbol.lower()}.csv"):
            read_sources()


class TestTheRun:
    def test_it_prints_each_figure_beside_chans(self, sources, monkeypatch, capsys) -> None:
        monkeypatch.setattr(module, "read_sources", lambda *_a, **_k: sources)
        run()
        out = capsys.readouterr().out
        for line, figures in (
            ("Price spread, APR", ("0.108335", "0.108335", "10.9%")),
            ("Price spread, Sharpe ratio", ("0.589651", "0.589651", "0.59")),
            ("Log price spread, APR", ("0.088863", "0.088863", "9%")),
            ("Log price spread, Sharpe ratio", ("0.504153", "0.504153", "0.5")),
            ("Ratio, USO/GLD, APR", ("-0.134608", "-0.141522", "negative")),
            ("Ratio, USO/GLD, Sharpe ratio", ("-0.702522", "-0.746663", "none")),
            ("Ratio, legs swapped, APR", ("-0.141522", "none", "none")),
            ("Ratio, legs swapped, Sharpe ratio", ("-0.746663", "none", "none")),
        ):
            row = next(r for r in out.splitlines() if r.strip().startswith(line + " "))
            assert row.split()[-3:] == list(figures), row
        assert "inputdata_etf/gld.csv" in out and "inputdata_etf/uso.csv" in out
        assert "2006-05-24 to 2012-04-09, 1480 trading days" in out
        assert "Exploratory" in out and "Entry 21" in out


# --- the rule on synthetic arrays ------------------------------------------------


DAYS = pd.bdate_range("2020-01-01", periods=8)


class TestTheRule:
    def test_the_hedge_ratio_recovers_a_planted_slope_and_is_nan_before_the_window(self) -> None:
        x = np.array([1.0, 3.0, 2.0, 5.0, 4.0, 7.0])
        hedge = rolling_hedge_ratio(2.5 * x + 3.0, x, 3)
        assert np.isnan(hedge[:2]).all()
        np.testing.assert_allclose(hedge[2:], 2.5, rtol=0, atol=1e-12)

    def test_the_hedge_ratio_fits_an_intercept(self) -> None:
        """Through the origin, ``y = x + 10`` would give a slope far from 1."""
        x = np.array([1.0, 2.0, 3.0, 4.0])
        assert rolling_hedge_ratio(x + 10.0, x, 4)[3] == pytest.approx(1.0, abs=1e-12)

    def test_the_intercept_comes_from_the_same_fit(self) -> None:
        """``y = 2.5·x + 3`` fits an intercept of 3 on every full window, and NaN before."""
        x = np.array([1.0, 3.0, 2.0, 5.0, 4.0])
        intercept = rolling_intercept(2.5 * x + 3.0, x, 3)
        assert np.isnan(intercept[:2]).all()
        np.testing.assert_allclose(intercept[2:], 3.0, rtol=0, atol=1e-12)
        with pytest.raises(ValueError, match="rolling_intercept takes a window of at least 3"):
            rolling_intercept(x, x, 2)

    def test_the_hedge_ratios_window_ends_on_its_own_row(self) -> None:
        """Row 2 of a window of 3 reads rows 0 to 2. A shock on row 3 moves rows 3 on only."""
        x = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        y = 2.0 * x
        shocked = y.copy()
        shocked[3] += 5.0
        before, after = rolling_hedge_ratio(y, x, 3), rolling_hedge_ratio(shocked, x, 3)
        assert after[2] == pytest.approx(before[2], abs=1e-12)
        assert after[3] != pytest.approx(before[3], abs=1e-6)

    def test_the_z_score_lets_a_nan_spoil_its_window_where_the_smart_helpers_skip_it(
        self,
    ) -> None:
        """The plain ``movingAvg`` and ``movingStd``, not the ``smart`` pair."""
        z = zscore(np.array([1.0, 2.0, np.nan, 4.0, 5.0, 6.0]), 3)
        assert np.isnan(z[:5]).all()
        assert np.isfinite(z[5])

    def test_the_z_scores_average_adds_its_window_oldest_first(self) -> None:
        """Oldest first, the 1 is lost against 1e16 and the mean is 1/3. ``smartMovingAvg``
        adds newest first, keeps it and gives 0, which moves the z-score's last bit."""
        value = np.array([1e16, -1e16, 1.0])
        spread = np.std(value, ddof=1)
        assert zscore(value, 3)[2] == (1.0 - 1 / 3) / spread
        assert zscore(value, 3)[2] != (1.0 - smart_moving_avg(value, 3)[2]) / spread

    def test_another_lookback_reaches_every_step(self, sources) -> None:
        """Every real-data pin runs at 20, so a step that drops its ``lookback`` would hide."""
        _, closes = sources
        result = example_three_one(closes, lookback=10)
        x, y = closes[X_SYMBOL].to_numpy(), closes[Y_SYMBOL].to_numpy()
        for each in _runs(result):
            assert len(each.signal.days) == len(each.daily) == 1490, each.signal.name
            assert np.flatnonzero(np.isfinite(each.units))[0] == 9, each.signal.name
        np.testing.assert_array_equal(
            result.price_spread.signal.hedge, rolling_hedge_ratio(y, x, 10)[10:]
        )

    def test_two_dimensional_series_are_refused(self) -> None:
        with pytest.raises(ValueError, match="two series of one shape"):
            rolling_hedge_ratio(np.ones((5, 2)), np.ones((5, 2)), 3)

    def test_series_of_two_shapes_are_refused(self) -> None:
        with pytest.raises(ValueError, match="two series of one shape"):
            rolling_hedge_ratio(np.ones(5), np.ones(4), 3)

    def test_a_window_too_short_to_fit_a_slope_and_an_intercept_is_refused(self) -> None:
        """Two rows fit both exactly, and one leaves the slope undetermined."""
        with pytest.raises(
            ValueError, match="rolling_hedge_ratio takes a window of at least 3 rows, not 2"
        ):
            rolling_hedge_ratio(np.arange(5.0), np.arange(5.0), 2)

    def test_a_window_holding_a_nan_gives_a_nan_slope_and_the_rest_still_fit(self) -> None:
        """Chan's ``ols`` returns NaN on such a window rather than stopping the run."""
        x = np.array([1.0, 3.0, 2.0, np.nan, 4.0, 7.0, 5.0, 6.0])
        hedge = rolling_hedge_ratio(2.0 * x + 1.0, x, 3)
        assert np.isnan(hedge[[0, 1, 3, 4, 5]]).all()
        np.testing.assert_allclose(hedge[[2, 6, 7]], 2.0, rtol=0, atol=1e-12)

    def test_days_of_another_length_are_refused(self) -> None:
        x = np.arange(1.0, 9.0)
        for build in (price_spread, log_price_spread, ratio):
            with pytest.raises(ValueError, match="one length, not 7, 8 and 8"):
                build(DAYS[:7], x, x + 1.0, 3)

    def test_each_signal_drops_the_first_lookback_rows(self) -> None:
        x = np.arange(1.0, 9.0)
        y = 3.0 * x + np.array([0.1, -0.2, 0.3, 0.0, -0.1, 0.2, -0.3, 0.1])
        for signal in (
            price_spread(DAYS, x, y, 3),
            log_price_spread(DAYS, x, y, 3),
            ratio(DAYS, x, y, 3),
        ):
            assert list(signal.days) == list(DAYS[3:]), signal.name
            np.testing.assert_array_equal(signal.prices, np.column_stack([x, y])[3:])

    def test_the_price_spread_holds_minus_h_dollars_of_x_per_dollar_of_y_per_share(self) -> None:
        x = np.arange(1.0, 9.0)
        y = 3.0 * x + np.array([0.1, -0.2, 0.3, 0.0, -0.1, 0.2, -0.3, 0.1])
        signal = price_spread(DAYS, x, y, 3)
        hedge = rolling_hedge_ratio(y, x, 3)[3:]
        np.testing.assert_array_equal(signal.hedge, hedge)
        np.testing.assert_array_equal(signal.value, y[3:] - hedge * x[3:])
        np.testing.assert_array_equal(signal.unit_dollars, np.column_stack([-hedge * x[3:], y[3:]]))

    def test_the_log_price_spread_fits_and_trades_on_log_prices_in_dollars(self) -> None:
        x = np.arange(1.0, 9.0)
        y = 3.0 * x + np.array([0.1, -0.2, 0.3, 0.0, -0.1, 0.2, -0.3, 0.1])
        signal = log_price_spread(DAYS, x, y, 3)
        hedge = rolling_hedge_ratio(np.log(y), np.log(x), 3)[3:]
        np.testing.assert_array_equal(signal.hedge, hedge)
        np.testing.assert_array_equal(signal.value, np.log(y[3:]) - hedge * np.log(x[3:]))
        np.testing.assert_array_equal(signal.unit_dollars, np.column_stack([-hedge, np.ones(5)]))

    def test_the_ratio_is_y_over_x_with_a_dollar_short_x_and_long_y(self) -> None:
        x, y = np.arange(1.0, 9.0), np.arange(2.0, 10.0)
        signal = ratio(DAYS, x, y, 3)
        assert signal.hedge is None
        np.testing.assert_array_equal(signal.value, y[3:] / x[3:])
        assert (signal.unit_dollars == [-1.0, 1.0]).all()

    def test_the_units_are_minus_the_z_score(self) -> None:
        """A value above its moving average is sold, in proportion to the distance."""
        value = np.array([1.0, 2.0, 3.0, 10.0])
        z = zscore(value, 3)
        assert np.isnan(z[:2]).all()
        assert z[3] == pytest.approx((10.0 - 5.0) / np.std([2.0, 3.0, 10.0], ddof=1), abs=1e-12)
        np.testing.assert_array_equal(linear_units(value, 3), -z)
        assert linear_units(value, 3)[3] < 0

    def test_the_return_is_yesterdays_dollars_times_todays_move_over_gross_dollars(self) -> None:
        positions = np.array([[np.nan, np.nan], [-2.0, 1.0], [1.0, 3.0]])
        prices = np.array([[10.0, 20.0], [10.0, 20.0], [11.0, 19.0]])
        daily = daily_returns(positions, prices)
        assert daily[0] == 0.0 and daily[1] == 0.0
        assert daily[2] == pytest.approx((-2.0 * 0.1 + 1.0 * -0.05) / 3.0, abs=1e-15)

    def test_a_nan_in_either_leg_spoils_the_day_and_sets_it_to_0(self) -> None:
        """MATLAB's ``sum`` does not skip a NaN, so one leg's NaN takes the day with it."""
        positions = np.array([[1.0, 1.0], [1.0, 1.0], [1.0, 1.0]])
        prices = np.array([[10.0, 20.0], [11.0, np.nan], [12.0, 20.0]])
        assert list(daily_returns(positions, prices)) == [0.0, 0.0, 0.0]

    def test_doubling_every_unit_moves_no_return(self) -> None:
        signal = price_spread(
            DAYS, np.arange(1.0, 9.0), np.array([3, 7, 8, 12, 16, 17, 22, 25.0]), 3
        )
        once = linear_mean_reversion(signal, 3)
        assert np.count_nonzero(once.daily) > 0
        positions = 2.0 * once.positions
        np.testing.assert_allclose(daily_returns(positions, signal.prices), once.daily, atol=1e-15)


class TestTheRefusals:
    def test_main_lets_any_other_error_through_as_itself(self, monkeypatch) -> None:
        def fail(*_a, **_k):
            raise ValueError("a bug, not a refusal")

        monkeypatch.setattr(module, "read_sources", fail)
        monkeypatch.setattr("sys.argv", ["price_spread"])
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
        monkeypatch.setattr("sys.argv", ["price_spread"])
        with pytest.raises(SystemExit) as stopped:
            main()
        assert str(stopped.value) == str(refusal)


# --- the post ------------------------------------------------------------------

POST = Path(__file__).resolve().parents[1] / "blog" / "price-spread-ratio-lessons.md"


def _prose(x: float, places: int) -> str:
    """A figure as the post's prose prints it, with a Unicode minus."""
    return f"{x:.{places}f}".replace("-", "−")


class TestThePostQuotesThePins:
    """One copy of each figure the post takes from the run, read from the post itself.

    Other copies of the same figure elsewhere in the post are not always read.
    The prose states these numbers and the tests above derive them, so before
    this class a typo in the post passed every test. Round 1 of the post's
    review changed 204 of its numbers one at a time, and none failed a test.
    Chan's Python port, the post's "a quarter of a percent" and "about a
    twentieth", and Lesson 5's Example 3.2 figures, which
    ``tests/test_bollinger.py`` pins, are not read here.
    """

    text = POST.read_text("utf-8")

    def test_the_file_and_the_traded_days(self, sources, result: ExampleThreeOne) -> None:
        _, closes = sources
        days = result.price_spread.signal.days
        _, _, saved, _, count = LIFTED_SOURCES[SOURCE_FILE]
        assert f"Chan’s own MATLAB file `{SOURCE_FILE}`, saved on {saved}." in self.text
        assert (
            f"Chan’s file holds {count} ETFs over {len(closes):,} trading days, from "
            f"{closes.index[0].date()} to {closes.index[-1].date()}"
        ) in self.text
        assert f"The {len(days):,} days run from {days[0].date()}." in self.text
        assert (
            f"throws away its first {LOOKBACK} days, the window the first hedge ratio is "
            f"fitted on, so the returns of all three run over the same {len(days):,} days. None of "
            f"the three holds a position before {days[LOOKBACK - 1].date()}"
        ) in self.text

    def test_lesson_1_s_table(self, result: ExampleThreeOne) -> None:
        for run_ in (result.price_spread, result.log_price_spread):
            row = f"{run_.apr:.6f} & {run_.sharpe:.6f}"
            assert f"\\text{{Computed}} & {row}" in self.text, run_.signal.name
        apr, sharpe = BOOK_PRICE_SPREAD
        assert f"\\text{{about }} {apr:g}\\% & \\text{{about }} {sharpe:g}" in self.text
        apr, sharpe = BOOK_LOG_PRICE_SPREAD
        assert f"\\text{{Book}} & {apr:g}\\% & {sharpe:g}" in self.text
        for apr, sharpe in (SCRIPT_PRICE_SPREAD, SCRIPT_LOG_PRICE_SPREAD):
            assert f"\\text{{Comment}} & {apr} & {sharpe}" in self.text

    def test_the_first_position_and_the_first_return(self, result: ExampleThreeOne) -> None:
        for each in _runs(result):
            days = each.signal.days
            first_units = int(np.flatnonzero(np.isfinite(each.units))[0])
            first_return = int(np.flatnonzero(each.daily)[0])
            assert (
                f"sets its first position on {days[first_units].date()}, the first day the "
                f"{LOOKBACK}-day standard deviation of the signal exists, and earns its first "
                f"return on {days[first_return].date()}"
            ) in self.text, each.signal.name
            assert (
                f"so that first return comes {first_return} trading days after the "
                f"{len(days):,} days begin"
            ) in self.text
            assert (
                f"so the first {first_return} of those days earn nothing, and they count as days "
                "of zero return in the APR and the Sharpe ratio."
            ) in self.text

    def test_the_book_s_figure_against_its_script_s(self, result: ExampleThreeOne) -> None:
        apr = result.price_spread.apr
        assert (
            f"The price spread’s comment prints {apr:.6f}, which is {100 * apr:.1f} percent at "
            f"one decimal, and the book prints “about {BOOK_PRICE_SPREAD[0]:g} percent”"
        ) in self.text

    def test_lesson_2_s_comparison(self, result: ExampleThreeOne) -> None:
        ps, lps = result.price_spread, result.log_price_spread
        assert (
            f"an APR of {lps.apr:.6f} against {ps.apr:.6f} and a Sharpe ratio of "
            f"{lps.sharpe:.6f} against {ps.sharpe:.6f}"
        ) in self.text

    def test_the_ratio_s_path(self, result: ExampleThreeOne) -> None:
        signal = result.ratio.signal
        after = signal.value[signal.days > "2008-12-31"].max()
        assert (
            f"USO’s price was {signal.value[0]:.2f} times GLD’s on the first of the "
            f"{len(signal.days):,} days and "
            f"{signal.value[-1]:.2f} times it on the last, and the ratio’s highest after 2008 "
            f"was {after:.2f}."
        ) in self.text

    def test_lesson_3_s_runs(self, sources, result: ExampleThreeOne) -> None:
        published, swapped = result.ratio, result.swapped_ratio
        assert f"\\text{{Comment}} & {SCRIPT_RATIO[0]} & {SCRIPT_RATIO[1]}" in self.text
        assert (
            f"The transcription, run on Chan’s file, gives {_prose(published.apr, 6)} and "
            f"{_prose(published.sharpe, 6)}."
        ) in self.text
        assert f"`APR={SCRIPT_RATIO[0]} Sharpe={SCRIPT_RATIO[1]}`" in self.text
        _, closes = sources
        kept = linear_mean_reversion(ratio(closes.index, closes[X_SYMBOL], closes[Y_SYMBOL], 0))
        assert (
            f"**Keeping the first {LOOKBACK} days.** It gives {_prose(kept.apr, 6)} and "
            f"{_prose(kept.sharpe, 6)}"
        ) in self.text
        assert (
            f"\\text{{Published, USO/GLD}} & {published.apr:.6f} & {published.sharpe:.6f}"
        ) in self.text
        assert f"\\text{{Swapped, GLD/USO}} & {swapped.apr:.6f} & {swapped.sharpe:.6f}" in self.text
        assert (
            f"The ratio loses {-100 * published.apr:.1f} percent a year as published and "
            f"{-100 * swapped.apr:.1f} percent with GLD and USO swapped."
        ) in self.text

    def test_lesson_4_s_cointegration_test(self, sources) -> None:
        _, closes = sources
        eg = engle_granger(closes[Y_SYMBOL].to_numpy(), closes[X_SYMBOL].to_numpy())
        assert f"regresses USO on GLD over all {len(closes):,} days" in self.text
        assert f"Its statistic is {_prose(eg.adf_stat, 4)}." in self.text
        assert (
            f"at the 10 percent significance level, is {_prose(EG_CRIT_N2['10%'], 2)}."
        ) in self.text
        assert f"negative, at {_prose(eg.hedge_ratio, 4)}." in self.text

    def test_lesson_4_s_hedge_ratio(self, result: ExampleThreeOne) -> None:
        hedge = result.price_spread.signal.hedge
        assert f"runs from {_prose(hedge.min(), 3)} to {_prose(hedge.max(), 3)}." in self.text
        assert (f"below zero on {int((hedge < 0).sum())} of the {len(hedge):,} days.") in self.text

    def test_lesson_4_s_intercept(self, sources, result: ExampleThreeOne) -> None:
        _, closes = sources
        signal = result.price_spread.signal
        intercept = rolling_intercept(closes[Y_SYMBOL].to_numpy(), closes[X_SYMBOL].to_numpy())
        leftover = signal.value - intercept[LOOKBACK:]
        corr = np.corrcoef(signal.value, intercept[LOOKBACK:])[0, 1]
        assert f"Their correlation is {corr:.4f}." in self.text
        assert (
            f"The spread’s standard deviation is {signal.value.std(ddof=1):.2f} dollars and the "
            f"leftover’s is {leftover.std(ddof=1):.2f}"
        ) in self.text
        alone = linear_mean_reversion(
            Signal(
                "leftover", signal.days, signal.prices, signal.hedge, leftover, signal.unit_dollars
            )
        )
        assert (
            f"an APR of {_prose(alone.apr, 6)} and a Sharpe ratio of {_prose(alone.sharpe, 6)}."
        ) in self.text

    def test_the_figure_s_alt_text(self, result: ExampleThreeOne) -> None:
        alt = re.search(r"!\[(Four line charts[^\]]*)\]\(\.\./docs/figures/", self.text).group(1)
        hedge = result.price_spread.signal.hedge
        assert f"between {_prose(hedge.min(), 3)} and {_prose(hedge.max(), 3)}" in alt
        assert f"below zero on {int((hedge < 0).sum())} of {len(hedge):,} days" in alt
        value = result.ratio.signal.value
        assert (
            f"starts at {value[0]:.2f}, peaks at {value.max():.2f}, falls steeply through late "
            f"2008 and ends at {value[-1]:.2f}"
        ) in alt
        pairs = ", ".join(
            f"{_prose(r.apr, 6)} and {_prose(r.sharpe, 6)}"
            for r in (result.price_spread, result.log_price_spread, result.ratio)
        )
        last = result.swapped_ratio
        assert f"{pairs}, and {_prose(last.apr, 6)} and {_prose(last.sharpe, 6)}" in alt
