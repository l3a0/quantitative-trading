"""The pins for the VIX filter at location 3509 of *Algorithmic Trading*.

This file is the single authority for every number a prose surface quotes
about this replication, with these exceptions.

- ``tests/test_opening_gap.py`` holds Example 7.1's full-calendar figures, and
  ``tests/test_buy_on_gap.py`` holds buy on gap's unfiltered 8.7, 1.5 and 8.5.
- ``tests/test_vix_filter_figures.py`` holds the post's chart, and
  ``tests/test_vix_filter_whiteboard.py`` holds its two sketches' labels and
  alt texts, VIX's closes of 54.92 and 55.28 among them.
- ``tests/test_continuous_futures.py`` holds the 52 futures series in the
  2012-05-17 save and their earliest first day, 1995-10-20.

``docs/replication-log.md`` Entry 47 carries the verdicts and points here row
by row.

Every pin on the committed files reads three vintages and one specification
unless it names another, so they are stated once here.

- **VIX.** ``vix/vix.csv``, lifted from Chan's ``VIX.csv``, chan-csv,
  ``raw``, saved 2012-05-09, 5,635 rows from 1990-01-02 to 2012-05-08, read
  through ``chan.series.load_panel`` as the column ``VIX``.
- **The stocks.** ``inputdataohlcdaily_stocks_20120424/``, the 497 stocks of
  ``inputDataOHLCDaily_stocks_20120424.mat``, chan-mat, adjusted, saved
  2012-04-25, 1,500 days from 2006-05-11 to 2012-04-24, run through
  ``chan.buy_on_gap`` unchanged. Every figure on it is about survivors.
- **FSTX.** ``inputdataohlcdaily_20120517/fstx.csv``, chan-mat, adjusted,
  saved 2012-05-18, 2,000 days from 2004-07-16 to 2012-05-17, run through
  ``chan.opening_gap`` unchanged under both readings of its return line.
- **Specification.** Each rule runs on its full calendar, and its daily
  returns are taken on the days its calendar shares with VIX's, MATLAB's
  ``intersect``. A day is kept when ``backshift(1, vix) > 35`` on that joined
  calendar, strictly above and with NaN keeping nothing. The return figure is
  ``252 · mean`` over the kept days and the Sharpe ratio
  ``√252 · mean / std`` over them, with the std dividing by n − 1, no
  risk-free rate and no cost.

No script ships for location 3509. The FSTX alignment was chosen after six
alignments and two averages were tried, and ``TestTheReadingsThatMiss`` pins
all five alignments and the average that were set aside, each with its
reason. Two of the alignments read VIX on the trade's own date, which looks
ahead, and ``TestTheRules`` holds which close each alignment reads.

Each computed figure is held at six decimals, and each published figure at
the precision Chan printed it, through ``matches``.

Exploratory. Reproducing Chan's figures spends his samples on his rules and
his threshold. The run first ran here on 2026-10-11.

``TestWhatThePostMeasured`` holds what ``blog/vix-filter-lessons.md``
measured after the run, on the same vintages and specification unless a
test names another save or rescales VIX or the stocks, and
``TestThePostsHelpers`` holds the two helpers it added on synthetic series.
"""

from __future__ import annotations

import io
import math
from contextlib import redirect_stdout
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from chan import after_costs, buy_on_gap, opening_gap, paths
from chan import vix_filter as module
from chan.khandani_lo_book_two import gap, matches
from chan.matlab_helpers import backshift
from chan.series import (
    SCALE_BREAK_BOUND,
    WindowCrossesScaleBreak,
    refuse_window_crossing_a_break,
    scale_breaks,
)
from chan.vintage import VintageUnavailable
from chan.vix_filter import (
    BEFORE_FLAG,
    BOOK_BUY_ON_GAP_PERCENT,
    BOOK_BUY_ON_GAP_SHARPE,
    BOOK_FSTX_PERCENT,
    BOOK_FSTX_SHARPE,
    FLAGGED_DAY,
    THRESHOLD,
    VIX_FILE,
    Filtered,
    VixFilter,
    as_of_reading,
    common_days,
    forward_filled_reading,
    guarded_spans,
    latest_close_before,
    main,
    own_calendar_reading,
    qualifies,
    read_sources,
    reading,
    run,
    runs,
    same_day_reading,
    vix_filter,
    vix_filters,
)
from tests.support.committed_vintages import LIFTED_SOURCES

#: Six decimals, the precision every computed pin is held at.
SIX = 1e-6

day = pd.Timestamp

#: VIX's last close, and the last day the buy-on-gap panel holds.
VIX_LAST = day("2012-05-08")
STOCKS_LAST = day("2012-04-24")

SPEC = (
    "vix/vix.csv chan-csv raw saved 2012-05-09, the stock panel chan-mat adjusted saved "
    "2012-04-25, fstx.csv chan-mat adjusted saved 2012-05-18; backshift(1, vix) > 35 on "
    "each joined calendar"
)
AFTER_THE_RUN = "measured by the write-up after the run, so exploratory, and it decides nothing"


def _earlier_save_spec(entry) -> str:
    """The failure message for a test that reads an FSTX save other than ``SPEC``'s."""
    return (
        f"vix/vix.csv chan-csv raw saved 2012-05-09, {entry.path} {entry.vendor} "
        f"{entry.price_basis} saved {entry.saved_date}; backshift(1, vix) > 35 on the joined "
        f"calendar; {AFTER_THE_RUN}"
    )


@pytest.fixture(scope="module")
def sources() -> module.Sources:
    return read_sources()


@pytest.fixture(scope="module")
def result(sources) -> VixFilter:
    return vix_filters(sources)


@pytest.fixture(scope="module")
def fstx_rule(sources) -> opening_gap.OpeningGap:
    return opening_gap.opening_gap(sources.fstx)


@pytest.fixture(scope="module")
def long_rule(sources):
    """Buy on gap run once on the panel, for the tests that read its positions."""
    stocks = sources.stocks
    return buy_on_gap.buy_on_gap(stocks["Open"], stocks["Low"], stocks["Close"])


@pytest.fixture(scope="module")
def printed() -> str:
    """What ``run`` prints, captured once for the tests that read it."""
    out = io.StringIO()
    with redirect_stdout(out):
        run()
    return out.getvalue()


@pytest.fixture
def no_arguments(monkeypatch):
    """``main`` parses ``sys.argv``, which under pytest holds pytest's own arguments."""
    monkeypatch.setattr("sys.argv", ["chan.vix_filter"])


class TestAfterCosts:
    """Entry 47 after 5 bp a side, exploratory, on the span the entry already read."""

    def test_the_sharpe_ratio_at_5_bp_a_side(self, result, long_rule) -> None:
        row = after_costs.gap_under_vix(long_rule, result.buy_on_gap)
        assert row.before == pytest.approx(1.417425, abs=5e-7), SPEC
        assert row.after == pytest.approx(1.3777, abs=5e-5), SPEC

    def test_with_the_idle_days_counted(self, result, long_rule) -> None:
        """The entry annualises over the 190 days its filter keeps. Over all 1,500 the
        ratio is far lower, and that is the one a span of calendar years needs."""
        row = after_costs.gap_under_vix(long_rule, result.buy_on_gap)
        assert len(row.daily) == 190
        assert after_costs.with_idle_days(row, 1500).after == pytest.approx(0.4898, abs=5e-5), SPEC


class TestTheVintages:
    def test_vix_is_its_pinned_source(self, sources) -> None:
        vendor, basis, saved, folder, _ = LIFTED_SOURCES[VIX_FILE]
        assert (vendor, basis, saved, folder) == ("chan-csv", "raw", "2012-05-09", "vix")
        member = sources.vix_member
        assert member.symbol == "VIX"
        assert (member.vendor, member.price_basis, member.obtained) == (vendor, basis, saved)
        assert member.path == "vix/vix.csv"

    def test_vix_holds_5635_closes(self, sources) -> None:
        assert len(sources.vix) == 5635
        assert sources.vix.notna().all()
        assert (sources.vix.index[0], sources.vix.index[-1]) == (day("1990-01-02"), VIX_LAST)

    def test_the_stocks_are_buy_on_gap_s_panel(self, sources) -> None:
        vendor, basis, saved, folder, _ = LIFTED_SOURCES[buy_on_gap.PRICE_FILE]
        assert len(sources.stock_members) == 497
        assert {(m.vendor, m.price_basis, m.obtained) for m in sources.stock_members} == {
            (vendor, basis, saved)
        }
        assert saved == "2012-04-25"
        assert {m.path.split("/")[0] for m in sources.stock_members} == {folder}
        days = sources.stocks["Close"].index
        assert (len(days), days[0], days[-1]) == (1500, day("2006-05-11"), STOCKS_LAST)

    def test_fstx_is_the_opening_gap_s_save(self, sources) -> None:
        vendor, basis, saved, folder, _ = LIFTED_SOURCES[opening_gap.SOURCE_FILE]
        member = sources.fstx_member
        assert (member.vendor, member.price_basis, member.obtained) == (vendor, basis, saved)
        assert saved == "2012-05-18"
        assert member.path == f"{folder}/fstx.csv"
        assert (len(sources.fstx), sources.fstx.index[0], sources.fstx.index[-1]) == (
            2000,
            day("2004-07-16"),
            day("2012-05-17"),
        )


class TestTheJoin:
    """Row 13: the calendar each rule keeps once it is joined to VIX's."""

    def test_buy_on_gap_keeps_all_1500_days(self, result) -> None:
        long = result.buy_on_gap
        assert (len(long.days), long.calendar_days) == (1500, 1500)

    def test_buy_on_gap_s_calendar_is_vix_s_over_its_span(self, sources) -> None:
        """So an alignment that reads the previous day changes only the first day's close.

        The join reads NaN on 2006-05-11 and the latest close before it reads
        11.78, and neither keeps the day.
        """
        days, vix = sources.stocks["Close"].index, sources.vix
        assert vix.loc[days[0] : days[-1]].index.equals(days)
        joined = backshift(1, vix.reindex(days).to_numpy(dtype=float))
        latest = latest_close_before(days, vix)
        assert (joined[1:] == latest[1:]).all()
        assert days[0] == day("2006-05-11")
        assert np.isnan(joined[0])
        assert latest[0] == 11.78 < THRESHOLD

    def test_fstx_keeps_1945_of_its_2000_days(self, result) -> None:
        literal = result.literal
        assert (len(literal.days), literal.calendar_days) == (1945, 2000)
        assert (literal.days[0], literal.days[-1]) == (day("2004-07-16"), VIX_LAST)
        assert result.momentum.days.equals(literal.days)

    def test_fstx_loses_7_days_after_vix_ends_and_48_the_cboe_did_not_trade(self, sources) -> None:
        lost = sources.fstx.index.difference(sources.vix.index)
        assert len(lost) == 55
        after = lost[lost > VIX_LAST]
        assert list(after) == list(pd.bdate_range("2012-05-09", "2012-05-17"))
        before = lost[lost <= VIX_LAST]
        assert len(before) == 48
        # US market holidays such as Independence Day and Thanksgiving.
        assert {day("2005-07-04"), day("2008-11-27"), day("2012-02-20")} <= set(before)

    def test_vix_holds_24_days_in_fstx_s_window_that_fstx_does_not(self, sources) -> None:
        fstx = sources.fstx.index
        extra = sources.vix.loc[fstx[0] : fstx[-1]].index.difference(fstx)
        assert len(extra) == 24

    def test_the_join_takes_each_rule_s_own_returns_on_the_shared_days(
        self, result, fstx_rule
    ) -> None:
        rows = fstx_rule.days.get_indexer(result.literal.days)
        assert (result.literal.daily == fstx_rule.literal[rows]).all()
        assert (result.momentum.daily == fstx_rule.momentum[rows]).all()
        assert (result.literal.held == (fstx_rule.positions[rows] != 0)).all()

    def test_buy_on_gap_s_held_days_are_the_days_it_had_a_position(self, result, long_rule) -> None:
        """2010-03-19 held ten positions and returned exactly 0, and no reading keeps it."""
        long = result.buy_on_gap
        rows = long_rule.days.get_indexer(long.days)
        held = np.count_nonzero(long_rule.positions[rows], axis=1) > 0
        assert (long.held == held).all()
        flat = long.days[long.held & (long.daily == 0)]
        assert list(flat) == [day("2010-03-19")]
        assert not long.qualifies[long.days.get_loc(flat[0])]
        assert np.count_nonzero(long_rule.positions[long_rule.days.get_loc(flat[0])]) == 10, SPEC


