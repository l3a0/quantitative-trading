"""The pins for the charts in the post on Bollinger bands on GLD and USO, Example 3.2.

``tests/test_bollinger.py`` holds what the run computes. This file holds that
the figure draws those numbers, so a generator that plotted the wrong series,
swapped a panel, mislabelled a run or dropped a band line fails even when the
arithmetic is right. The post's chart of the later test is held by
``tests/test_bollinger_later.py``. Some numbers repeat here on purpose, because a figure's
labels are prose and the suite is the authority for every number prose quotes.
No test compares bytes, for the reason ``tests/test_regime_figure.py`` gives.

The second chart, of each rule's drawdown, is held the same way, against the
deepest drawdowns and longest spells ``tests/test_bollinger.py``'s
``TestTheDrawdowns`` pins.

The figure reads the vintage and the specification ``tests/test_bollinger.py``
names as its ``SPEC``, which every failure message here carries too. The
dashed line is the run with ``movingStd`` swapped for ``smartMovingStd``, and
it is held here against that file's ``by_n`` fixture, built the same way.

Exploratory, like everything Example 3.2 computes here.
"""

from __future__ import annotations

from dataclasses import replace

import numpy as np
import pandas as pd
import pytest
from matplotlib.colors import same_color
from matplotlib.dates import DateFormatter, YearLocator, date2num, num2date

from chan import bollinger, paths, price_spread
from chan import bollinger_figures as figures
from chan.bollinger import bollinger_band, example_three_two
from chan.bollinger_figures import (
    BANDS,
    BOLLINGER_FIGURE,
    DRAWDOWN_FIGURE,
    RULES,
    RUNS,
    Underwater,
    cumulative_return,
    divided_by_n,
    legend_label,
    main,
    make_bollinger_figure,
    make_drawdown_figure,
    underwater,
    zscore_divided_by_n,
)
from chan.matlab_helpers import calculate_max_dd, drawdown_path, smart_moving_std
from chan.paths import FIGURES_DIR
from chan.price_spread import read_sources
from chan.regime_figure import ACCENT, GOOD, LOST
from chan.series import WindowCrossesScaleBreak
from chan.vintage import VintageUnavailable
from tests.test_bollinger import SPEC


@pytest.fixture(scope="module")
def sources():
    return read_sources()


@pytest.fixture(scope="module")
def result(sources):
    return example_three_two(sources[1])


@pytest.fixture(scope="module")
def by_n(sources):
    """The run with ``smartMovingStd`` in place of ``movingStd``, as ``tests/test_bollinger.py``
    builds it, so the figure's own helper is checked against the patched run path."""
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(price_spread, "moving_std", smart_moving_std)
        return example_three_two(sources[1])


@pytest.fixture(scope="module")
def out(tmp_path_factory: pytest.TempPathFactory):
    return tmp_path_factory.mktemp("bollinger_figure") / BOLLINGER_FIGURE


@pytest.fixture(scope="module")
def figure(out, sources):
    return make_bollinger_figure(out=out, sources=sources)


@pytest.fixture(scope="module")
def drawdown_out(tmp_path_factory: pytest.TempPathFactory):
    return tmp_path_factory.mktemp("bollinger_drawdown") / DRAWDOWN_FIGURE


@pytest.fixture(scope="module")
def drawdown(drawdown_out, sources):
    return make_drawdown_figure(out=drawdown_out, sources=sources)


@pytest.fixture(scope="module")
def axes(figure):
    z, units, returns = figure.axes
    return {"zscore": z, "units": units, "returns": returns}


def _by_gid(artists) -> dict:
    return {a.get_gid(): a for a in artists if a.get_gid()}


def _day(x) -> str:
    """A drawn date as ``YYYY-MM-DD``, whether matplotlib kept it as a Timestamp or not."""
    return str(pd.Timestamp(x).date())


def _title(ax) -> str:
    return ax.get_title(loc="left")