class TestTheSpecification:
    """Rows 1 to 4: both rules on the days after a VIX close above 35."""

    def test_the_threshold_is_35(self) -> None:
        assert THRESHOLD == 35

    def test_buy_on_gap_keeps_190_days(self, result) -> None:
        assert result.buy_on_gap.kept == 190

    def test_buy_on_gap_s_return_is_chans_17_2_percent(self, result) -> None:
        long = result.buy_on_gap
        assert long.average_annual_return == pytest.approx(0.171924, abs=SIX)
        assert BOOK_BUY_ON_GAP_PERCENT == "17.2"
        assert matches(100 * long.average_annual_return, BOOK_BUY_ON_GAP_PERCENT)

    def test_buy_on_gap_s_sharpe_ratio_is_chans_1_4(self, result) -> None:
        long = result.buy_on_gap
        assert long.sharpe == pytest.approx(1.417425, abs=SIX)
        assert BOOK_BUY_ON_GAP_SHARPE == "1.4"
        assert matches(long.sharpe, BOOK_BUY_ON_GAP_SHARPE)

    def test_fstx_keeps_185_days(self, result) -> None:
        assert result.literal.kept == result.momentum.kept == 185

    def test_fstx_s_return_is_chans_2_6_percent_under_the_script_s_sign(self, result) -> None:
        literal = result.literal
        assert literal.average_annual_return == pytest.approx(0.025730, abs=SIX)
        assert BOOK_FSTX_PERCENT == "2.6"
        assert matches(100 * literal.average_annual_return, BOOK_FSTX_PERCENT)

    def test_fstx_s_sharpe_ratio_is_chans_0_16_under_the_script_s_sign(self, result) -> None:
        literal = result.literal
        assert literal.sharpe == pytest.approx(0.164869, abs=SIX)
        assert BOOK_FSTX_SHARPE == "0.16"
        assert matches(literal.sharpe, BOOK_FSTX_SHARPE)

    def test_every_gap_is_zero_with_the_sign_the_log_prints(self, result) -> None:
        """The replication log's verdict table, computed minus printed at the printed precision."""
        long, literal = result.buy_on_gap, result.literal
        gaps = [
            gap(100 * long.average_annual_return, BOOK_BUY_ON_GAP_PERCENT),
            gap(long.sharpe, BOOK_BUY_ON_GAP_SHARPE),
            gap(100 * literal.average_annual_return, BOOK_FSTX_PERCENT),
            gap(literal.sharpe, BOOK_FSTX_SHARPE),
        ]
        assert gaps == [0.0] * 4
        assert [math.copysign(1, g) for g in gaps] == [-1, 1, -1, 1]

    @pytest.mark.parametrize("rule", ["buy_on_gap", "literal"])
    def test_the_figures_are_252_times_the_mean_and_the_n_minus_1_sharpe_on_the_kept_days(
        self, result, rule
    ) -> None:
        filtered = getattr(result, rule)
        kept = filtered.daily[filtered.qualifies]
        assert filtered.average_annual_return == pytest.approx(252 * kept.mean(), abs=1e-15)
        assert filtered.sharpe == pytest.approx(
            math.sqrt(252) * kept.mean() / kept.std(ddof=1), abs=1e-12
        )

    def test_a_kept_day_follows_a_joined_day_closing_above_35(self, sources, result) -> None:
        for filtered in (result.buy_on_gap, result.literal):
            closes = sources.vix.reindex(filtered.days).to_numpy()
            rows = np.flatnonzero(filtered.qualifies)
            assert rows.min() > 0
            assert (closes[rows - 1] > 35).all()
            assert (closes[np.flatnonzero(~filtered.qualifies[1:])] <= 35).all()

    def test_the_rule_run_after_the_join_keeps_the_same_fstx_returns(
        self, sources, result, fstx_rule
    ) -> None:
        """Eleven joined days move and none of the 185 kept days does.

        Ten of the eleven are the first joined day after one of the 48 days
        the CBOE did not trade, where the open is set against the high or low
        of two sessions back. Holding the full calendar's spread, that alone
        moves those ten. The eleventh, 2005-09-20, moves through the 90-day
        spread alone. The 7 days after 2012-05-08 follow every joined day, so
        dropping them moves nothing.
        """
        literal = result.literal
        joined = literal.days
        frame = sources.fstx.loc[joined]
        after = opening_gap.opening_gap(frame)
        assert (after.literal[literal.qualifies] == literal.filtered).all()
        assert (after.momentum[literal.qualifies] == result.momentum.filtered).all()
        moved = after.literal != literal.daily
        assert int(moved.sum()) == 11
        assert not moved[literal.qualifies].any()
        lost = sources.fstx.index.difference(sources.vix.index)
        full = fstx_rule.days
        after_a_lost_day = np.array([full[full.get_loc(d) - 1] in lost for d in joined])
        assert int((moved & after_a_lost_day).sum()) == 10
        assert list(joined[moved & ~after_a_lost_day]) == [day("2005-09-20")]
        rows = full.get_indexer(joined)
        op, hi, lo = (frame[f].to_numpy(dtype=float) for f in ("Open", "High", "Low"))
        bar_only = opening_gap.positions(op, hi, lo, fstx_rule.spread[rows])
        assert list(joined[bar_only != fstx_rule.positions[rows]]) == list(
            joined[moved & after_a_lost_day]
        )
        assert int((lost > joined[-1]).sum()) == 7


class TestTheClaim:
    """Row 5: the momentum sign location 2965 describes does not earn location 3509's figures."""

    def test_the_momentum_sign_s_figures(self, result) -> None:
        momentum = result.momentum
        assert momentum.average_annual_return == pytest.approx(-0.025730, abs=SIX)
        assert momentum.sharpe == pytest.approx(-0.164869, abs=SIX)

    def test_neither_lands_the_book(self, result) -> None:
        momentum = result.momentum
        assert not matches(100 * momentum.average_annual_return, BOOK_FSTX_PERCENT)
        assert not matches(momentum.sharpe, BOOK_FSTX_SHARPE)
        assert gap(100 * momentum.average_annual_return, BOOK_FSTX_PERCENT) == -5.2
        assert gap(momentum.sharpe, BOOK_FSTX_SHARPE) == -0.32

    def test_the_momentum_returns_are_the_literal_ones_negated(self, result) -> None:
        assert (result.momentum.daily == -result.literal.daily).all()

    def test_the_momentum_sign_loses_on_the_joined_calendar(self, result) -> None:
        """252 times the mean over all 1,945 joined days, beside the kept days' −0.025730."""
        joined = result.momentum.unfiltered
        assert joined.kept == 1945
        assert joined.average_annual_return == pytest.approx(-0.139950, abs=SIX)


class TestTheReadingsThatMiss:
    """Rows 6 to 12: each reading set aside, and why."""

    def test_the_compounded_apr_prints_17_9_not_17_2(self, result) -> None:
        """Row 6. So location 3509's filtered figure is 252 times the mean.

        Entry 18 found the unfiltered 8.7 percent, in the adjacent sentence,
        to be the compounded APR, so the phrase names both formulas.
        """
        long = result.buy_on_gap
        assert long.apr == pytest.approx(0.179297, abs=SIX)
        assert not matches(100 * long.apr, BOOK_BUY_ON_GAP_PERCENT)
        assert matches(100 * long.apr, "17.9")
        assert gap(100 * long.apr, BOOK_BUY_ON_GAP_PERCENT) == 0.7
        assert result.literal.apr == pytest.approx(0.013762, abs=SIX)

    def test_zeroing_the_other_days_lands_neither_rule(self, result) -> None:
        """Row 7. So the average is taken over the kept days alone."""
        long, literal = result.buy_on_gap.zeroed, result.literal.zeroed
        assert long.kept == 1500
        assert long.average_annual_return == pytest.approx(0.021777, abs=SIX)
        assert long.sharpe == pytest.approx(0.503869, abs=SIX)
        assert matches(100 * long.average_annual_return, "2.2")
        assert gap(100 * long.average_annual_return, BOOK_BUY_ON_GAP_PERCENT) == -15.0
        assert gap(long.sharpe, BOOK_BUY_ON_GAP_SHARPE) == -0.9
        assert literal.kept == 1945
        assert literal.average_annual_return == pytest.approx(0.002447, abs=SIX)
        assert literal.sharpe == pytest.approx(0.050969, abs=SIX)
        assert not matches(100 * literal.average_annual_return, BOOK_FSTX_PERCENT)
        assert not matches(literal.sharpe, BOOK_FSTX_SHARPE)
        assert gap(100 * literal.average_annual_return, BOOK_FSTX_PERCENT) == -2.4
        assert gap(literal.sharpe, BOOK_FSTX_SHARPE) == -0.11

    def test_the_latest_close_before_each_day_prints_2_5(self, result) -> None:
        """Row 8. The Sharpe ratio lands and the return misses, so the join is the reading."""
        as_of = result.as_of
        assert as_of.kept == 188
        assert as_of.average_annual_return == pytest.approx(0.025319, abs=SIX)
        assert as_of.sharpe == pytest.approx(0.163555, abs=SIX)
        assert not matches(100 * as_of.average_annual_return, BOOK_FSTX_PERCENT)
        assert matches(100 * as_of.average_annual_return, "2.5")
        assert gap(100 * as_of.average_annual_return, BOOK_FSTX_PERCENT) == -0.1
        assert matches(as_of.sharpe, BOOK_FSTX_SHARPE)
        sharpe_gap = gap(as_of.sharpe, BOOK_FSTX_SHARPE)
        assert sharpe_gap == 0.0
        assert math.copysign(1, sharpe_gap) == 1

    def test_the_latest_close_reading_adds_three_us_holidays(
        self, sources, result, fstx_rule
    ) -> None:
        """Eurex traded on them and the CBOE did not, so the join drops them."""
        with np.errstate(invalid="ignore"):
            keep = latest_close_before(fstx_rule.days, sources.vix) > THRESHOLD
        extra = fstx_rule.days[keep].difference(result.literal.kept_days)
        assert list(extra) == [day("2008-11-27"), day("2009-01-19"), day("2009-02-16")]
        assert result.literal.kept_days.difference(fstx_rule.days[keep]).empty

    def test_vix_forward_filled_one_row_back_keeps_the_latest_close_s_days(
        self, sources, result, fstx_rule
    ) -> None:
        """Row 10. The second alignment set aside gives the first one's figures, day for day."""
        days = fstx_rule.days
        filled = qualifies(sources.vix.reindex(days, method="ffill").to_numpy())
        with np.errstate(invalid="ignore"):
            latest = latest_close_before(days, sources.vix) > THRESHOLD
        assert (filled == latest).all()
        assert result.forward_filled == result.as_of
        assert result.forward_filled.kept == 188

    def test_the_forward_fill_and_the_latest_close_read_different_closes_on_23_days(
        self, sources, fstx_rule
    ) -> None:
        """FSTX's first day, and 22 days after one the CBOE traded and Eurex did not.

        None of them moves a close across 35. The nearest is 2009-05-04, which
        reads 35.30 as the latest close and 36.50 forward-filled, both above.
        """
        days, vix = fstx_rule.days, sources.vix
        filled = backshift(1, vix.reindex(days, method="ffill").to_numpy(dtype=float))
        latest = latest_close_before(days, vix)
        differ = np.flatnonzero(~((filled == latest) | (np.isnan(filled) & np.isnan(latest))))
        assert len(differ) == 23
        assert differ[0] == 0
        assert np.isnan(filled[0])
        assert latest[0] == vix.loc[day("2004-07-15")] < THRESHOLD
        only_vix = vix.index.difference(days)
        for row in differ[1:]:
            assert ((only_vix > days[row - 1]) & (only_vix < days[row])).any()
            assert (filled[row] > THRESHOLD) == (latest[row] > THRESHOLD)
        nearest = days.get_loc(day("2009-05-04"))
        assert (latest[nearest], filled[nearest]) == (35.30, 36.50)

    def test_the_own_calendar_reading_swaps_the_day_after_each_holiday_for_the_holiday(
        self, sources, result, fstx_rule
    ) -> None:
        keep = qualifies(sources.vix.reindex(fstx_rule.days).to_numpy())
        own = fstx_rule.days[keep]
        joined = result.literal.kept_days
        assert list(own.difference(joined)) == [
            day("2008-11-27"),
            day("2009-01-19"),
            day("2009-02-16"),
        ]
        assert list(joined.difference(own)) == [
            day("2008-11-28"),
            day("2009-01-20"),
            day("2009-02-17"),
        ]

    def test_one_row_back_on_fstx_s_own_calendar_lands_neither(self, result) -> None:
        """Row 9. A day after a US holiday reads the holiday's missing close."""
        own = result.own_calendar
        assert own.kept == 185
        assert own.average_annual_return == pytest.approx(0.045238, abs=SIX)
        assert own.sharpe == pytest.approx(0.291589, abs=SIX)
        assert gap(100 * own.average_annual_return, BOOK_FSTX_PERCENT) == 1.9
        assert gap(own.sharpe, BOOK_FSTX_SHARPE) == 0.13

    def test_same_day_vix_with_nan_on_holidays_is_negative(self, result) -> None:
        """Row 11. The fourth alignment set aside, which looks ahead before any figure is read."""
        same = result.same_day
        assert same.kept == 185
        assert same.average_annual_return == pytest.approx(-0.047063, abs=SIX)
        assert same.sharpe == pytest.approx(-0.297416, abs=SIX)
        assert gap(100 * same.average_annual_return, BOOK_FSTX_PERCENT) == -7.3
        assert gap(same.sharpe, BOOK_FSTX_SHARPE) == -0.46

    def test_same_day_vix_forward_filled_is_negative(self, result) -> None:
        """Row 12. The fifth alignment set aside, which looks ahead before any figure is read."""
        same = result.same_day_filled
        assert same.kept == 188
        assert same.average_annual_return == pytest.approx(-0.046312, abs=SIX)
        assert same.sharpe == pytest.approx(-0.295046, abs=SIX)
        assert gap(100 * same.average_annual_return, BOOK_FSTX_PERCENT) == -7.2
        assert gap(same.sharpe, BOOK_FSTX_SHARPE) == -0.46

    def test_the_same_day_readings_read_vix_on_the_trade_s_own_date(
        self, sources, result, fstx_rule
    ) -> None:
        """Each day kept is one VIX closed above 35 on, a joined day before one the join keeps.

        VIX closes at 16:15 New York time, after FSTX's open on that date, so
        a position held from the open could not have read it.
        """
        days, vix, joined = fstx_rule.days, sources.vix, result.literal
        with np.errstate(invalid="ignore"):
            same = vix.reindex(days).to_numpy(dtype=float) > THRESHOLD
            filled = vix.reindex(days, method="ffill").to_numpy(dtype=float) > THRESHOLD
        assert list(days[same]) == list(joined.days[np.flatnonzero(joined.qualifies) - 1])
        assert reading(fstx_rule.literal, same) == result.same_day
        assert list(days[filled & ~same]) == [
            day("2008-11-27"),
            day("2009-01-19"),
            day("2009-02-16"),
        ]
        assert reading(fstx_rule.literal, filled) == result.same_day_filled

    def test_buy_on_gap_gives_the_same_figures_under_every_previous_day_alignment(
        self, sources, long_rule
    ) -> None:
        long = long_rule
        joined = vix_filter("Buy on gap", long.days, long.daily, long.daily != 0, sources.vix)
        for other in (
            as_of_reading(long.days, long.daily, sources.vix),
            forward_filled_reading(long.days, long.daily, sources.vix),
            own_calendar_reading(long.days, long.daily, sources.vix),
        ):
            assert other.kept == joined.kept == 190
            assert other.average_annual_return == joined.average_annual_return
            assert other.sharpe == joined.sharpe

    def test_the_seven_days_after_vix_ends_could_not_qualify_either_way(
        self, sources, fstx_rule
    ) -> None:
        after = fstx_rule.days[fstx_rule.days > VIX_LAST]
        assert len(after) == 7
        before = latest_close_before(after, sources.vix)
        assert (before == 19.05).all()
        assert sources.vix.loc[VIX_LAST] == 19.05 < THRESHOLD