class TestThePanels:
    def test_there_are_three_in_the_order_the_post_reads_them(self, figure, axes) -> None:
        assert len(figure.axes) == 3
        assert _title(axes["zscore"]).startswith("The 20-day z-score of the price spread")
        assert _title(axes["units"]).startswith("The units held")
        assert _title(axes["returns"]).startswith("Figure 3.3: the band's compounded return")

    def test_they_share_the_date_axis_over_the_1480_traded_days(self, axes, result) -> None:
        days = result.bollinger.signal.days
        assert len(days) == 1480, SPEC
        limits = {ax.get_xlim() for ax in axes.values()}
        assert limits == {(date2num(days[0]), date2num(days[-1]))}, SPEC
        shared = axes["zscore"].get_shared_x_axes()
        assert shared.joined(axes["zscore"], axes["units"])
        assert shared.joined(axes["zscore"], axes["returns"])

    def test_the_date_ticks_read_as_years(self, axes) -> None:
        axis = axes["returns"].xaxis
        assert isinstance(axis.get_major_locator(), YearLocator)
        assert isinstance(axis.get_major_formatter(), DateFormatter)
        assert axis.get_major_formatter().fmt == "%Y"

    def test_a_tick_falls_on_every_year_from_2006_to_2012(self, axes) -> None:
        """The window runs from 2006-05-24 to 2012-04-09, so a tick every second year
        would still read as years and only counting them tells the two apart."""
        ticks = axes["returns"].xaxis.get_major_locator()()
        assert [num2date(t).year for t in ticks] == list(range(2006, 2013)), SPEC

    def test_the_title_states_the_finding(self, figure) -> None:
        assert figure._suptitle.get_text() == (
            "The band enters at ±1, exits at 0, and ends above the linear rule"
        )

    def test_the_finding_the_title_states_holds(self, result) -> None:
        """The thresholds are the rule's, and the band's last cumulative return is the
        higher of the two."""
        assert (bollinger.ENTRY_ZSCORE, bollinger.EXIT_ZSCORE) == (1, 0)
        assert cumulative_return(result.bollinger)[-1] > cumulative_return(result.linear)[-1]

    def test_the_note_names_the_file_the_window_the_hindsight_and_the_label(self, figure) -> None:
        assert [t.get_text() for t in figure.texts if t is not figure._suptitle] == [
            "Exploratory. Example 3.2 of Algorithmic Trading, 2006-05-24 to 2012-04-09, the 1,480 "
            "days left "
            "once the first 20 are dropped.\nPrices from inputData_ETF.mat, saved 2012-04-10. "
            "Chan's 20-day lookback was chosen with hindsight, so every figure is in-sample."
        ], SPEC

    def test_the_note_names_every_saved_date(self, tmp_path, sources) -> None:
        """Both legs were saved 2012-04-10, so the drawn note cannot tell a note that
        names every leg's date from one that names only the first. Moving GLD's date a
        day later can, and putting it first also checks that the dates read in order."""
        members, closes = sources
        assert [m.symbol for m in members] == ["GLD", "USO"]
        moved = [replace(members[0], saved_date="2012-04-11"), *members[1:]]
        drawn = make_bollinger_figure(out=tmp_path / BOLLINGER_FIGURE, sources=(moved, closes))
        [note] = [t.get_text() for t in drawn.texts if t is not drawn._suptitle]
        assert "Prices from inputData_ETF.mat, saved 2012-04-10, 2012-04-11. " in note

    def test_no_label_is_parsed_as_math(self, figure) -> None:
        for ax in figure.axes:
            for text in [*ax.texts, ax.title, ax._left_title]:
                assert text.get_parse_math() is False
        for text in figure.texts:
            assert text.get_parse_math() is False


class TestTheZScore:
    def test_the_line_is_the_z_score_the_band_traded_on(self, axes, result) -> None:
        line = _by_gid(axes["zscore"].lines)["zscore"]
        assert list(line.get_xdata()) == list(result.bollinger.signal.days), SPEC
        np.testing.assert_array_equal(line.get_ydata(), result.zscore)

    def test_the_band_lines_sit_at_minus_1_0_and_1(self, axes) -> None:
        lines = _by_gid(axes["zscore"].lines)
        levels = {
            gid: list(lines[gid].get_ydata()) for gid in ("long-entry", "exit", "short-entry")
        }
        assert levels == {"long-entry": [-1, -1], "exit": [0, 0], "short-entry": [1, 1]}

    def test_the_entries_are_dashed_and_the_exit_is_solid(self, axes) -> None:
        lines = _by_gid(axes["zscore"].lines)
        styles = {gid: lines[gid].get_linestyle() for gid in ("long-entry", "exit", "short-entry")}
        assert styles == {"long-entry": "--", "exit": "-", "short-entry": "--"}

    def test_the_axis_holds_every_z_score(self, axes, result) -> None:
        bottom, top = axes["zscore"].get_ylim()
        assert bottom < np.nanmin(result.zscore) and np.nanmax(result.zscore) < top
        assert bottom == -top

    def test_the_entry_lines_are_red(self, axes) -> None:
        """The post's alt text calls the lines at −1 and 1 dashed red."""
        lines = _by_gid(axes["zscore"].lines)
        assert [gid for _, gid, _ in BANDS] == ["long-entry", "exit", "short-entry"]
        for gid in ("long-entry", "short-entry"):
            assert same_color(lines[gid].get_color(), LOST), gid
        assert not same_color(lines["exit"].get_color(), LOST)

    def test_the_heading_names_the_rule(self, axes) -> None:
        assert _title(axes["zscore"]) == (
            "The 20-day z-score of the price spread USO − h·GLD.\n"
            "A long enters below −1 and a short above 1, and each exits when the z-score "
            "crosses 0."
        )