class TestBesideTheReplication:
    """Rows 14, 15 and 18, which no source prints."""

    def test_both_rules_keep_the_days_from_2008_09_18_to_2011_11_10(self, result) -> None:
        for filtered in (result.buy_on_gap, result.literal):
            kept = filtered.kept_days
            assert (kept[0], kept[-1]) == (day("2008-09-18"), day("2011-11-10"))

    def test_vix_first_closes_above_35_inside_either_window_on_2008_09_17(self, sources) -> None:
        above = sources.vix.loc[day("2004-07-15") :]
        above = above[above > THRESHOLD]
        assert above.index[0] == day("2008-09-17")
        assert above.iloc[0] == 36.22
        assert above.index[-1] == day("2011-11-09")

    def test_no_vix_close_sits_exactly_on_35(self, sources) -> None:
        """So the strict test decides no day here, and ``TestTheRules`` holds it."""
        assert not (sources.vix == THRESHOLD).any()
        assert sources.vix[sources.vix > THRESHOLD].min() == 35.02
        assert sources.vix[sources.vix <= THRESHOLD].max() == 34.95

    def test_buy_on_gap_held_a_position_on_20_of_its_190_kept_days(self, result) -> None:
        long = result.buy_on_gap
        assert long.held_days == 20
        assert long.kept - long.held_days == 170
        assert (long.filtered[~long.held[long.qualifies]] == 0).all()

    def test_fstx_held_a_position_on_43_of_its_185_kept_days(self, result, fstx_rule) -> None:
        literal = result.literal
        assert literal.held_days == result.momentum.held_days == 43
        rows = fstx_rule.days.get_indexer(literal.days)[literal.qualifies]
        assert (fstx_rule.positions[rows] == 1).sum() == 21
        assert (fstx_rule.positions[rows] == -1).sum() == 22

    def test_buy_on_gap_unfiltered_is_entry_18_s_because_the_calendar_is_unchanged(
        self, result
    ) -> None:
        f = result.buy_on_gap.unfiltered
        assert f.kept == 1500
        assert f.average_annual_return == pytest.approx(0.085279, abs=SIX)
        assert f.sharpe == pytest.approx(1.537063, abs=SIX)

    def test_the_join_moves_fstx_s_unfiltered_figures(self, result) -> None:
        """Location 3509's "around 13 percent and 1.4" is Example 7.1's full calendar."""
        joined = result.literal.unfiltered
        assert joined.kept == 1945
        assert joined.average_annual_return == pytest.approx(0.139950, abs=SIX)
        assert joined.sharpe == pytest.approx(1.589197, abs=SIX)
        assert not matches(100 * joined.average_annual_return, "13")
        assert not matches(joined.sharpe, "1.4")
        assert matches(100 * joined.average_annual_return, "14")
        assert matches(joined.sharpe, "1.6")
        full = result.fstx_full
        assert full.average_annual_return == pytest.approx(0.128622, abs=SIX)
        assert full.sharpe == pytest.approx(1.441620, abs=SIX)

    def test_neither_rule_s_kept_days_differ_from_its_other_days_beyond_noise(self, result) -> None:
        """Row 18. Welch's t on mean daily return, kept days against the other joined days.

        The test treats each day as independent of the others. Neither p is
        below 0.4, so neither rule's mean return says which way the filter points.
        """
        long_t, long_p = result.buy_on_gap.welch
        assert long_t == pytest.approx(0.705402, abs=SIX)
        assert long_p == pytest.approx(0.481405, abs=SIX)
        fade_t, fade_p = result.literal.welch
        assert fade_t == pytest.approx(-0.684181, abs=SIX)
        assert fade_p == pytest.approx(0.494679, abs=SIX)
        momentum_t, momentum_p = result.momentum.welch
        assert momentum_t == pytest.approx(-fade_t, abs=1e-12)
        assert momentum_p == pytest.approx(fade_p, abs=1e-12)
        assert min(long_p, fade_p) > 0.4

    def test_welch_s_t_compares_the_kept_days_with_the_rest_unpooled(self) -> None:
        """Four kept days against three others, so a pooled variance would move t.

        With equal groups the pooled t equals Welch's, and only the degrees of
        freedom tell them apart. ``held`` marks neither group, so a test that
        split on it would move t too.
        """
        daily = np.array([0.0, 0.01, 0.03, -0.01, 0.05, 0.02, 0.04])
        keep = np.array([False, True, True, False, True, False, True])
        filtered = Filtered(
            name="rule",
            days=pd.bdate_range("2020-01-06", periods=7),
            daily=daily,
            held=np.array([True, True, False, False, False, False, False]),
            qualifies=keep,
            calendar_days=7,
        )
        a, b = daily[keep], daily[~keep]
        va, vb = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b)
        expected_t = (a.mean() - b.mean()) / math.sqrt(va + vb)
        dof = (va + vb) ** 2 / (va**2 / (len(a) - 1) + vb**2 / (len(b) - 1))
        t, p = filtered.welch
        assert t == pytest.approx(expected_t, abs=1e-12)
        assert t > 0
        assert p == pytest.approx(2 * stats.t.sf(abs(expected_t), dof), abs=1e-12)