class TestTheUnits:
    def test_the_line_is_the_units_held(self, axes, result) -> None:
        line = _by_gid(axes["units"].lines)["units"]
        assert list(line.get_xdata()) == list(result.bollinger.signal.days), SPEC
        np.testing.assert_array_equal(line.get_ydata(), result.bollinger.units)

    def test_the_units_take_only_minus_1_0_and_1(self, axes) -> None:
        line = _by_gid(axes["units"].lines)["units"]
        assert set(np.unique(line.get_ydata()).tolist()) == {-1.0, 0.0, 1.0}, SPEC

    def test_each_day_holds_until_the_next_change(self, axes) -> None:
        """A unit is held from one close to the next, so the line steps rather than slopes."""
        assert _by_gid(axes["units"].lines)["units"].get_drawstyle() == "steps-post"

    def test_the_ticks_name_each_position(self, axes) -> None:
        ticks = axes["units"].get_yticks()
        labels = [t.get_text() for t in axes["units"].get_yticklabels()]
        assert list(ticks) == [-1, 0, 1]
        assert labels == ["short −1", "flat 0", "long 1"]

    def test_the_heading_counts_the_days_and_the_changes(self, axes) -> None:
        assert _title(axes["units"]) == (
            "The units held: short on 547 days, flat on 334 and long on 599.\n"
            "They change on 162 days, where the linear rule's change on 1,460."
        ), SPEC