class TestWhatThePostMeasured:
    """Pins added with ``blog/vix-filter-lessons.md``, measured after the run.

    Same vintages and specification as the module docstring states, except
    where a test names another. Three read earlier FSTX saves. Two read VIX
    rescaled by its flagged move, one dividing every close from 2007-02-27 on
    and one multiplying every close before it. One reads the stocks with each
    flagged stock's prices divided by its move from its flagged day on. Each
    describes the kept days, VIX's closes, the prices in Chan's files or what
    each rule earned, and none tests anything.
    """

    @pytest.mark.parametrize(
        ("rule", "by_year"),
        [
            ("buy_on_gap", {2008: 68, 2009: 83, 2010: 9, 2011: 30}),
            ("literal", {2008: 65, 2009: 81, 2010: 9, 2011: 30}),
        ],
    )
    def test_the_kept_days_by_calendar_year(self, result, rule, by_year) -> None:
        kept = getattr(result, rule).kept_days
        counts = kept.year.value_counts().sort_index()
        assert counts.to_dict() == by_year, f"{SPEC}; {AFTER_THE_RUN}"
        assert sum(by_year.values()) == getattr(result, rule).kept

    def test_most_kept_days_fall_in_2008_and_2009(self, result) -> None:
        """151 of buy on gap's 190 and 146 of FSTX's 185."""
        for rule, crisis in (("buy_on_gap", 151), ("literal", 146)):
            kept = getattr(result, rule).kept_days
            assert int((kept.year <= 2009).sum()) == crisis, f"{SPEC}; {AFTER_THE_RUN}"

    @pytest.mark.parametrize(("rule", "longest"), [("buy_on_gap", 138), ("literal", 134)])
    def test_each_rule_s_kept_days_form_15_runs(self, result, rule, longest) -> None:
        """A run is kept days with no other joined day between them.

        The longest runs from 2008-09-30 to 2009-04-17 for both rules. FSTX's
        is four days shorter because the CBOE traded on four days inside it
        that Eurex did not, 2008-12-24, 2008-12-26, 2008-12-31 and 2009-04-13.
        """
        filtered = getattr(result, rule)
        found = runs(filtered.qualifies)
        assert len(found) == 15, f"{SPEC}; {AFTER_THE_RUN}"
        lengths = [b - a + 1 for a, b in found]
        assert sum(lengths) == filtered.kept
        first, last = found[int(np.argmax(lengths))]
        assert max(lengths) == longest, f"{SPEC}; {AFTER_THE_RUN}"
        assert (filtered.days[first], filtered.days[last]) == (
            day("2008-09-30"),
            day("2009-04-17"),
        ), f"{SPEC}; {AFTER_THE_RUN}"

    def test_the_kept_runs_match_buy_on_gap_s_and_fstx_s_alike(self, result) -> None:
        """Both rules' 15 runs start and end on the same dates."""
        long, literal = result.buy_on_gap, result.literal
        spans = [[(f.days[a], f.days[b]) for a, b in runs(f.qualifies)] for f in (long, literal)]
        assert spans[0] == spans[1], f"{SPEC}; {AFTER_THE_RUN}"
        longest = []
        for f in (long, literal):
            a, b = max(runs(f.qualifies), key=lambda run: run[1] - run[0])
            longest.append(f.days[a : b + 1])
        assert list(longest[0].difference(longest[1])) == [
            day("2008-12-24"),
            day("2008-12-26"),
            day("2008-12-31"),
            day("2009-04-13"),
        ], f"{SPEC}; {AFTER_THE_RUN}"
        assert longest[1].difference(longest[0]).empty

    def test_vix_closed_above_35_on_190_days_in_15_runs_inside_fstx_s_window(self, sources) -> None:
        """On VIX's own calendar from 2004-07-16 to 2012-05-08, the last day FSTX joins."""
        vix = sources.vix.loc[day("2004-07-16") : VIX_LAST]
        above = (vix > THRESHOLD).to_numpy()
        assert int(above.sum()) == 190, f"{SPEC}; {AFTER_THE_RUN}"
        assert len(runs(above)) == 15, f"{SPEC}; {AFTER_THE_RUN}"
        inside = sources.vix.loc[day("2006-05-11") : STOCKS_LAST]
        assert int((inside > THRESHOLD).sum()) == 190

    def test_vix_s_highest_close_inside_the_window_is_80_86_on_2008_11_20(self, sources) -> None:
        vix = sources.vix.loc[day("2004-07-16") : VIX_LAST]
        assert (vix.max(), vix.idxmax()) == (80.86, day("2008-11-20")), f"{SPEC}; {AFTER_THE_RUN}"

    def test_vix_s_last_close_above_35_inside_the_window_is_36_16(self, sources) -> None:
        vix = sources.vix.loc[day("2004-07-16") : VIX_LAST]
        above = vix[vix > THRESHOLD]
        assert (above.index[-1], above.iloc[-1]) == (day("2011-11-09"), 36.16), (
            f"{SPEC}; {AFTER_THE_RUN}"
        )

    def test_vix_closes_above_35_before_either_window_too(self, sources) -> None:
        """So 2008-09-17 is the first close above 35 inside the windows, not in the file.

        The file's first is 1990-08-06, and 100 closes before 2004-07-16,
        FSTX's first joined day, sit above 35.
        """
        vix = sources.vix
        before = vix[vix.index < day("2004-07-16")]
        assert int((before > THRESHOLD).sum()) == 100, f"{SPEC}; {AFTER_THE_RUN}"
        assert vix[vix > THRESHOLD].index[0] == day("1990-08-06"), f"{SPEC}; {AFTER_THE_RUN}"

    @pytest.mark.parametrize(
        ("rule", "total"),
        [("buy_on_gap", "0.129625"), ("literal", "0.018889"), ("momentum", "-0.018889")],
    )
    def test_the_daily_returns_summed_over_the_kept_days(self, result, rule, total) -> None:
        """Each is the rule's 252 · mean times kept / 252, where the figure's curves end.

        Held as the six decimals the post prints, since a tolerance of one
        unit in the sixth decimal would let a neighbouring printed value pass.
        """
        filtered = getattr(result, rule)
        assert f"{filtered.filtered.sum():.6f}" == total, f"{SPEC}; {AFTER_THE_RUN}"
        assert filtered.summed[-1] == pytest.approx(filtered.filtered.sum(), abs=1e-15)
        assert filtered.summed[-1] == pytest.approx(
            filtered.average_annual_return * filtered.kept / 252, abs=1e-15
        )

    def test_one_kept_day_earns_most_of_buy_on_gap_s_sum(self, result) -> None:
        """2009-04-21 returned 0.093601, 0.722090 of the 0.129625 summed.

        Of the 20 held days, 8 gained and 12 lost. Without that one day, the
        other 189 kept days give 0.048032 and a Sharpe ratio of 0.855003,
        which print as 4.8 percent and 0.86. That is below the 0.069600 that
        252 · mean gives over every day but 2009-04-21, so without that day
        the kept days earn less than every day, not more.
        """
        long = result.buy_on_gap
        kept, days = long.filtered, long.kept_days
        best = int(np.argmax(kept))
        assert days[best] == day("2009-04-21"), f"{SPEC}; {AFTER_THE_RUN}"
        assert kept[best] == pytest.approx(0.093601, abs=SIX), f"{SPEC}; {AFTER_THE_RUN}"
        assert kept[best] / kept.sum() == pytest.approx(0.722090, abs=SIX)
        held = kept[long.held[long.qualifies]]
        assert (int((held > 0).sum()), int((held < 0).sum())) == (8, 12), f"{SPEC}; {AFTER_THE_RUN}"
        rest = reading(np.delete(kept, best), np.ones(len(kept) - 1, dtype=bool))
        assert rest.kept == 189
        assert rest.average_annual_return == pytest.approx(0.048032, abs=SIX), (
            f"{SPEC}; {AFTER_THE_RUN}"
        )
        assert rest.sharpe == pytest.approx(0.855003, abs=SIX), f"{SPEC}; {AFTER_THE_RUN}"
        assert matches(100 * rest.average_annual_return, "4.8")
        assert matches(rest.sharpe, "0.86")
        others = np.delete(long.daily, long.days.get_loc(days[best]))
        every = reading(others, np.ones(len(others), dtype=bool))
        assert every.kept == 1499, SPEC
        assert every.average_annual_return == pytest.approx(0.069600, abs=SIX), (
            f"{SPEC}; {AFTER_THE_RUN}"
        )
        assert rest.average_annual_return < every.average_annual_return, f"{SPEC}; {AFTER_THE_RUN}"
        assert rest.average_annual_return < long.unfiltered.average_annual_return, SPEC

    @pytest.mark.parametrize(
        ("rule", "counts"), [("buy_on_gap", [151, 9, 30]), ("literal", [146, 9, 30])]
    )
    def test_the_15_runs_fall_in_three_spells_a_year_or_more_apart(
        self, result, rule, counts
    ) -> None:
        """Runs at most 22 joined days apart group into three spells.

        The spells run from 2008-09-18 to 2009-05-04, 2010-05-10 to 2010-06-08
        and 2011-08-09 to 2011-11-10, each a year or more from the next.
        """
        filtered = getattr(result, rule)
        found = runs(filtered.qualifies)
        gaps = [b[0] - a[1] for a, b in zip(found, found[1:], strict=False)]
        assert sorted(gaps)[-3] <= 23 < sorted(gaps)[-2], f"{SPEC}; {AFTER_THE_RUN}"
        spells = _spells(filtered)
        spans = [(filtered.days[s[0][0]], filtered.days[s[-1][1]]) for s in spells]
        assert spans == [
            (day("2008-09-18"), day("2009-05-04")),
            (day("2010-05-10"), day("2010-06-08")),
            (day("2011-08-09"), day("2011-11-10")),
        ], f"{SPEC}; {AFTER_THE_RUN}"
        assert [sum(b - a + 1 for a, b in s) for s in spells] == counts, f"{SPEC}; {AFTER_THE_RUN}"
        later = [spans[1][0] - spans[0][1], spans[2][0] - spans[1][1]]
        assert all(g >= pd.Timedelta(days=365) for g in later), f"{SPEC}; {AFTER_THE_RUN}"

    def test_buy_on_gap_s_compounded_apr_over_every_day_is_0_087385(self, result) -> None:
        """Lesson 1's table sets it beside 252 · mean, 0.085279, and the book's 8.7."""
        long = result.buy_on_gap
        assert len(long.daily) == 1500, SPEC
        apr = module.compounded_apr(long.daily)
        assert apr == pytest.approx(0.087385, abs=SIX), f"{SPEC}; {AFTER_THE_RUN}"
        assert matches(100 * apr, "8.7"), SPEC

    def test_inside_the_windows_the_nearest_close_below_35_is_34_78(self, sources) -> None:
        """On 2011-10-20, against 34.95 on 2001-10-18 across the whole file."""
        vix = sources.vix.loc[day("2004-07-16") : VIX_LAST]
        below = vix[vix <= THRESHOLD]
        assert (below.max(), below.idxmax()) == (34.78, day("2011-10-20")), (
            f"{SPEC}; {AFTER_THE_RUN}"
        )
        assert sources.vix[sources.vix <= THRESHOLD].idxmax() == day("2001-10-18"), SPEC

    def test_the_best_kept_day_rests_on_three_opens_10_to_23_percent_down(
        self, sources, long_rule
    ) -> None:
        """On 2009-04-21 buy on gap held ETFC, HBAN and RF.

        ETFC opened 10.3 percent below its previous close, RF 13.7 percent and
        HBAN 22.7 percent, in Chan's file, whose prices are adjusted, and
        nothing compares them with a second source.
        """
        stocks, long = sources.stocks, long_rule
        row = long.days.get_loc(day("2009-04-21"))
        held = stocks["Close"].columns[long.positions[row] != 0]
        assert sorted(held) == ["ETFC", "HBAN", "RF"], f"{SPEC}; {AFTER_THE_RUN}"
        drop = 1 - stocks["Open"].iloc[row][held] / stocks["Close"].iloc[row - 1][held]
        assert drop.round(3).to_dict() == {"ETFC": 0.103, "HBAN": 0.227, "RF": 0.137}, (
            f"{SPEC}; {AFTER_THE_RUN}"
        )
        assert 0.10 <= drop.min() and drop.max() <= 0.23, SPEC

    @pytest.mark.parametrize(
        "save", ["inputDataOHLCDaily_20120511.mat", "inputDataOHLCDaily_20120507.mat"]
    )
    def test_the_two_earlier_2000_day_saves_print_2_5_percent(self, sources, result, save) -> None:
        """The join keeps the same 185 days and gives 0.024899 and 0.162148.

        Only the 2012-05-17 save, the one ``gapFutures_FSTX.m`` loads, lands
        the book's 2.6 percent. Each message names the save the test reads,
        since ``SPEC`` names the 2012-05-17 one.
        """
        entry, fstx = opening_gap.read_sources(source_file=save)
        read = _earlier_save_spec(entry)
        assert len(fstx) == 2000, read
        rule = opening_gap.opening_gap(fstx)
        filtered = module.vix_filter(
            "FSTX", rule.days, rule.literal, rule.positions != 0, sources.vix
        )
        assert filtered.kept_days.equals(result.literal.kept_days), read
        assert filtered.average_annual_return == pytest.approx(0.024899, abs=SIX), read
        assert filtered.sharpe == pytest.approx(0.162148, abs=SIX), read
        assert matches(100 * filtered.average_annual_return, "2.5"), read

    def test_the_1000_day_save_misses_2_6_percent(self, sources) -> None:
        """``inputDataOHLCDaily_20120504.mat`` holds FSTX too, and gives 0.070235.

        So of the four saves that hold FSTX, only the 2012-05-17 one lands
        the book's 2.6 percent, as Lesson 3 says.
        """
        entry, fstx = opening_gap.read_sources(source_file="inputDataOHLCDaily_20120504.mat")
        read = _earlier_save_spec(entry)
        assert len(fstx) == 1000, read
        rule = opening_gap.opening_gap(fstx)
        filtered = module.vix_filter(
            "FSTX", rule.days, rule.literal, rule.positions != 0, sources.vix
        )
        assert filtered.average_annual_return == pytest.approx(0.070235, abs=SIX), read
        assert not matches(100 * filtered.average_annual_return, BOOK_FSTX_PERCENT), read

    def test_the_scale_check_on_the_stocks_flags_30_closes_20_on_kept_days(
        self, sources, result, long_rule
    ) -> None:
        """The check the run leaves off the stocks, run on each from its first price.

        It flags 30 closes in 17 stocks, as ``tests/test_buy_on_gap.py`` pins,
        and 20 of them fall on buy on gap's kept days. Buy on gap held none of
        the 17 stocks from a flagged day through the 91 rows after it. A close
        on row r enters the 20-row average through row r + 20 and, through the
        return on row r + 1, the 90-row spread through row r + 91.
        """
        closes = sources.stocks["Close"]
        flags = [
            (symbol, flagged)
            for symbol in closes.columns
            for flagged in scale_breaks(closes[symbol].loc[closes[symbol].first_valid_index() :])
        ]
        assert len(flags) == 30, f"{SPEC}; {AFTER_THE_RUN}"
        assert len({symbol for symbol, _ in flags}) == 17, f"{SPEC}; {AFTER_THE_RUN}"
        kept = result.buy_on_gap.kept_days
        assert sum(flagged in kept for _, flagged in flags) == 20, f"{SPEC}; {AFTER_THE_RUN}"
        held = long_rule.positions != 0
        for symbol, flagged in flags:
            row, column = long_rule.days.get_loc(flagged), closes.columns.get_loc(symbol)
            reach = row + max(buy_on_gap.SPREAD_LOOKBACK + 1, buy_on_gap.AVERAGE_LOOKBACK) + 1
            assert not held[row:reach, column].any(), f"{symbol} {flagged.date()}; {SPEC}"

    def test_rescaling_the_stocks_from_each_flagged_close_moves_no_position(
        self, sources, result, long_rule
    ) -> None:
        """Each flagged stock's prices from its flagged day on, divided by the size of its move.

        Every position stays where it was, so both filtered figures stay at
        0.171924 and 1.417425.
        """
        stocks = sources.stocks
        frames = {field: stocks[field].copy() for field in ("Open", "Low", "Close")}
        closes = stocks["Close"]
        rescaled = 0
        for symbol in closes.columns:
            prices = closes[symbol].loc[closes[symbol].first_valid_index() :]
            for flagged in scale_breaks(prices):
                move = prices.loc[flagged] / prices.loc[:flagged].iloc[:-1].dropna().iloc[-1]
                for frame in frames.values():
                    frame.loc[flagged:, symbol] = frame.loc[flagged:, symbol] / move
                rescaled += 1
        read = f"the stock panel divided by each flagged move from its day on; {SPEC}"
        read = f"{read}; {AFTER_THE_RUN}"
        assert rescaled == 30, read
        for field, frame in frames.items():
            assert not frame.equals(stocks[field]), f"{field} unchanged; {read}"
        side = buy_on_gap.buy_on_gap(frames["Open"], frames["Low"], frames["Close"])
        assert np.array_equal(side.positions, long_rule.positions), read
        held = np.count_nonzero(side.positions, axis=1) > 0
        filtered = vix_filter("Buy on gap", side.days, side.daily, held, sources.vix)
        assert filtered.kept_days.equals(result.buy_on_gap.kept_days), read
        assert filtered.average_annual_return == pytest.approx(0.171924, abs=SIX), read
        assert filtered.sharpe == pytest.approx(1.417425, abs=SIX), read

    def test_vix_read_as_rescaled_from_its_flagged_day(self, sources, result, long_rule) -> None:
        """Every close from 2007-02-27 on divided by 18.31 / 11.15.

        The lowest close after the flag, 11.98 on 2007-04-16, becomes 7.3,
        below every earlier close, the lowest of which is 9.31 on 1993-12-22.
        Each rule then keeps the same 34 days, from 2008-10-09 to 2008-12-10,
        rather than 190 and 185. Buy on gap held a position on one of them,
        2008-12-09, and lost, so it gives −0.026449, below its 0.085279 on
        every day. FSTX gives 0.419673, above its 0.139950 on every joined
        day. Both of Chan's comparisons point the other way.
        """
        vix = sources.vix
        ratio = vix.loc[FLAGGED_DAY] / vix.loc[BEFORE_FLAG]
        after, earlier = vix.loc[FLAGGED_DAY:], vix.loc[:BEFORE_FLAG]
        assert (after.min(), after.idxmin()) == (11.98, day("2007-04-16")), SPEC
        assert round(after.min() / ratio, 1) == 7.3, f"{SPEC}; {AFTER_THE_RUN}"
        assert (earlier.min(), earlier.idxmin()) == (9.31, day("1993-12-22")), SPEC
        assert after.min() / ratio < earlier.min(), SPEC
        rescaled = vix.copy()
        rescaled.loc[FLAGGED_DAY:] = after / ratio
        held = np.count_nonzero(long_rule.positions, axis=1) > 0
        filtered = vix_filter("Buy on gap", long_rule.days, long_rule.daily, held, rescaled)
        read = f"vix/vix.csv divided by 18.31 / 11.15 from 2007-02-27 on; {SPEC}; {AFTER_THE_RUN}"
        assert filtered.kept == 34, read
        rule = opening_gap.opening_gap(sources.fstx)
        fstx = vix_filter("FSTX", rule.days, rule.literal, rule.positions != 0, rescaled)
        assert fstx.kept_days.equals(filtered.kept_days), read
        assert (filtered.kept_days[0], filtered.kept_days[-1]) == (
            day("2008-10-09"),
            day("2008-12-10"),
        ), read
        on_held = filtered.held[filtered.qualifies]
        assert list(filtered.kept_days[on_held]) == [day("2008-12-09")], read
        assert filtered.filtered[on_held][0] < 0, read
        assert filtered.average_annual_return == pytest.approx(-0.026449, abs=SIX), read
        assert fstx.average_annual_return == pytest.approx(0.419673, abs=SIX), read
        every_day = result.buy_on_gap.unfiltered.average_annual_return
        assert filtered.average_annual_return < every_day, read
        assert fstx.average_annual_return > result.literal.unfiltered.average_annual_return, read

    def test_vix_read_with_every_earlier_close_rescaled(self, sources, result, long_rule) -> None:
        """Every close before 2007-02-27 multiplied by 18.31 / 11.15, the other reading.

        It is the divided reading times 18.31 / 11.15 on every day, so nothing
        in ``VIX.csv`` can favour one over the other. Under both, the lowest
        close after the flag sits below every earlier close by the same
        proportion. Here the earlier closes run from 15.29 to 75.11, so the
        lowest prints as 15.3, above 11.98 on 2007-04-16. 23.81 on 2006-06-13
        becomes 39.1 and 21.46 on 2006-06-14 becomes 35.2, so each rule keeps
        2006-06-14 and 2006-06-15 too. Buy on gap gives 0.170133 on 192 days
        and FSTX 0.025455 on 187, which print as 17.0 and 2.5, not the book's
        17.2 and 2.6. Buy on gap still earns more than on every day and FSTX
        less than on every joined day, so neither of Chan's comparisons
        changes direction. Neither rule held a position on either added day.
        """
        vix = sources.vix
        ratio = vix.loc[FLAGGED_DAY] / vix.loc[BEFORE_FLAG]
        after = vix.loc[FLAGGED_DAY:]
        rescaled = vix.copy()
        rescaled.loc[:BEFORE_FLAG] = vix.loc[:BEFORE_FLAG] * ratio
        divided = vix.copy()
        divided.loc[FLAGGED_DAY:] = after / ratio
        earlier = rescaled.loc[:BEFORE_FLAG]
        read = f"vix/vix.csv times 18.31 / 11.15 before 2007-02-27; {SPEC}; {AFTER_THE_RUN}"
        both_reads = f"{read}, against vix/vix.csv divided by 18.31 / 11.15 from 2007-02-27 on"
        assert np.allclose(rescaled / divided, ratio, rtol=1e-12, atol=0), both_reads
        lows = [s.loc[FLAGGED_DAY:].min() / s.loc[:BEFORE_FLAG].min() for s in (rescaled, divided)]
        assert lows[0] < 1 and math.isclose(*lows, rel_tol=1e-12), both_reads
        assert (round(earlier.min(), 2), round(earlier.max(), 2)) == (15.29, 75.11), read
        assert round(earlier.min(), 1) == 15.3, read
        assert (after.min(), after.max()) == (11.98, 80.86), SPEC
        assert after.min() < earlier.min(), read
        assert earlier.max() < after.max(), read
        assert round(rescaled.loc[day("2006-06-13")], 1) == 39.1, read
        assert vix.loc[day("2006-06-14")] == 21.46, SPEC
        assert round(rescaled.loc[day("2006-06-14")], 1) == 35.2, read
        added = [day("2006-06-14"), day("2006-06-15")]
        held = np.count_nonzero(long_rule.positions, axis=1) > 0
        long = vix_filter("Buy on gap", long_rule.days, long_rule.daily, held, rescaled)
        rule = opening_gap.opening_gap(sources.fstx)
        fstx = vix_filter("FSTX", rule.days, rule.literal, rule.positions != 0, rescaled)
        for filtered, base, kept, value, book in (
            (long, result.buy_on_gap, 192, 0.170133, BOOK_BUY_ON_GAP_PERCENT),
            (fstx, result.literal, 187, 0.025455, BOOK_FSTX_PERCENT),
        ):
            assert list(filtered.kept_days.difference(base.kept_days)) == added, read
            assert base.kept_days.difference(filtered.kept_days).empty, read
            assert filtered.kept == kept, read
            assert filtered.average_annual_return == pytest.approx(value, abs=SIX), read
            assert not matches(100 * filtered.average_annual_return, book), read
            every = base.unfiltered.average_annual_return
            rose, rose_before = (
                filtered.average_annual_return > every,
                base.average_annual_return > every,
            )
            assert rose == rose_before, read
            on_added = filtered.kept_days.get_indexer(added)
            assert not filtered.held[filtered.qualifies][on_added].any(), read


POST = paths.REPO_ROOT / "blog" / "vix-filter-lessons.md"


def _f(value: float) -> str:
    """A figure at six decimals, with the true minus sign the post's prose uses."""
    printed = f"{abs(value):.6f}"
    return f"−{printed}" if value < 0 else printed


def _one(value: float) -> str:
    """A figure at one decimal, with the true minus sign the post's prose uses."""
    printed = f"{abs(value):.1f}"
    return f"−{printed}" if value < 0 else printed


def _tex(value: float) -> str:
    """A figure at six decimals as a table cell writes it, with an ASCII minus."""
    return f"{value:.6f}"


def _spells(filtered: Filtered) -> list[list[tuple[int, int]]]:
    """A rule's runs of kept days, grouped until more than 22 joined days separate two runs."""
    found = runs(filtered.qualifies)
    spells, start = [], 0
    for i, (a, b) in enumerate(zip(found, found[1:], strict=False), 1):
        if b[0] - a[1] > 23:
            spells.append(found[start:i])
            start = i
    spells.append(found[start:])
    return spells


class TestThePostQuotesTheRun:
    """Figures in ``blog/vix-filter-lessons.md``, read from the post itself.

    The tests above derive these numbers and the post states them, so before
    this class a typo in the post passed every test. Round 1 of the post's
    review shifted the last digit of each of 374 numbers in it one at a time,
    and 370 passed. This reads the five tables row by row, the book's rows
    against the book targets the tests pin, and one prose copy of each figure
    Lesson 4 and the fifth open question take from the run, with each verdict
    the fifth open question draws chosen by the measurement behind it. It also reads one
    prose copy each of the zeroed reading's figures, momentum's filtered
    figures, Example 7.1's compounded APR, the closes nearest 35, the join's
    day counts and FSTX's figures on the earlier saves. It reads no other
    copy, so every other copy in the post can still drift here, including
    those in the caption and the alt texts. The sketch tests read the
    sketches' alt texts.
    """

    text = POST.read_text("utf-8")

    def test_lesson_1_s_table(self, result) -> None:
        long = result.buy_on_gap
        every = long.unfiltered
        for row in (
            rf"\text{{Days}} & {long.kept} & {len(long.daily):,} \\".replace(",", "{,}"),
            rf"252 \times \text{{mean}} & {_tex(long.average_annual_return)} & "
            rf"{_tex(every.average_annual_return)} \\",
            rf"\text{{Compounded APR}} & {_tex(long.apr)} & "
            rf"{_tex(module.compounded_apr(long.daily))} \\",
            rf"\text{{Sharpe ratio}} & {_tex(long.sharpe)} & {_tex(every.sharpe)} \\",
        ):
            assert row in self.text, row
        zeroed = long.zeroed
        assert (
            f"It gives {_f(zeroed.average_annual_return)}, which would print as 2.2 percent, "
            f"and a Sharpe ratio of {_f(zeroed.sharpe)},"
        ) in self.text

    def test_lesson_2_s_table(self, result) -> None:
        lit, full = result.literal, result.fstx_full
        joined = lit.unfiltered
        for row in (
            rf"\text{{Days}} & {lit.kept} & {len(lit.daily):,} & {lit.calendar_days:,} \\".replace(
                ",", "{,}"
            ),
            rf"252 \times \text{{mean}} & {_tex(lit.average_annual_return)} & "
            rf"{_tex(joined.average_annual_return)} & {_tex(full.average_annual_return)} \\",
            rf"\text{{Sharpe ratio}} & {_tex(lit.sharpe)} & {_tex(joined.sharpe)} & "
            rf"{_tex(full.sharpe)} \\",
        ):
            assert row in self.text, row
        mom = result.momentum
        assert (
            f"on the kept days it gives {_f(mom.average_annual_return)} and {_f(mom.sharpe)}."
        ) in self.text
        assert f"both the compounded APR, {_f(full.apr)}, and 252 times the mean" in self.text

    def test_lesson_3_s_table(self, result) -> None:
        for label, r in (
            ("Join", result.literal),
            ("Latest close", result.as_of),
            ("Filled forward", result.forward_filled),
            ("Row back", result.own_calendar),
            ("Same day", result.same_day),
            ("Same day, filled", result.same_day_filled),
        ):
            row = (
                rf"\text{{{label}}} & {r.kept} & {_tex(r.average_annual_return)} & "
                rf"{_tex(r.sharpe)} \\"
            )
            assert row in self.text or row.removesuffix(r" \\") + "\n" in self.text, row

    def test_lesson_4_s_year_table_and_figures(self, result, fstx_rule) -> None:
        long, lit = result.buy_on_gap, result.literal
        for year in (2008, 2009, 2010, 2011):
            row = (
                f"{year} & {int((long.kept_days.year == year).sum())} & "
                f"{int((lit.kept_days.year == year).sum())}"
            )
            assert row in self.text, row
        kept = long.filtered
        best = int(np.argmax(kept))
        rest = reading(np.delete(kept, best), np.ones(len(kept) - 1, dtype=bool))
        others = np.delete(long.daily, long.days.get_loc(long.kept_days[best]))
        every = reading(others, np.ones(len(others), dtype=bool))
        assert (
            f"{long.kept_days[best].date()}, returned {_f(kept[best])}, which is "
            f"{_f(kept[best] / kept.sum())}, or 72.2 percent, of the {_f(kept.sum())}"
        ) in self.text
        assert (
            f"the other 189 give {_f(rest.average_annual_return)} and a Sharpe ratio of "
            f"{_f(rest.sharpe)}"
        ) in self.text
        assert f"held a position on only {long.held_days} of its {long.kept} kept days" in self.text
        held = kept[long.held[long.qualifies]]
        rows = fstx_rule.days.get_indexer(lit.days)[lit.qualifies]
        side = fstx_rule.positions[rows]
        for sentence in (
            f"It gained on {int((held > 0).sum())} and lost on {int((held < 0).sum())}.",
            f"which print as {100 * rest.average_annual_return:.1f} percent and {rest.sharpe:.2f}.",
            f"Over all {len(long.daily):,} days but {long.kept_days[best].date()}, 252 times "
            f"the mean is {_f(every.average_annual_return)}, above the other 189 kept days’ "
            f"{_f(rest.average_annual_return)}. So without that day the rise Lesson 1 measures, "
            f"from {_f(long.unfiltered.average_annual_return)} to "
            f"{_f(long.average_annual_return)}, becomes a fall.",
            f"FSTX held a position on {lit.held_days} of its {lit.kept} kept days, long on "
            f"{int((side == 1).sum())} and short on {int((side == -1).sum())}.",
        ):
            assert sentence in self.text, sentence

    def test_lesson_1_s_and_lesson_2_s_book_rows(self) -> None:
        """The book's figures, against the book targets this module and both rules' modules pin."""
        for row in (
            rf"\text{{Book return}} & {BOOK_BUY_ON_GAP_PERCENT}\ \text{{percent}} & "
            rf"{buy_on_gap.BOOK_APR_PERCENT}\ \text{{percent}} \\",
            rf"\text{{Book Sharpe ratio}} & {BOOK_BUY_ON_GAP_SHARPE} & "
            rf"{buy_on_gap.BOOK_SHARPE}" + "\n",
            rf"\text{{Book return}} & {BOOK_FSTX_PERCENT}\% & & "
            rf"\text{{around }} {opening_gap.BOOK_APR_PERCENT}\% \\",
            rf"\text{{Book Sharpe}} & {BOOK_FSTX_SHARPE} & & {opening_gap.BOOK_SHARPE}" + "\n",
        ):
            assert row in self.text, row

    def test_lesson_4_s_closes_above_35(self, sources, result) -> None:
        long, lit = result.buy_on_gap, result.literal
        vix = sources.vix
        window = vix.loc[lit.days[0] : lit.days[-1]]
        above = window[window > THRESHOLD]
        earlier = vix[vix.index < lit.days[0]]
        earlier = earlier[earlier > THRESHOLD]
        for sentence in (
            f"From {lit.days[0].date()} to {lit.days[-1].date()}, the span FSTX’s days share "
            f"with VIX’s, VIX closed above 35 on {len(above)} days.",
            f"from {long.days[0].date()} to {long.days[-1].date()}, and each one keeps the next "
            f"day on buy on gap’s calendar, which is why buy on gap keeps {long.kept} days too.",
            f"The first of those {len(above)} closes was {above.iloc[0]} on "
            f"{above.index[0].date()}. The "
            f"highest was {window.max()} on {window.idxmax().date()}, and the last was "
            f"{above.iloc[-1]} on {above.index[-1].date()}.",
            f"also closes above 35 on {len(earlier)} earlier days, the first of them on "
            f"{earlier.index[0].date()},",
        ):
            assert sentence in self.text, sentence

    def test_lesson_4_s_runs_and_spells(self, result) -> None:
        long, lit = result.buy_on_gap, result.literal
        assert lit.kept_days[[0, -1]].equals(long.kept_days[[0, -1]]), SPEC
        crisis = [int((f.kept_days.year <= 2009).sum()) for f in (long, lit)]
        found = [runs(f.qualifies) for f in (long, lit)]
        assert len(found[0]) == len(found[1])
        first, last = max(found[0], key=lambda run: run[1] - run[0])
        longest = [max(b - a + 1 for a, b in r) for r in found]
        spells = [_spells(f) for f in (long, lit)]
        assert len(spells[0]) == len(spells[1]) == 3, SPEC
        (a0, b0), (a1, b1), (a2, b2) = (
            (long.days[s[0][0]], long.days[s[-1][1]]) for s in spells[0]
        )
        held = [sum(b - a + 1 for a, b in s[0]) for s in spells]
        for sentence in (
            f"Both rules keep days from {long.kept_days[0].date()} to {long.kept_days[-1].date()},",
            rf"\text{{Kept days}} & {long.kept} & {lit.kept}" + "\n",
            f"So {crisis[0]} of buy on gap’s {long.kept} kept days, and {crisis[1]} of FSTX’s "
            f"{lit.kept}, fall in 2008 and 2009.",
            f"Each rule’s kept days form {len(found[0])} runs. The longest, from "
            f"{long.days[first].date()} to {long.days[last].date()}, holds {longest[0]} of buy "
            f"on gap’s days and {longest[1]} of FSTX’s,",
            f"The {len(found[0])} runs fall in only three spells of high VIX, each a year or "
            f"more from the next, so they are not {len(found[0])} separate episodes.",
            f"1. {a0:%B %Y} to {b0:%B %Y}, which holds the {held[0]} and {held[1]} days above.\n"
            f"2. {a1:%B} to {b1:%B %Y}.\n3. {a2:%B} to {b2:%B %Y}.\n",
        ):
            assert sentence in self.text, sentence

    def test_the_fifth_open_question_s_figures(self, sources, result, long_rule) -> None:
        vix, stocks = sources.vix, sources.stocks
        (flagged,) = scale_breaks(vix)
        before = vix.index[vix.index.get_loc(flagged) - 1]
        after = vix.loc[flagged:]
        rescaled_low = after.min() / (vix.loc[flagged] / vix.loc[before])
        bound = math.exp(SCALE_BREAK_BOUND)
        closes = stocks["Close"]
        flags = [
            (symbol, day_)
            for symbol in closes.columns
            for day_ in scale_breaks(closes[symbol].loc[closes[symbol].first_valid_index() :])
        ]
        on_kept = sum(day_ in result.buy_on_gap.kept_days for _, day_ in flags)
        long = result.buy_on_gap
        best = long.kept_days[int(np.argmax(long.filtered))]
        row = long_rule.days.get_loc(best)
        held = closes.columns[long_rule.positions[row] != 0]
        assert len(held) == 3, SPEC
        drop = 1 - stocks["Open"].iloc[row][held] / closes.iloc[row - 1][held]
        ratio = vix.loc[flagged] / vix.loc[before]
        earlier = vix.loc[:before]
        held_days = np.count_nonzero(long_rule.positions, axis=1) > 0
        fstx = opening_gap.opening_gap(sources.fstx)

        def both(series):
            return (
                vix_filter("Buy on gap", long_rule.days, long_rule.daily, held_days, series),
                vix_filter("FSTX", fstx.days, fstx.literal, fstx.positions != 0, series),
            )

        def turned(gap_rule, fstx_rule) -> tuple[bool, bool]:
            """Whether buy on gap's figure fell below every day's, and FSTX's rose above."""
            return (
                gap_rule.average_annual_return < long.unfiltered.average_annual_return,
                fstx_rule.average_annual_return > result.literal.unfiltered.average_annual_return,
            )

        def comparisons(flips: tuple[bool, bool]) -> str:
            """How many of Chan's two comparisons a reading points the other way."""
            if all(flips):
                return "both of Chan’s comparisons would point the other way"
            if any(flips):
                return "one of Chan’s comparisons would point the other way"
            return "neither of Chan’s comparisons would change direction"

        shrunk = vix.copy()
        shrunk.loc[flagged:] = after / ratio
        shrunk_read = f"vix/vix.csv divided by 18.31 / 11.15 from 2007-02-27 on; {SPEC}"
        shrunk_read = f"{shrunk_read}; {AFTER_THE_RUN}"
        shrunk_long, shrunk_fstx = both(shrunk)
        assert shrunk_long.kept_days.equals(shrunk_fstx.kept_days), shrunk_read
        on_held = shrunk_long.filtered[shrunk_long.held[shrunk_long.qualifies]]
        assert len(on_held) == 1, shrunk_read
        lost = "lose" if on_held[0] < 0 else "gain"
        reversed_ = comparisons(turned(shrunk_long, shrunk_fstx))
        mirror = vix.copy()
        mirror.loc[:before] = earlier * ratio
        peak = vix.loc[day("2004-07-16") : before]
        added = [day("2006-06-14"), day("2006-06-15")]
        mirrored, mirrored_fstx = both(mirror)
        read = f"vix/vix.csv times 18.31 / 11.15 before 2007-02-27; {SPEC}; {AFTER_THE_RUN}"
        assert list(mirrored.kept_days.difference(long.kept_days)) == added, read
        favour = (
            "nothing in VIX’s file can favour one over the other"
            if np.allclose(mirror / shrunk, ratio, rtol=1e-12, atol=0)
            else "the file can tell them apart"
        )
        lows = [
            series.loc[flagged:].min() / series.loc[:before].min() for series in (shrunk, mirror)
        ]
        sits = "below" if all(low < 1 for low in lows) else "not below"
        same = ", by the same proportion" if math.isclose(*lows, rel_tol=1e-12) else ""
        earlier_low = mirror.loc[:before].min()
        side_ = "above" if earlier_low > after.min() else "below"
        changed = comparisons(turned(mirrored, mirrored_fstx))
        frames = {field: stocks[field].copy() for field in ("Open", "Low", "Close")}
        for symbol, day_ in flags:
            prices = closes[symbol]
            move = prices.loc[day_] / prices.loc[:day_].iloc[:-1].dropna().iloc[-1]
            for frame in frames.values():
                frame.loc[day_:, symbol] = frame.loc[day_:, symbol] / move
        side = buy_on_gap.buy_on_gap(frames["Open"], frames["Low"], frames["Close"])
        moved = "none" if np.array_equal(side.positions, long_rule.positions) else "some"
        reach = max(buy_on_gap.SPREAD_LOOKBACK + 1, buy_on_gap.AVERAGE_LOOKBACK) + 1
        held_flagged = "none"
        for symbol, day_ in flags:
            row_, column = long_rule.days.get_loc(day_), closes.columns.get_loc(symbol)
            if (long_rule.positions[row_ : row_ + reach, column] != 0).any():
                held_flagged = "some"
        fstx_flags = "none" if not scale_breaks(sources.fstx["Close"]) else "some"
        _, earlier_save = opening_gap.read_sources(source_file="inputDataOHLCDaily_20120511.mat")
        shared = sources.fstx.index.intersection(earlier_save.index)
        same_prices = sources.fstx.loc[shared].equals(earlier_save.loc[shared])
        priced = "the same" if same_prices else "differently"
        below_every = "below every earlier close" if rescaled_low < earlier.min() else "above"
        for sentence in (
            f"It catches only a day-over-day move of more than {bound:.1f} times, so a rescale "
            f"of {bound:.1f} times or less passes it unseen.",
            f"The run applies the check to every FSTX close in the file, and it flags "
            f"{fstx_flags}. Chan’s saves also price FSTX {priced}, as Lesson 3’s fourth "
            f"fact says,",
            f"flags one VIX day, {flagged.date()}, a move from {vix.loc[before]} to "
            f"{vix.loc[flagged]} that reads as real,",
            f"undoing it would mean rescaling the closes on one side of that day by "
            f"{vix.loc[flagged]} over {vix.loc[before]}, either the later ones or the earlier "
            f"ones. The two results differ by that one factor on every day, so {favour}. Under "
            f"either, the lowest close after the flag sits {sits} every close before it{same}.",
            f"Dividing every close from {flagged.date()} on by that factor would make the lowest "
            f"close after it, {after.min()} on {after.idxmin().date()}, a true "
            f"{rescaled_low:.1f}, {below_every} in the file. Each rule would keep "
            f"{shrunk_long.kept} days rather than {long.kept} and {result.literal.kept}. Buy on "
            f"gap would hold a position on one of them and {lost}. As 252 times the mean, it "
            f"would print {_one(100 * shrunk_long.average_annual_return)} percent against "
            f"{100 * long.unfiltered.average_annual_return:.1f} on every day, and FSTX would "
            f"print {100 * shrunk_fstx.average_annual_return:.1f} percent against "
            f"{100 * result.literal.unfiltered.average_annual_return:.0f} on every joined day. "
            f"{reversed_[0].upper()}{reversed_[1:]}.",
            f"Multiplying every close before {flagged.date()} by that factor would put the "
            f"lowest earlier close at {earlier_low:.1f}, {side_} {after.min()} on "
            f"{after.idxmin().date()}. It would make {peak.max()} on {peak.idxmax().date()} a true "
            f"{mirror.loc[peak.idxmax()]:.1f} and {vix.loc[added[0]]} the next day a true "
            f"{mirror.loc[added[0]]:.1f}, which adds {added[0].date()} and {added[1].date()} "
            f"to each rule’s kept days. Buy on gap would print "
            f"{100 * mirrored.average_annual_return:.1f} percent rather than "
            f"{BOOK_BUY_ON_GAP_PERCENT}, and FSTX {100 * mirrored_fstx.average_annual_return:.1f} "
            f"rather than {BOOK_FSTX_PERCENT}, so {changed}.",
            f"Dividing each of those stocks’ prices from each flagged day on by the size of its "
            f"move changes {moved} of buy on gap’s positions.",
            f"the same check flags {len(flags)} closes in {len({s for s, _ in flags})} stocks, "
            f"and {on_kept} of those closes fall on kept days.",
            f"Buy on gap held {held_flagged} of those stocks from the flagged day through the "
            f"{buy_on_gap.SPREAD_LOOKBACK + 1} trading days after it, which covers every day "
            f"whose {buy_on_gap.SPREAD_LOOKBACK}-day standard deviation of daily returns or "
            f"{buy_on_gap.AVERAGE_LOOKBACK}-day moving average reads that close.",
            f"The day that earns most of the {BOOK_BUY_ON_GAP_PERCENT} percent, {best.date()}, "
            f"rests on three opening prices in Chan’s file that sit "
            f"{math.floor(100 * drop.min())} to {math.ceil(100 * drop.max())} percent below "
            f"the previous close.",
        ):
            assert sentence in self.text, sentence

    def test_lesson_5_s_table(self, result) -> None:
        for label, filtered in (
            ("Buy on gap", result.buy_on_gap),
            ("FSTX, fade", result.literal),
            ("FSTX, momentum", result.momentum),
        ):
            t, p = filtered.welch
            assert rf"\text{{{label}}} & {_tex(t)} & {_tex(p)}" in self.text, label

    def test_the_closes_nearest_35(self, sources) -> None:
        vix = sources.vix
        above, below = vix[vix > THRESHOLD], vix[vix <= THRESHOLD]
        inside = vix.loc[day("2004-07-16") : VIX_LAST]
        near = inside[inside <= THRESHOLD]
        both = vix.loc[day("2006-05-11") : day("2012-04-24")]
        assert both[both > THRESHOLD].min() == above.min(), SPEC
        assert both[both <= THRESHOLD].max() == near.max(), SPEC
        assert (
            f"The nearest closes are {above.min()} on {above.idxmin().date()}, just above, and "
            f"{below.max()} on {below.idxmax().date()}, just below. The {above.min()} falls "
            f"inside the dates both rules cover. Inside those dates, the nearest close below 35 is "
            f"{near.max()} on {near.idxmax().date()}."
        ) in self.text

    def test_fstx_s_figures_on_the_earlier_saves(self, sources) -> None:
        """Lesson 3's fourth fact quotes one pair of figures for both earlier 2,000-day saves."""
        for save in ("inputDataOHLCDaily_20120511.mat", "inputDataOHLCDaily_20120507.mat"):
            entry, fstx = opening_gap.read_sources(source_file=save)
            rule = opening_gap.opening_gap(fstx)
            filtered = module.vix_filter(
                "FSTX", rule.days, rule.literal, rule.positions != 0, sources.vix
            )
            sentence = (
                f"the join keeps the same {filtered.kept} days and gives "
                f"{_f(filtered.average_annual_return)} and {_f(filtered.sharpe)}, which print as "
                f"{100 * filtered.average_annual_return:.1f} percent and {filtered.sharpe:.2f}."
            )
            assert sentence in self.text, f"{_earlier_save_spec(entry)}; {sentence}"

    def test_the_join_paragraph(self, sources, result) -> None:
        long, lit = result.buy_on_gap, result.literal
        lost = sources.fstx.index.difference(sources.vix.index)
        after = int((lost > sources.vix.index[-1]).sum())
        for sentence in (
            f"Buy on gap loses none of its {len(long.daily):,} days,",
            f"FSTX is left with {len(lit.daily):,} of its {lit.calendar_days:,}. It loses the "
            f"{after} days after VIX’s last close and {len(lost) - after} days on which Eurex,",
        ):
            assert sentence in self.text, sentence