class TestTheReturns:
    def test_there_is_one_line_per_run(self, axes) -> None:
        assert [gid for gid, *_ in RUNS] == ["bollinger", "linear", "by_n"]
        assert set(_by_gid(axes["returns"].lines)) >= {"bollinger", "linear", "by_n", "zero"}

    def test_each_line_is_its_runs_cumulative_return(self, axes, result, by_n) -> None:
        lines = _by_gid(axes["returns"].lines)
        for gid, run in (
            ("bollinger", result.bollinger),
            ("linear", result.linear),
            ("by_n", by_n.bollinger),
        ):
            expected = np.cumprod(1 + run.daily) - 1
            assert list(lines[gid].get_xdata()) == list(run.signal.days), gid
            np.testing.assert_array_equal(lines[gid].get_ydata(), expected, err_msg=gid)
            np.testing.assert_array_equal(cumulative_return(run), expected)

    def test_each_line_ends_where_its_apr_says(self, axes, result, by_n) -> None:
        """The last value is the APR carried back over 1,480 of 252 days."""
        lines = _by_gid(axes["returns"].lines)
        for gid, run in (
            ("bollinger", result.bollinger),
            ("linear", result.linear),
            ("by_n", by_n.bollinger),
        ):
            last = lines[gid].get_ydata()[-1]
            assert last == pytest.approx((1 + run.apr) ** (1480 / 252) - 1, abs=1e-9), SPEC

    def test_the_diagnostic_is_the_band_with_the_deviation_divided_by_n(self, result, by_n) -> None:
        diagnostic = divided_by_n(result.bollinger.signal)
        np.testing.assert_array_equal(diagnostic.units, by_n.bollinger.units)
        np.testing.assert_array_equal(diagnostic.daily, by_n.bollinger.daily)

    def test_the_diagnostic_z_score_is_the_patched_runs(self, result, by_n) -> None:
        """``zscore_divided_by_n`` is the z-score the patched run trades on, and
        the post's second whiteboard sketch draws it."""
        np.testing.assert_array_equal(
            zscore_divided_by_n(result.bollinger.signal), by_n.zscore, err_msg=SPEC
        )

    def test_the_diagnostic_trades_on_the_helpers_z_score(self, monkeypatch, result) -> None:
        """``divided_by_n`` reads its z-score from ``zscore_divided_by_n`` rather
        than computing a second copy, so the figure's dashed line and the sketch
        cannot drift apart. A z-score of 2 on every day holds a short throughout."""
        signal = result.bollinger.signal
        monkeypatch.setattr(
            figures, "zscore_divided_by_n", lambda s, lookback=20: np.full(len(s.value), 2.0)
        )
        assert set(divided_by_n(signal).units.tolist()) == {-1.0}

    def test_the_diagnostic_compares_a_z_score_on_a_band_as_the_band_does(
        self, monkeypatch, result
    ) -> None:
        """``divided_by_n`` repeats ``bollinger_band``'s four comparisons rather than
        calling it, so the two can drift apart on a z-score sitting exactly on −1, 0 or 1.
        No z-score in the committed data sits on one, so the data cannot catch that drift.
        This test rounds the band's z-scores to whole numbers, hands both functions those
        same values through a spread equal to them, and asserts they hold the same units."""
        z = np.round(result.zscore)
        on_a_band = np.isin(z, (-1.0, 0.0, 1.0))
        assert on_a_band.sum() > 1000, SPEC
        signal = replace(result.bollinger.signal, value=z)
        monkeypatch.setattr(figures, "moving_avg", lambda v, n: np.zeros_like(v))
        monkeypatch.setattr(figures, "smart_moving_std", lambda v, n: np.ones_like(v))
        monkeypatch.setattr(bollinger, "zscore", lambda v, n: v)
        expected, traded_on = bollinger_band(signal)
        np.testing.assert_array_equal(traded_on, z)
        assert set(np.unique(expected.units).tolist()) == {-1.0, 0.0, 1.0}
        np.testing.assert_array_equal(divided_by_n(signal).units, expected.units)

    def test_only_the_diagnostic_is_dashed(self, axes) -> None:
        lines = _by_gid(axes["returns"].lines)
        styles = {gid: lines[gid].get_linestyle() for gid, *_ in RUNS}
        assert styles == {"bollinger": "-", "linear": "-", "by_n": "--"}

    def test_the_band_and_its_diagnostic_are_green_and_the_linear_rule_brown(self, axes) -> None:
        """The post's alt text names these colours, so a redraw that changed one would
        leave the alt text describing a different figure."""
        lines = _by_gid(axes["returns"].lines)
        assert same_color(lines["bollinger"].get_color(), GOOD)
        assert same_color(lines["by_n"].get_color(), GOOD)
        assert same_color(lines["linear"].get_color(), ACCENT)
        assert not same_color(GOOD, ACCENT)

    def test_the_legend_sets_each_runs_two_figures(self, axes) -> None:
        legend = [t.get_text() for t in axes["returns"].get_legend().get_texts()]
        assert legend == [
            "the band, bollinger.m: APR 0.178249, Sharpe ratio 0.964673",
            "the linear rule, Example 3.1: APR 0.108335, Sharpe ratio 0.589651",
            "the band, deviation divided by n, a diagnostic: APR 0.183306, Sharpe ratio 0.984872",
        ], SPEC

    def test_the_legend_label_reads_the_run_it_is_given(self, result) -> None:
        assert legend_label(result.linear, "x") == "x: APR 0.108335, Sharpe ratio 0.589651"

    def test_the_heading_and_axis_read_as_compounded_percent(self, axes) -> None:
        returns = axes["returns"]
        assert _title(returns) == (
            "Figure 3.3: the band's compounded return, beside the linear rule's on the same "
            "spread.\nUnlevered and before costs. The dashed line is a diagnostic, not Chan's run."
        )
        assert returns.yaxis.get_major_formatter()(0.5) == "50%"
        assert returns.get_ylabel() == "cumulative return, compounded"

    def test_a_line_marks_zero(self, axes) -> None:
        assert list(_by_gid(axes["returns"].lines)["zero"].get_ydata()) == [0, 0]

    def test_the_legend_sits_above_every_line(self, axes) -> None:
        """The top leaves 40 percent of the lines' range clear for the legend, and the
        bottom clears the lowest line."""
        lines = _by_gid(axes["returns"].lines)
        ys = [lines[gid].get_ydata() for gid, *_ in RUNS]
        low, high = min(y.min() for y in ys), max(y.max() for y in ys)
        bottom, top = axes["returns"].get_ylim()
        assert top == pytest.approx(high + 0.4 * (high - low))
        assert bottom == pytest.approx(low - 0.08 * (high - low))