class TestThePostsSurvivorSentences:
    """``blog/vix-filter-lessons.md`` dates the stock file's list to late 2011.

    ``TestTheListDatesFromLate2011`` in ``tests/test_buy_on_gap.py`` holds the
    evidence against the index fund's holdings. This reads the post's two
    sentences, so one that drifts back to 2012-04-24 fails.
    """

    def test_the_list_dates_from_late_2011(self) -> None:
        text = (paths.REPO_ROOT / "blog" / "vix-filter-lessons.md").read_text(encoding="utf-8")
        assert "Every stock was in the S&P 500 in late 2011, so every figure" in text
        assert "Every stock here was in the S&P 500 in late 2011, so a company" in text
        for old in ("S&P 500 on 2012-04-24", "S&P 500 on the last day"):
            assert old not in text, old


class TestThePostsHelpers:
    """The two helpers the write-up added, on series built so the answer is known."""

    def test_runs_finds_each_stretch_of_true_rows(self) -> None:
        flags = [True, True, False, True, False, False, True, True, True]
        assert runs(flags) == [(0, 1), (3, 3), (6, 8)]

    def test_runs_of_nothing_and_of_everything(self) -> None:
        assert runs([False, False]) == []
        assert runs([]) == []
        assert runs([True, True, True]) == [(0, 2)]

    def test_summed_adds_only_the_kept_days(self) -> None:
        daily = np.array([0.5, 0.02, -0.01, 0.7, 0.03])
        filtered = Filtered(
            name="rule",
            days=pd.bdate_range("2020-01-06", periods=5),
            daily=daily,
            held=np.ones(5, dtype=bool),
            qualifies=np.array([False, True, True, False, True]),
            calendar_days=5,
        )
        np.testing.assert_allclose(filtered.summed, [0.0, 0.02, 0.01, 0.01, 0.04], atol=1e-15)
        assert filtered.summed[-1] == pytest.approx(
            filtered.average_annual_return * filtered.kept / 252, abs=1e-15
        )