class TestTheReadPath:
    def test_drawing_with_no_sources_reads_the_runs_path(self, monkeypatch, tmp_path, sources):
        asked = []

        def read():
            asked.append(True)
            return sources

        monkeypatch.setattr(figures, "read_sources", read)
        drawn = make_bollinger_figure(out=tmp_path / BOLLINGER_FIGURE)
        assert asked == [True]
        line = _by_gid(drawn.axes[0].lines)["zscore"]
        np.testing.assert_array_equal(line.get_ydata(), example_three_two(sources[1]).zscore)

    def test_sources_handed_in_are_the_sources_drawn(self, tmp_path, sources, result) -> None:
        """USO raised by 10 dollars, so a figure that ignored the argument and read the file
        would fail. Doubling USO would not do, because it doubles the spread and both legs'
        dollars, and the z-score and the return each cancel that."""
        members, closes = sources
        shifted = closes.assign(USO=closes["USO"] + 10)
        drawn = make_bollinger_figure(out=tmp_path / BOLLINGER_FIGURE, sources=(members, shifted))
        line = _by_gid(drawn.axes[2].lines)["bollinger"]
        expected = cumulative_return(example_three_two(shifted).bollinger)
        np.testing.assert_array_equal(line.get_ydata(), expected)
        assert not np.array_equal(expected, cumulative_return(result.bollinger))

    def test_the_guard_runs_on_the_default_path(self, monkeypatch, tmp_path) -> None:
        """The figure reads through ``read_sources``, so a flagged day stops it too."""

        def refuse(legs, *, start, end):
            raise WindowCrossesScaleBreak("inputdata_etf/uso.csv changes scale on 2009-01-02")

        monkeypatch.setattr(price_spread, "refuse_window_crossing_a_break", refuse)
        with pytest.raises(WindowCrossesScaleBreak, match="uso.csv changes scale"):
            make_bollinger_figure(out=tmp_path / BOLLINGER_FIGURE)

    def test_a_missing_vintage_reaches_the_operator_as_one_line(
        self, monkeypatch, tmp_path
    ) -> None:
        monkeypatch.setattr(paths, "DATA_DIR", tmp_path)
        with pytest.raises(SystemExit) as stopped:
            main()
        assert "inputData_ETF.mat" in str(stopped.value)
        assert "\n" not in str(stopped.value)

    @pytest.mark.parametrize(
        "refusal",
        [
            VintageUnavailable("no committed vintage is lifted from inputData_ETF.mat"),
            WindowCrossesScaleBreak("inputdata_etf/gld.csv changes scale on 2008-01-02"),
        ],
    )
    def test_a_refusal_reaches_the_operator_as_one_line(self, monkeypatch, refusal) -> None:
        def refuse(*_a, **_k):
            raise refusal

        monkeypatch.setattr(figures, "make_bollinger_figure", refuse)
        with pytest.raises(SystemExit) as stopped:
            main()
        assert str(stopped.value) == str(refusal)

    def test_any_other_error_keeps_its_traceback(self, monkeypatch) -> None:
        def broken(*_a, **_k):
            raise KeyError("Close")

        monkeypatch.setattr(figures, "make_bollinger_figure", broken)
        with pytest.raises(KeyError, match="Close"):
            main()

    def test_the_command_draws_both_charts_from_one_read(
        self, monkeypatch, capsys, sources
    ) -> None:
        """Each maker gets the one read and no path, so each writes its committed file."""
        reads, drawn = [], []

        def read():
            reads.append(True)
            return sources

        monkeypatch.setattr(figures, "read_sources", read)
        for name in ("make_bollinger_figure", "make_drawdown_figure"):
            monkeypatch.setattr(figures, name, lambda name=name, **kw: drawn.append((name, kw)))
        main()
        assert reads == [True]
        assert drawn == [
            ("make_bollinger_figure", {"sources": sources}),
            ("make_drawdown_figure", {"sources": sources}),
        ]
        out = capsys.readouterr().out
        assert out == (
            f"wrote {FIGURES_DIR / BOLLINGER_FIGURE}\nwrote {FIGURES_DIR / DRAWDOWN_FIGURE}\n"
        )

    def test_drawing_writes_the_file_it_is_given(self, figure, out) -> None:
        assert out.is_file() and out.stat().st_size > 0


def test_the_committed_figures_exist() -> None:
    for name in (BOLLINGER_FIGURE, DRAWDOWN_FIGURE):
        assert (FIGURES_DIR / name).is_file()


class TestUnderwater:
    def test_a_worked_case(self) -> None:
        """Rows 1 and 2 set highs, rows 3 to 5 sit below row 2's, and row 6 sets a new
        one. Row 5 sits lower than row 3, so it is the trough. Row 0's drawdown is 0
        whatever it returned, which is the first of Chan's two quirks."""
        run_ = type("R", (), {"daily": np.array([0.3, 0.1, 0.1, -0.2, 0.1, -0.1, 0.5])})()
        found = underwater(run_)
        np.testing.assert_array_equal(
            found.drawdown, drawdown_path(np.cumprod(1 + run_.daily) - 1)[1]
        )
        assert found.drawdown[[0, 1, 2, 6]].tolist() == [0, 0, 0, 0]
        assert (found.first, found.last, found.trough) == (3, 5, 5)
        assert found.drawdown[5] < found.drawdown[3] < 0

    def test_a_tie_keeps_the_earlier_spell(self) -> None:
        """Rows 2 and 3 and rows 5 and 6 are two spells of two rows each below a high,
        and ``argmax`` finds the first."""
        run_ = type("R", (), {"daily": np.array([0.1, 0.1, -0.1, -0.1, 0.5, -0.1, -0.1, 0.5])})()
        found = underwater(run_)
        assert (found.first, found.last) == (2, 3)
        assert (found.drawdown[5:7] < 0).all() and found.drawdown[7] == 0

    def test_the_spell_is_the_one_calculate_max_dd_counts(self, result) -> None:
        for rule in ("bollinger", "linear"):
            run_ = getattr(result, rule)
            found = underwater(run_)
            _, rows = calculate_max_dd(cumulative_return(run_))
            assert found.last - found.first + 1 == rows
            assert found.drawdown[found.first - 1] == 0
            assert (found.drawdown[found.first : found.last + 1] < 0).all()

    def test_it_is_frozen(self, result) -> None:
        found = underwater(result.bollinger)
        assert isinstance(found, Underwater)
        with pytest.raises(AttributeError):
            found.first = 0  # type: ignore[misc]


@pytest.fixture(scope="module")
def drawn(drawdown):
    (ax,) = drawdown.axes
    return ax