class TestTheGuard:
    """Row 16: VIX's flagged day, the spans guarded either side of it, and what the guard misses.

    The guard flags a day-over-day move of more than 1.6 times, so a rescale
    smaller than that passes it on any span. VIX's largest close from FSTX's
    first joined day to the day before the flag sits where such a rescale
    could carry it past 35.
    """

    def test_vix_flags_2007_02_27_alone(self, sources) -> None:
        vix = sources.vix
        assert scale_breaks(vix) == [FLAGGED_DAY]
        assert vix.index[vix.index.get_loc(FLAGGED_DAY) - 1] == BEFORE_FLAG
        assert (vix.loc[BEFORE_FLAG], vix.loc[FLAGGED_DAY]) == (11.15, 18.31)
        # A wrong print could move a figure only if the true close were above 35.
        assert THRESHOLD / vix.loc[BEFORE_FLAG] > 3

    def test_vix_s_largest_close_before_the_flag_sits_inside_the_guard_s_blind_band(
        self, sources
    ) -> None:
        """23.81 on 2006-06-13, which a rescale of 1.47 times, too small to flag, lifts past 35."""
        before = sources.vix.loc[day("2004-07-16") : BEFORE_FLAG]
        assert before.max() == 23.81
        assert before.idxmax() == day("2006-06-13")
        assert math.exp(SCALE_BREAK_BOUND) == pytest.approx(1.6, abs=1e-15)
        assert 23.81 * 1.47 > THRESHOLD
        assert 1.47 < math.exp(SCALE_BREAK_BOUND)

    def test_vix_is_guarded_on_both_sides_of_its_flagged_day_in_each_window(
        self, monkeypatch
    ) -> None:
        seen = []

        def record(legs, *, start, end):
            seen.append(([entry.path for entry, _ in legs], start, end))

        monkeypatch.setattr(module, "refuse_window_crossing_a_break", record)
        read_sources()
        assert seen == [
            (["vix/vix.csv"], day("2006-05-11"), BEFORE_FLAG),
            (["vix/vix.csv"], FLAGGED_DAY, STOCKS_LAST),
            (["vix/vix.csv"], day("2004-07-16"), BEFORE_FLAG),
            (["vix/vix.csv"], FLAGGED_DAY, VIX_LAST),
        ]

    @pytest.mark.parametrize("rule", ["buy_on_gap", "literal"])
    def test_the_two_spans_leave_out_only_the_flagged_move(self, sources, result, rule) -> None:
        """Every day-over-day pair of VIX closes the window reads is guarded, but one.

        The pairs run from the window's first joined day. FSTX's latest-close
        reading also reads 2004-07-15, the close before that day, and no span
        guards the move from it.
        """
        vix, days = sources.vix, getattr(result, rule).days

        def pairs(start, end):
            inside = vix.loc[start:end].index
            return set(zip(inside[:-1], inside[1:], strict=True))

        spans = guarded_spans(days, vix)
        guarded = set().union(*(pairs(start, end) for start, end in spans))
        assert pairs(days[0], days[-1]) - guarded == {(BEFORE_FLAG, FLAGGED_DAY)}
        for start, end in spans:
            assert scale_breaks(vix.loc[start:end]) == []

    @pytest.mark.parametrize("start", ["2004-07-16", "2006-05-11"])
    def test_a_guard_from_either_window_s_start_refuses_on_2007_02_27(self, sources, start) -> None:
        with pytest.raises(
            WindowCrossesScaleBreak, match="vix/vix.csv changes scale on 2007-02-27"
        ):
            refuse_window_crossing_a_break(
                [(sources.vix_member, sources.vix)], start=day(start), end=STOCKS_LAST
            )

    @pytest.mark.parametrize("when", ["2004-08-02", "2006-06-13", "2007-02-26"])
    def test_a_doubling_of_vix_before_its_flagged_day_is_refused(self, when, monkeypatch) -> None:
        """2004-08-02 lies inside FSTX's window alone, and 2007-02-26 ends the first span."""
        real = module.load_panel

        def broken(name, **kwargs):
            members, frame = real(name, **kwargs)
            if name == VIX_FILE:
                frame = frame.copy()
                frame.loc[day(when) :, "VIX"] *= 2
            return members, frame

        monkeypatch.setattr(module, "load_panel", broken)
        with pytest.raises(WindowCrossesScaleBreak, match=f"vix.csv changes scale on {when}"):
            read_sources()

    def test_a_rescale_under_1_6_times_passes_the_guard_and_moves_a_figure(
        self, sources, result
    ) -> None:
        """Closes to 2006-11-30 raised 1.48 times pass both spans, and buy on gap keeps 191 days."""
        vix = sources.vix.copy()
        vix.loc[: day("2006-11-30")] *= 1.48
        for days in (sources.stocks["Close"].index, sources.fstx.index):
            for start, end in guarded_spans(days, vix):
                refuse_window_crossing_a_break([(sources.vix_member, vix)], start=start, end=end)
        long = result.buy_on_gap
        moved = vix_filter("Buy on gap", long.days, long.daily, long.held, vix)
        assert moved.kept == 191

    @pytest.mark.parametrize("when", ["2008-01-02", "2010-06-01", "2012-04-24"])
    def test_a_scale_change_in_vix_after_its_flagged_day_is_refused(
        self, when, monkeypatch
    ) -> None:
        real = module.load_panel

        def broken(name, **kwargs):
            members, frame = real(name, **kwargs)
            if name == VIX_FILE:
                frame = frame.copy()
                frame.loc[day(when) :, "VIX"] *= 10
            return members, frame

        monkeypatch.setattr(module, "load_panel", broken)
        with pytest.raises(WindowCrossesScaleBreak, match="vix.csv changes scale"):
            read_sources()

    def test_a_scale_change_after_the_stocks_end_is_refused_by_fstx_s_span(
        self, monkeypatch
    ) -> None:
        """2012-05-08 lies past buy on gap's window and inside FSTX's."""
        real = module.load_panel

        def broken(name, **kwargs):
            members, frame = real(name, **kwargs)
            if name == VIX_FILE:
                frame = frame.copy()
                frame.loc[VIX_LAST:, "VIX"] *= 10
            return members, frame

        monkeypatch.setattr(module, "load_panel", broken)
        with pytest.raises(WindowCrossesScaleBreak, match="vix.csv changes scale on 2012-05-08"):
            read_sources()

    def test_fstx_is_guarded_by_the_opening_gap_s_own_read(self, monkeypatch) -> None:
        def refuse(data_dir=None, *, source_file=opening_gap.SOURCE_FILE):
            raise WindowCrossesScaleBreak("inputdataohlcdaily_20120517/fstx.csv changes scale")

        monkeypatch.setattr(module.opening_gap, "read_sources", refuse)
        with pytest.raises(WindowCrossesScaleBreak, match="fstx.csv"):
            read_sources()

    def test_the_stocks_are_read_unguarded_as_buy_on_gap_decides(self, sources) -> None:
        """``test_buy_on_gap.py``'s ``TestTheScaleBreakDecision`` holds the 30 flagged closes."""
        _, frames = buy_on_gap.read_sources()
        assert frames["Close"].equals(sources.stocks["Close"])

    def test_read_sources_hands_its_directory_to_every_read(self, monkeypatch) -> None:
        seen = []
        real_panel = module.load_panel
        real_stocks = module.buy_on_gap.read_sources
        real_fstx = module.opening_gap.read_sources

        def panel(name, **kwargs):
            seen.append(("panel", kwargs.get("data_dir")))
            return real_panel(name, **kwargs)

        def stocks(data_dir=None):
            seen.append(("stocks", data_dir))
            return real_stocks(data_dir)

        def fstx(data_dir=None, **kwargs):
            seen.append(("fstx", data_dir))
            return real_fstx(data_dir, **kwargs)

        monkeypatch.setattr(module, "load_panel", panel)
        monkeypatch.setattr(module.buy_on_gap, "read_sources", stocks)
        monkeypatch.setattr(module.opening_gap, "read_sources", fstx)
        read_sources(paths.DATA_DIR)
        assert seen == [
            ("panel", paths.DATA_DIR),
            ("stocks", paths.DATA_DIR),
            ("fstx", paths.DATA_DIR),
        ]