class TestTheDrawdownChart:
    """What the second chart draws, read from its artists."""

    @pytest.mark.parametrize(
        ("rule", "trough", "first", "last", "rows"),
        [
            ("bollinger", "2009-05-21", "2008-12-08", "2009-12-07", 252),
            ("linear", "2009-01-06", "2008-12-08", "2011-06-22", 640),
        ],
    )
    def test_each_rule_draws_its_drawdown_trough_and_longest_spell(
        self, drawn, result, rule, trough, first, last, rows
    ) -> None:
        run_ = getattr(result, rule)
        days = run_.signal.days
        artists = _by_gid(drawn.lines)
        _, expected, _ = drawdown_path(cumulative_return(run_))
        np.testing.assert_array_equal(artists[rule].get_ydata(), expected)
        assert list(artists[rule].get_xdata()) == list(days)
        [dot_x], [dot_y] = artists[f"{rule}-trough"].get_data()
        assert dot_y == expected.min()
        assert _day(dot_x) == trough, SPEC
        bar = artists[f"{rule}-spell"]
        assert [_day(x) for x in bar.get_xdata()] == [first, last], SPEC
        assert (
            int(np.searchsorted(days, bar.get_xdata()[1]))
            - int(np.searchsorted(days, bar.get_xdata()[0]))
            + 1
            == rows
        ), SPEC
        labels = _by_gid(drawn.texts)
        assert labels[f"{rule}-trough-label"].get_text() == f"trough {trough}", SPEC
        name = {"bollinger": "the band", "linear": "the linear rule"}[rule]
        spell_label = labels[f"{rule}-spell-label"]
        assert spell_label.get_text().strip() == f"{name}'s longest spell below a high"
        assert spell_label.get_ha() == "right"
        assert _day(spell_label.get_position()[0]) == "2008-12-05", SPEC

    def test_the_band_is_green_and_the_linear_rule_brown(self, drawn) -> None:
        """The post's alt text and caption name these colours."""
        artists = {**_by_gid(drawn.lines), **_by_gid(drawn.texts)}
        for rule, colour in (("bollinger", GOOD), ("linear", ACCENT)):
            for suffix in ("", "-trough", "-spell", "-trough-label", "-spell-label"):
                assert same_color(artists[rule + suffix].get_color(), colour), rule + suffix

    def test_each_trough_is_a_visible_dot(self, drawn) -> None:
        artists = _by_gid(drawn.lines)
        for rule, *_ in RULES:
            dot = artists[f"{rule}-trough"]
            assert dot.get_marker() == "o" and dot.get_markersize() > 0
            assert dot.get_linestyle() == "None"

    def test_the_ticks_stop_above_the_bars(self, drawn) -> None:
        """No tick or gridline reaches the bars, so they do not read as drawdown levels."""
        artists = _by_gid(drawn.lines)
        heights = [artists[f"{rule}-spell"].get_ydata()[0] for rule, *_ in RULES]
        ticks = drawn.get_yticks()
        assert list(ticks) == [0.0, -0.1, -0.2, -0.3]
        assert max(heights) < min(ticks)

    def test_the_bars_sit_below_every_line_and_inside_the_axis(self, drawn) -> None:
        artists = _by_gid(drawn.lines)
        lowest = min(artists[rule].get_ydata().min() for rule, *_ in RULES)
        heights = [artists[f"{rule}-spell"].get_ydata()[0] for rule, *_ in RULES]
        bottom, top = drawn.get_ylim()
        assert bottom < min(heights) and max(heights) < lowest < 0 < top
        assert heights[0] > heights[1]

    def test_a_line_marks_zero(self, drawn) -> None:
        assert list(_by_gid(drawn.lines)["zero"].get_ydata()) == [0, 0]

    def test_the_legend_names_the_two_rules(self, drawn) -> None:
        assert [t.get_text() for t in drawn.get_legend().get_texts()] == [
            "the band",
            "the linear rule",
        ]

    def test_the_heading_and_axis_read_as_percent_below_a_high(self, drawn) -> None:
        assert _title(drawn) == (
            "How far each rule's compounded return sits below its highest value so far.\n"
            "Unlevered and before costs. A bar marks each rule's longest spell below a high."
        )
        assert drawn.yaxis.get_major_formatter()(-0.3) == "−30%"
        assert drawn.get_ylabel() == "change from the highest value so far"

    def test_the_axis_runs_over_the_1480_days_in_years(self, drawn, result) -> None:
        days = result.bollinger.signal.days
        assert drawn.get_xlim() == (date2num(days[0]), date2num(days[-1]))
        assert isinstance(drawn.xaxis.get_major_formatter(), DateFormatter)
        ticks = drawn.xaxis.get_major_locator()()
        assert [num2date(t).year for t in ticks] == list(range(2006, 2013)), SPEC

    def test_the_title_states_the_finding(self, drawdown) -> None:
        assert drawdown._suptitle.get_text() == (
            "The band falls less far than the linear rule and recovers sooner"
        )

    def test_the_finding_the_title_states_holds(self, result) -> None:
        """Less far is a shallower deepest drawdown, and sooner is a shorter longest spell."""
        band, linear = underwater(result.bollinger), underwater(result.linear)
        assert band.drawdown.min() > linear.drawdown.min()
        assert band.last - band.first < linear.last - linear.first

    def test_the_note_is_the_first_charts(self, drawdown, figure) -> None:
        assert [t.get_text() for t in drawdown.texts if t is not drawdown._suptitle] == [
            t.get_text() for t in figure.texts if t is not figure._suptitle
        ]

    def test_no_label_is_parsed_as_math(self, drawdown) -> None:
        for ax in drawdown.axes:
            for text in [*ax.texts, ax.title, ax._left_title]:
                assert text.get_parse_math() is False
        for text in drawdown.texts:
            assert text.get_parse_math() is False

    def test_sources_handed_in_are_the_sources_drawn(self, tmp_path, sources, result) -> None:
        """USO raised by 10 dollars, as for the first chart."""
        members, closes = sources
        shifted = closes.assign(USO=closes["USO"] + 10)
        moved = make_drawdown_figure(out=tmp_path / DRAWDOWN_FIGURE, sources=(members, shifted))
        line = _by_gid(moved.axes[0].lines)["bollinger"]
        expected = underwater(example_three_two(shifted).bollinger).drawdown
        np.testing.assert_array_equal(line.get_ydata(), expected)
        assert not np.array_equal(expected, underwater(result.bollinger).drawdown)

    def test_drawing_with_no_sources_reads_the_runs_path(
        self, monkeypatch, tmp_path, sources
    ) -> None:
        asked = []

        def read():
            asked.append(True)
            return sources

        monkeypatch.setattr(figures, "read_sources", read)
        make_drawdown_figure(out=tmp_path / DRAWDOWN_FIGURE)
        assert asked == [True]

    def test_drawing_writes_the_file_it_is_given(self, drawdown, drawdown_out) -> None:
        assert drawdown_out.is_file() and drawdown_out.stat().st_size > 0