class TestTheRules:
    """Each step on series built so the answer is known."""

    def test_a_close_exactly_on_35_keeps_nothing(self) -> None:
        assert qualifies([35.0, 35.0]).tolist() == [False, False]
        assert qualifies([np.nextafter(35.0, 36), 0.0]).tolist() == [False, True]

    def test_the_test_is_strictly_above_35_not_above_34(self) -> None:
        assert qualifies([34.5, 0.0, 35.5, 0.0]).tolist() == [False, False, False, True]

    def test_the_close_read_is_the_previous_row_s(self) -> None:
        """A close above 35 keeps the next row, not its own."""
        assert qualifies([40.0, 10.0, 10.0]).tolist() == [False, True, False]

    def test_a_nan_keeps_nothing_and_the_first_row_never_qualifies(self) -> None:
        assert qualifies([np.nan, 40.0, np.nan]).tolist() == [False, False, True]
        assert qualifies([40.0]).tolist() == [False]

    def test_the_join_keeps_the_days_both_trade_in_order(self) -> None:
        days = pd.DatetimeIndex(["2020-01-02", "2020-01-03", "2020-01-06", "2020-01-07"])
        vix = pd.Series(1.0, index=pd.DatetimeIndex(["2020-01-01", "2020-01-03", "2020-01-07"]))
        assert list(common_days(days, vix)) == [day("2020-01-03"), day("2020-01-07")]

    @staticmethod
    def _week():
        """Six rule days, VIX missing on the third and above 35 on the second and fifth."""
        days = pd.bdate_range("2020-01-06", periods=6)
        vix = pd.Series([20.0, 40.0, 20.0, 40.0, 20.0], index=days.delete(2))
        daily = np.array([0.01, 0.02, 0.03, 0.04, 0.05, 0.06])
        return days, vix, daily

    def test_the_filter_reads_the_previous_joined_day_across_a_missing_close(self) -> None:
        """The day after a missing VIX close reads the close before the gap."""
        days, vix, daily = self._week()
        filtered = vix_filter("rule", days, daily, daily > 0.03, vix)
        assert list(filtered.days) == list(days.delete(2))
        assert filtered.qualifies.tolist() == [False, False, True, False, True]
        assert filtered.filtered.tolist() == [0.04, 0.06]
        assert filtered.held_days == 2
        assert filtered.calendar_days == 6

    def test_the_own_calendar_reading_reads_the_missing_close_as_nan(self) -> None:
        days, vix, daily = self._week()
        own = own_calendar_reading(days, daily, vix)
        # Row 2 reads row 1's 40 and keeps 0.03, row 3 reads row 2's NaN, and row 5
        # reads row 4's 40 and keeps 0.06.
        assert own.kept == 2
        assert own.average_annual_return == pytest.approx(252 * 0.045)

    def test_the_as_of_reading_reads_the_latest_close_before_each_day(self) -> None:
        days, vix, daily = self._week()
        found = latest_close_before(days, vix)
        assert np.isnan(found[0])
        assert found[1:].tolist() == [20.0, 40.0, 40.0, 20.0, 40.0]
        as_of = as_of_reading(days, daily, vix)
        assert as_of.kept == 3
        assert as_of.average_annual_return == pytest.approx(252 * (0.03 + 0.04 + 0.06) / 3)

    @staticmethod
    def _vix_only_day():
        """Four rule days, with 2020-01-08 at 40 a day only VIX traded."""
        days = pd.DatetimeIndex(["2020-01-06", "2020-01-07", "2020-01-09", "2020-01-10"])
        vix = pd.Series(
            [40.0, 20.0, 40.0, 40.0],
            index=pd.DatetimeIndex(["2020-01-06", "2020-01-07", "2020-01-08", "2020-01-09"]),
        )
        daily = np.array([0.01, 0.02, 0.03, 0.04])
        return days, vix, daily

    def test_the_filter_drops_a_day_only_vix_traded_before_reading_the_previous_close(
        self,
    ) -> None:
        """Thursday reads Tuesday's 20 on the joined calendar, not Wednesday's 40.

        The latest close before Thursday is Wednesday's, so a filter that read
        it would keep Thursday too.
        """
        days, vix, daily = self._vix_only_day()
        filtered = vix_filter("rule", days, daily, daily > 0, vix)
        assert list(filtered.days) == [day("2020-01-06"), day("2020-01-07"), day("2020-01-09")]
        assert filtered.qualifies.tolist() == [False, True, False]
        assert filtered.filtered.tolist() == [0.02]
        with np.errstate(invalid="ignore"):
            latest = latest_close_before(filtered.days, vix) > THRESHOLD
        assert latest.tolist() == [False, True, True]

    def test_the_forward_fill_reads_the_rule_s_previous_day_not_a_later_vix_close(self) -> None:
        """A close on a day only VIX traded is what the latest close reads, and not the fill."""
        days, vix, daily = self._vix_only_day()
        # Thursday reads Wednesday's 40 as the latest close and Tuesday's 20 through the fill.
        filled = forward_filled_reading(days, daily, vix)
        assert filled.kept == 2
        assert filled.average_annual_return == pytest.approx(252 * (0.02 + 0.04) / 2)
        latest = as_of_reading(days, daily, vix)
        assert latest.kept == 3
        assert latest.average_annual_return == pytest.approx(252 * (0.02 + 0.03 + 0.04) / 3)

    def test_the_same_day_readings_keep_the_day_whose_own_close_is_above_35(self) -> None:
        """A close above 35 keeps its own row, where every other reading keeps the next."""
        days, vix, daily = self._week()
        same = same_day_reading(days, daily, vix, forward_fill=False)
        assert same.kept == 2
        assert same.average_annual_return == pytest.approx(252 * (0.02 + 0.05) / 2)
        # The fill gives the missing third row the second row's 40, so it keeps 0.03 too.
        filled = same_day_reading(days, daily, vix, forward_fill=True)
        assert filled.kept == 3
        assert filled.average_annual_return == pytest.approx(252 * (0.02 + 0.03 + 0.05) / 3)

    def test_the_forward_fill_gives_a_missing_close_the_one_before_it(self) -> None:
        """Row 3 reads row 2's 40 carried forward, where a backward fill reads row 4's 20."""
        days, vix, daily = self._week()
        filled = forward_filled_reading(days, daily, vix)
        # Rows 2, 3 and 5 read 40: row 1's close, row 2's carried over the gap, and row 4's.
        assert filled.kept == 3
        assert filled.average_annual_return == pytest.approx(252 * (0.03 + 0.04 + 0.06) / 3)

    def test_every_reading_keeps_nothing_on_a_close_of_exactly_35(self) -> None:
        """The first close is exactly 35, so a test of 35 or more would keep one more day."""
        days = pd.bdate_range("2020-01-06", periods=5)
        vix = pd.Series([35.0, 36.0, 36.0, 0.0, 0.0], index=days)
        daily = np.array([0.01, 0.02, 0.03, 0.04, 0.05])
        # The previous-day readings keep rows 2 and 3, which read 36. Row 1 reads the 35.
        for previous in (
            as_of_reading(days, daily, vix),
            forward_filled_reading(days, daily, vix),
            own_calendar_reading(days, daily, vix),
        ):
            assert previous.kept == 2
            assert previous.average_annual_return == pytest.approx(252 * (0.03 + 0.04) / 2)
        # The same-day readings keep rows 1 and 2, which close at 36. Row 0 closes at 35.
        for forward_fill in (False, True):
            same = same_day_reading(days, daily, vix, forward_fill=forward_fill)
            assert same.kept == 2
            assert same.average_annual_return == pytest.approx(252 * (0.02 + 0.03) / 2)

    def test_buy_on_gap_held_a_day_it_had_a_position_whatever_the_day_returned(
        self, monkeypatch
    ) -> None:
        """A day with positions on and a zero return still counts as held.

        ``vix_filters`` reads ``held`` off the positions, so the middle day
        below, with no position and a nonzero return, is not held either.
        """
        days = pd.bdate_range("2020-01-06", periods=3)
        long = SimpleNamespace(
            days=days,
            daily=np.array([0.0, 0.01, 0.0]),
            positions=np.array([[1, 0], [0, 0], [0, 0]]),
        )
        rule = SimpleNamespace(
            days=days,
            literal=np.array([0.0, 0.01, 0.0]),
            momentum=np.array([0.0, -0.01, 0.0]),
            positions=np.array([1, 0, -1]),
            literal_figures=None,
        )
        monkeypatch.setattr(module.buy_on_gap, "buy_on_gap", lambda *_: long)
        monkeypatch.setattr(module.opening_gap, "opening_gap", lambda *_: rule)
        sources = module.Sources(
            vix_member=None,
            vix=pd.Series([40.0, 40.0, 40.0], index=days),
            stock_members=[],
            stocks={"Open": None, "Low": None, "Close": None},
            fstx_member=None,
            fstx=None,
        )
        found = vix_filters(sources)
        assert found.buy_on_gap.held.tolist() == [True, False, False]
        assert found.literal.held.tolist() == [True, False, True]

    def test_a_day_before_vix_s_first_close_reads_nan(self) -> None:
        vix = pd.Series([40.0], index=pd.DatetimeIndex(["2020-01-07"]))
        days = pd.DatetimeIndex(["2020-01-06", "2020-01-07", "2020-01-08"])
        found = latest_close_before(days, vix)
        assert np.isnan(found[:2]).all()
        assert found[2] == 40.0

    def test_the_figures_on_a_known_series(self) -> None:
        daily = np.array([0.0, 0.02, -0.01, 0.03])
        keep = np.array([False, True, True, True])
        filtered = Filtered(
            name="rule",
            days=pd.bdate_range("2020-01-06", periods=4),
            daily=daily,
            held=np.array([False, True, True, False]),
            qualifies=keep,
            calendar_days=4,
        )
        kept = daily[keep]
        assert filtered.kept == 3
        assert filtered.average_annual_return == pytest.approx(252 * kept.mean())
        assert filtered.sharpe == pytest.approx(math.sqrt(252) * kept.mean() / kept.std(ddof=1))
        assert filtered.apr == pytest.approx((1.02 * 0.99 * 1.03) ** (252 / 3) - 1)
        assert filtered.held_days == 2
        assert filtered.zeroed.average_annual_return == pytest.approx(252 * daily.mean())
        assert filtered.zeroed.kept == 4
        assert filtered.unfiltered.average_annual_return == pytest.approx(252 * daily.mean())
        assert reading(daily, keep).sharpe == filtered.sharpe


class TestTheReport:
    @staticmethod
    def _row(out: str, label: str) -> list[str]:
        return next(r for r in out.splitlines() if r.strip().startswith(label)).split()

    def test_it_prints_both_rules_beside_the_book(self, printed) -> None:
        assert self._row(printed, "Buy on gap   ")[-7:] == [
            "190",
            "0.171924",
            "17.2",
            "reproduced",
            "1.417425",
            "1.4",
            "reproduced",
        ]
        assert self._row(printed, "FSTX, literal   ")[-7:] == [
            "185",
            "0.025730",
            "2.6",
            "reproduced",
            "0.164869",
            "0.16",
            "reproduced",
        ]
        assert self._row(printed, "FSTX, momentum")[-9:] == [
            "185",
            "-0.025730",
            "2.6",
            "gap",
            "-5.2",
            "-0.164869",
            "0.16",
            "gap",
            "-0.32",
        ]

    def test_it_prints_the_readings_that_miss(self, printed) -> None:
        assert self._row(printed, "Buy on gap, compounded APR")[-5:] == [
            "190",
            "0.179297",
            "17.2",
            "gap",
            "+0.7",
        ]
        assert self._row(printed, "FSTX, literal, latest VIX close before")[-8:] == [
            "188",
            "0.025319",
            "2.6",
            "gap",
            "-0.1",
            "0.163555",
            "0.16",
            "reproduced",
        ]
        assert self._row(printed, "FSTX, literal, one row back")[-9:] == [
            "185",
            "0.045238",
            "2.6",
            "gap",
            "+1.9",
            "0.291589",
            "0.16",
            "gap",
            "+0.13",
        ]
        assert self._row(printed, "FSTX, literal, forward-filled, one row back")[-8:] == [
            "188",
            "0.025319",
            "2.6",
            "gap",
            "-0.1",
            "0.163555",
            "0.16",
            "reproduced",
        ]
        assert self._row(printed, "FSTX, literal, same-day VIX, NaN on holidays")[-9:] == [
            "185",
            "-0.047063",
            "2.6",
            "gap",
            "-7.3",
            "-0.297416",
            "0.16",
            "gap",
            "-0.46",
        ]
        assert self._row(printed, "FSTX, literal, same-day VIX, forward-filled")[-9:] == [
            "188",
            "-0.046312",
            "2.6",
            "gap",
            "-7.2",
            "-0.295046",
            "0.16",
            "gap",
            "-0.46",
        ]
        assert "The same-day rows look ahead." in printed
        assert self._row(printed, "FSTX, literal, other days zeroed")[-9:] == [
            "1945",
            "0.002447",
            "2.6",
            "gap",
            "-2.4",
            "0.050969",
            "0.16",
            "gap",
            "-0.11",
        ]
        assert self._row(printed, "Buy on gap, other days zeroed")[-9:] == [
            "1500",
            "0.021777",
            "17.2",
            "gap",
            "-15",
            "0.503869",
            "1.4",
            "gap",
            "-0.9",
        ]

    def test_it_prints_the_vintages_the_join_and_the_counts(self, printed) -> None:
        assert printed.startswith(
            "The VIX filter on buy on gap and the STOXX Europe 50 gap rule, "
            "Algorithmic Trading location 3509"
        )
        assert "vix/vix.csv   chan-csv raw, saved 2012-05-09" in printed
        assert "inputdataohlcdaily_stocks_20120424/" in printed
        assert "inputdataohlcdaily_20120517/fstx.csv" in printed
        assert (
            "join      Buy on gap keeps 1500 of its 1500 days, 2006-05-11 to 2012-04-24" in printed
        )
        assert "join      FSTX keeps 1945 of its 2000 days, 2004-07-16 to 2012-05-08" in printed
        assert "a day is kept when VIX closed above 35 on the previous joined day" in printed
        assert "guard     VIX over each window but its flagged move, 2007-02-26 to 2007-02-27" in (
            printed
        )
        assert (
            "kept days      2008-09-18 to 2011-11-10 for buy on gap, "
            "2008-09-18 to 2011-11-10 for FSTX" in printed
        )
        assert (
            "held           buy on gap on 20 of its 190 kept days, FSTX on 43 of its 185" in printed
        )
        for line in (
            "Buy on gap, all 1500 joined days: 252 x mean 0.085279, Sharpe ratio 1.537063",
            "FSTX, literal, all 1945 joined days: 252 x mean 0.139950, Sharpe ratio 1.589197",
            "all 2000 days of Example 7.1: 252 x mean 0.128622, Sharpe ratio 1.441620",
            "Buy on gap, kept days against the other joined days: t 0.705402, p 0.481405",
            "FSTX, literal, kept days against the other joined days: t -0.684181, p 0.494679",
        ):
            assert line in printed
        assert (
            "No script ships for location 3509. The FSTX alignment was chosen after six were "
            "tried, and the five set aside are above." in printed
        )
        assert "Exploratory." in printed

    def test_a_miss_is_reported_as_one(self) -> None:
        assert module._verdict(2.5730, BOOK_FSTX_PERCENT) == "reproduced"
        assert module._verdict(2.5319, BOOK_FSTX_PERCENT) == "gap -0.1"
        assert module._verdict(17.9297, BOOK_BUY_ON_GAP_PERCENT) == "gap +0.7"

    def test_run_returns_the_specification(self) -> None:
        with redirect_stdout(io.StringIO()):
            found = run()
        assert found.literal.average_annual_return == pytest.approx(0.025730, abs=SIX)

    def test_run_reads_the_directory_it_is_given(self, tmp_path) -> None:
        with pytest.raises(VintageUnavailable, match="VIX.csv"):
            run(tmp_path)

    def test_main_turns_a_guard_refusal_into_one_line(self, monkeypatch, no_arguments) -> None:
        def refuse(legs, *, start, end):
            raise WindowCrossesScaleBreak("vix/vix.csv changes scale")

        monkeypatch.setattr(module, "refuse_window_crossing_a_break", refuse)
        with pytest.raises(SystemExit, match="vix.csv changes scale") as stopped:
            main()
        assert str(stopped.value) == "vix/vix.csv changes scale"

    def test_main_turns_a_missing_vintage_into_one_line(
        self, monkeypatch, tmp_path, no_arguments
    ) -> None:
        monkeypatch.setattr(paths, "DATA_DIR", tmp_path)
        with pytest.raises(SystemExit, match="VIX.csv"):
            main()

    def test_main_lets_any_other_error_through(self, monkeypatch, no_arguments) -> None:
        def broken(*_a, **_k):
            raise ValueError("a programming error keeps its traceback")

        monkeypatch.setattr(module, "run", broken)
        with pytest.raises(ValueError, match="keeps its traceback"):
            main()

    def test_main_refuses_an_argument(self, monkeypatch) -> None:
        monkeypatch.setattr("sys.argv", ["chan.vix_filter", "--bogus"])
        with pytest.raises(SystemExit) as refused:
            main()
        assert refused.value.code == 2