def _drawdown_embed() -> tuple[str, str]:
    """The drawdown chart's alt text and the caption under it, from the post."""
    post = paths.REPO_ROOT / "blog" / "bollinger-band-lessons.md"
    paragraphs = [p for p in post.read_text(encoding="utf-8").split("\n\n") if p.strip()]
    (index,) = [k for k, p in enumerate(paragraphs) if p.endswith(f"/{DRAWDOWN_FIGURE})")]
    return paragraphs[index][2 : paragraphs[index].index("](")], paragraphs[index + 1]


class TestTheDrawdownChartsWords:
    """The alt text and the caption say what the chart draws, read from the chart."""

    def test_the_alt_text_quotes_the_title_and_every_label(self, drawdown, drawn) -> None:
        alt, _ = _drawdown_embed()
        labels = _by_gid(drawn.texts)
        quoted = [drawdown._suptitle.get_text()] + [
            labels[f"{rule}-{kind}-label"].get_text().strip()
            for rule, kind in (
                ("linear", "trough"),
                ("bollinger", "trough"),
                ("bollinger", "spell"),
                ("linear", "spell"),
            )
        ]
        found = [alt.index(f"“{q}”") for q in quoted]
        assert found[1:] == sorted(found[1:])

    def test_the_alt_text_gives_each_colour_and_depth(self, result) -> None:
        alt, _ = _drawdown_embed()
        assert "The band is a green line and the linear rule a brown line." in alt
        band, linear = underwater(result.bollinger), underwater(result.linear)
        assert (
            f"The brown line’s lowest point, near −{-100 * linear.drawdown.min():.0f} percent"
            in alt
        )
        assert f"the green line’s, near −{-100 * band.drawdown.min():.0f} percent" in alt
        assert "Its axis is marked from 0 down to −30 percent." in alt

    def test_the_words_on_when_each_line_regains_its_high_hold(self, result) -> None:
        alt, caption = _drawdown_embed()
        days = result.bollinger.signal.days
        band, linear = underwater(result.bollinger), underwater(result.linear)
        assert (days[band.last + 1].year, days[band.last + 1].month) == (2009, 12)
        assert (days[linear.last + 1].year, days[linear.last + 1].month) == (2011, 6)
        assert "The green line climbs back to 0 near the end of 2009." in alt
        assert "reaches it in the middle of 2011." in alt
        nearest = linear.first + int(np.argmax(linear.drawdown[linear.first : linear.last + 1]))
        assert str(days[nearest].date()) == "2010-05-21", SPEC
        assert f"{-100 * linear.drawdown[nearest]:.2f}" == "0.48", SPEC
        assert "The brown line comes close to 0 in May 2010 without reaching it" in alt
        assert (
            f"The brown line nearly touches 0 on {days[nearest].date()}, but it stays "
            f"{-100 * linear.drawdown[nearest]:.2f} percent below its high until "
            f"{days[linear.last + 1].date()}.*"
        ) in caption

    def test_the_caption_s_more_than_twice_as_long_holds(self, result) -> None:
        _, caption = _drawdown_embed()
        band, linear = underwater(result.bollinger), underwater(result.linear)
        assert linear.last - linear.first + 1 > 2 * (band.last - band.first + 1)
        assert "the brown one runs more than twice as long." in caption


class TestThePostPlacesTheDrawdownChart:
    def test_it_follows_lesson_2s_drawdown_paragraph_with_a_caption(self) -> None:
        post = paths.REPO_ROOT / "blog" / "bollinger-band-lessons.md"
        paragraphs = [p for p in post.read_text(encoding="utf-8").split("\n\n") if p.strip()]
        (index,) = [
            k
            for k, p in enumerate(paragraphs)
            if p.startswith("Both spells start the day after the same high")
        ]
        assert paragraphs[index + 1] == "The chart below draws both rules’ drawdowns on every day."
        assert paragraphs[index + 2].endswith(f"](../docs/figures/{DRAWDOWN_FIGURE})")
        assert paragraphs[index + 2].startswith("![A chart on a date axis")
        caption = paragraphs[index + 3]
        assert caption.startswith("*Each rule’s drawdown") and caption.endswith("*")
        assert paragraphs[index + 4].startswith("## Lesson 3")
