"""The pins for the Bollinger band's one test on later years, which ran in a sibling repository.

``blog/bollinger-band-lessons.md`` quotes the test, and :mod:`chan.bollinger_later` copies the
figures it quotes. Nothing here can derive them, because the saved run is private and the rules
allowed one load of the prices. So this file does three things.

1. It pins each run's copied figures in full, and the others as written, with their source beside
   them, so a changed digit in the module fails here. Nothing here can check
   :data:`chan.bollinger_later.SOURCE_COMMIT` or the price files' hashes.
2. It reads the post and checks each figure it quotes against the module.
3. It checks what the chart draws and what its alt text says.

- **Source.** ``research/chan_bollinger/figures.json`` for the earlier run and
  ``research/chan_bollinger/later_figures.json`` for the later one, in l3a0/ithildin-runtime at
  the commit :data:`chan.bollinger_later.SOURCE_COMMIT` names.
- **Vintage.** Chan's ``inputData_ETF.mat``, saved 2012-04-10, for the earlier run. For the later
  one, Yahoo Finance's daily closes of GLD and USO from 2012-04-10 to 2026-09-03, in the two
  files downloaded on 2026-11-22 that :mod:`chan.bollinger_later` names, which stay private.
- **Specification.** Chan's thresholds and 20-day lookback, one fixed dollar size, the platform's
  assumed trading costs, and the Sharpe ratio of the daily result times √252.

Exploratory and in-sample: 23 earlier reads of the later years were on record, so the test can
count against the band and never support it.
"""

from __future__ import annotations

import re
from dataclasses import replace

import numpy as np
import pytest
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.colors import same_color

from chan import bollinger_later as module
from chan.bollinger import ENTRY_ZSCORE, EXIT_ZSCORE
from chan.bollinger_kelly import kelly_size as kelly_of_returns
from chan.bollinger_later import (
    BAR,
    DECISION_READS,
    DECISIONS,
    DECISIONS_MADE,
    DECISIONS_NEEDED,
    DECISIONS_SHRUNK,
    EARLIER,
    EARLIER_READS,
    EARLIER_SESSIONS,
    FIRST_DECISION,
    FIRST_PRICE,
    GAP_TOO_LOW,
    LAST_DECISION,
    LATER,
    LATER_A_YEAR_RANGE,
    LATER_FIGURE,
    LEVEL,
    PASSES_WITH_HALF,
    PASSES_WITH_THE_EDGE,
    REDRAWS,
    RETIRING_LIMIT,
    ROWS,
    SETTINGS_FROM_READS,
    SMALLEST_FOUND,
    SOURCE_COMMIT,
    THRESHOLDS,
    WINDOWS,
    PlatformRun,
    kelly_size,
    make_later_figure,
    signed,
)
from chan.paths import REPO_ROOT
from chan.price_spread import LOOKBACK
from chan.regime_figure import ACCENT, GOOD, LOST

SPEC = f"l3a0/ithildin-runtime at {SOURCE_COMMIT[:7]}, exploratory and in-sample"
TEXT = (REPO_ROOT / "blog" / "bollinger-band-lessons.md").read_text("utf-8")


def _percent(share: float, digits: int = 1) -> str:
    return f"{share * 100:.{digits}f}"


class TestTheCopiedFigures:
    def test_every_digit_of_both_runs(self) -> None:
        assert EARLIER == PlatformRun(
            sharpe=0.946282335837959,
            low=0.32774802007567033,
            high=1.5908270564924467,
            before_cost=0.9709443718455135,
            a_year=0.17948066535205118,
            cost_a_year=0.004691618351017561,
            deepest_fall=0.23046124709302662,
            positions=77,
            won=46,
            average_win=0.04354333955437711,
            average_loss=-0.031046228883127542,
            best_five=0.6441960673644341,
        ), SPEC
        assert LATER == PlatformRun(
            sharpe=0.07819415805868263,
            low=-0.43333255014315214,
            high=0.5829196307919642,
            before_cost=0.10577573366623291,
            a_year=0.014537419034028682,
            cost_a_year=0.005128131660789185,
            deepest_fall=0.5820948986746354,
            positions=191,
            won=92,
            average_win=0.04225489230380508,
            average_loss=-0.03719098120703755,
            best_five=4.8011307084238775,
        ), SPEC
        assert LATER_A_YEAR_RANGE == (-0.07814871296032457, 0.11243870155806915), SPEC
        assert WINDOWS == {15: -0.20091136127269515, 25: 0.07042675430283543}, SPEC
        assert THRESHOLDS == {
            "entry at 0.75": 0.9590584766291741,
            "entry at 1.25": 0.7832435942771815,
            "exit at -0.25": 1.0472408929549955,
            "exit at 0.25": 0.9302502103201963,
        }, SPEC

    def test_the_later_run(self) -> None:
        assert signed(LATER.sharpe) == "0.08", SPEC
        assert (signed(LATER.low), signed(LATER.high)) == ("−0.43", "0.58"), SPEC
        assert signed(LATER.before_cost) == "0.11", SPEC
        assert (_percent(LATER.a_year), _percent(LATER.cost_a_year)) == ("1.5", "0.5"), SPEC
        assert [_percent(x) for x in LATER_A_YEAR_RANGE] == ["-7.8", "11.2"], SPEC
        assert _percent(LATER.deepest_fall) == "58.2", SPEC
        assert (LATER.positions, LATER.won, f"{LATER.best_five:.1f}") == (191, 92, "4.8"), SPEC

    def test_the_earlier_run(self) -> None:
        assert signed(EARLIER.sharpe) == "0.95", SPEC
        assert (signed(EARLIER.low), signed(EARLIER.high)) == ("0.33", "1.59"), SPEC
        assert signed(EARLIER.before_cost) == "0.97", SPEC
        assert (_percent(EARLIER.a_year), _percent(EARLIER.cost_a_year)) == ("17.9", "0.5"), SPEC
        assert _percent(EARLIER.deepest_fall) == "23.0", SPEC
        assert (EARLIER.positions, EARLIER.won) == (77, 46), SPEC
        assert f"{EARLIER.best_five:.2f}" == "0.64", SPEC
        assert EARLIER_SESSIONS == 1461, SPEC

    def test_the_rules_and_the_reads(self) -> None:
        assert (BAR, LEVEL) == (0.4, 0.05), SPEC
        assert (FIRST_DECISION, LAST_DECISION) == ("2012-07-03", "2026-09-03"), SPEC
        assert (DECISIONS, DECISIONS_MADE, DECISIONS_NEEDED) == (3563, 3535, 3385), SPEC
        assert DECISIONS_SHRUNK == 2, SPEC
        assert (FIRST_PRICE, DECISION_READS, REDRAWS) == ("2012-04-10", 60, 10_000), SPEC
        assert (EARLIER_READS, SETTINGS_FROM_READS) == (23, 8), SPEC
        assert GAP_TOO_LOW == {"GLD": 2931, "USO": 1939}, SPEC
        assert (PASSES_WITH_THE_EDGE, PASSES_WITH_HALF) == (0.9855, 0.6026), SPEC
        assert (SMALLEST_FOUND, RETIRING_LIMIT) == (0.62, 0.45), SPEC

    def test_the_moved_settings(self) -> None:
        assert {k: signed(v) for k, v in WINDOWS.items()} == {15: "−0.20", 25: "0.07"}, SPEC
        assert {k: signed(v) for k, v in THRESHOLDS.items()} == {
            "entry at 0.75": "0.96",
            "entry at 1.25": "0.78",
            "exit at -0.25": "1.05",
            "exit at 0.25": "0.93",
        }, SPEC

    def test_the_outcome_is_a_fail(self) -> None:
        """The written rule: enough decisions made, and a ratio under the bar."""
        assert DECISIONS_MADE >= DECISIONS_NEEDED
        assert LATER.sharpe < BAR
        assert LATER.before_cost < BAR


class TestTheDayCountAndTheCosts:
    """What separates the platform's 0.95 from Chan's 0.96, worked out on Chan's file."""

    def test_the_last_1_461_days_of_chans_returns_give_the_platform_s_ratio_before_cost(
        self,
    ) -> None:
        """So neither the fixed dollar size nor a limit moves the ratio."""
        from chan.bollinger import example_three_two
        from chan.price_spread import read_sources

        daily = np.asarray(example_three_two(read_sources()[1]).bollinger.daily)
        later = daily[-EARLIER_SESSIONS:]
        ratio = np.sqrt(252) * later.mean() / later.std(ddof=1)
        assert ratio == pytest.approx(EARLIER.before_cost, abs=1e-8)
        assert signed(np.sqrt(252) * daily.mean() / daily.std(ddof=1)) == "0.96"
        assert (signed(EARLIER.before_cost), signed(EARLIER.sharpe)) == ("0.97", "0.95")
        assert (
            "The day count lifts it from 0.96 to 0.97, and the costs bring it down to 0.95."
        ) in TEXT


class TestTheKellySize:
    def test_two_published_figures_give_the_size_the_returns_give(self) -> None:
        """On the band's own daily returns the shortcut equals ``m / s²``."""
        from chan.bollinger import example_three_two
        from chan.price_spread import read_sources

        band = example_three_two(read_sources()[1]).bollinger
        size = kelly_of_returns(band.daily)
        run = replace(EARLIER, sharpe=band.sharpe, a_year=252 * size.mean)
        assert kelly_size(run) == pytest.approx(size.leverage, rel=1e-12)

    def test_the_later_size_is_about_0_4(self) -> None:
        assert f"{kelly_size(LATER):.2f}" == "0.42", SPEC
        assert f"{kelly_size(EARLIER):.2f}" == "4.99", SPEC


class TestThePostQuotesTheTest:
    """One copy of each result the post takes from the platform's two runs.

    README lists what the post says about how they ran that nothing here reads.
    """

    def test_the_opening(self) -> None:
        assert (
            f"Its Sharpe ratio after trading costs was {signed(LATER.sharpe)}, against a pass "
            f"mark of {BAR:.2f} written down before the test loaded those prices."
        ) in TEXT

    def test_the_rules(self) -> None:
        assert (
            f"a {LOOKBACK}-day hedge ratio, a {LOOKBACK}-day z-score, entries at ±{ENTRY_ZSCORE} "
            f"and exits at {EXIT_ZSCORE}."
        ) in TEXT
        assert (
            f"closes of GLD and USO from {FIRST_PRICE}, the day after Chan’s file ends, to "
            f"{LAST_DECISION}, and the test could load them once."
        ) in TEXT
        assert f"at the close, and reads {DECISION_READS} days of prices each time." in TEXT
        assert f"So the first of the {DECISIONS:,} decisions falls on {FIRST_DECISION}." in TEXT
        assert (
            f"The band had to reach a Sharpe ratio of {BAR:.2f}. A rule’s **edge** here"
        ) in TEXT
        assert (
            f"In simulations built from the 2006 to 2012 results, a rule with no edge reaches "
            f"{BAR:.2f} by luck {LEVEL * 100:.0f} percent of the time."
        ) in TEXT
        assert (
            f"A rule with an edge of {signed(EARLIER.sharpe)}, the platform’s own result on Chan’s "
            f"file, passes {PASSES_WITH_THE_EDGE * 100:.0f} percent of the time. A rule with half "
            f"that edge passes only {PASSES_WITH_HALF * 100:.0f} percent of the time."
        ) in TEXT

    def test_the_platform_s_backtest(self) -> None:
        assert f"got a Sharpe ratio of {signed(EARLIER.sharpe)} after costs." in TEXT
        assert (
            f"### The figure to compare with is {signed(EARLIER.sharpe)}, not Chan’s 0.96" in TEXT
        )
        assert _percent(EARLIER.cost_a_year) == _percent(LATER.cost_a_year) == "0.5"
        assert "they take about 0.5 percent of the position’s size a year." in TEXT
        assert "at about 0.5 percent of the position’s size a year." in TEXT
        assert (
            f"{DECISIONS - DECISIONS_MADE} of the {DECISIONS:,} decisions were not carried out "
            f"and {DECISIONS_SHRUNK} more were shrunk."
        ) in TEXT
        assert f"**It counts {EARLIER_SESSIONS:,} days rather than 1,480**" in TEXT

    def test_the_result(self) -> None:
        assert (
            f"The band’s Sharpe ratio on the later prices was {signed(LATER.sharpe)}, so it "
            "failed. Costs are not the reason, because the ratio before costs was "
            f"{signed(LATER.before_cost)}, still below {BAR:.2f}."
        ) in TEXT
        assert LATER.low < 0 and LATER.high < EARLIER.sharpe
        assert (
            f"The later range holds zero and leaves out the backtest’s {signed(EARLIER.sharpe)}."
        ) in TEXT
        assert LATER.low < 0 < LATER.high < EARLIER.sharpe
        assert (
            f"The later range holds zero and leaves out the backtest’s {signed(EARLIER.sharpe)}."
        ) in TEXT
        two = (EARLIER, LATER)
        rows = [
            ("Profit a year", [f"{_percent(r.a_year)}\\%" for r in two]),
            ("Deepest fall", [f"{_percent(r.deepest_fall)}\\%" for r in two]),
            ("Positions", [str(r.positions) for r in two]),
            ("Won", [str(r.won) for r in two]),
            ("Best five", [f"{_percent(r.best_five, 0)}\\%" for r in two]),
        ]
        header = " & \\text{2006 to 2012} & \\text{2012 to 2026} \\\\ \\hline"
        table = " \\\\\n".join(f"\\text{{{name}}} & {a} & {b}" for name, (a, b) in rows)
        assert f"{header}\n{table}\n\\end{{array}}" in TEXT

    def test_the_three_notes_under_the_table(self) -> None:
        now, before = (round(100 * run.won / run.positions) for run in (LATER, EARLIER))
        assert f"{now} percent of positions against {before}." in TEXT
        assert {round(100 * run.average_win) for run in (EARLIER, LATER)} == {4}
        assert "An average win stayed at about 4 percent of the position’s size" in TEXT
        assert (
            f"an average loss grew from {_percent(-EARLIER.average_loss)} to "
            f"{_percent(-LATER.average_loss)} percent."
        ) in TEXT
        years = [round(days / 252) for days in (DECISIONS, EARLIER_SESSIONS)]
        assert f"covers about {years[0]} years against {years[1]}," in TEXT
        assert LATER.deepest_fall > 2 * EARLIER.deepest_fall
        assert LATER.deepest_fall > RETIRING_LIMIT > EARLIER.deepest_fall
        assert "is more than twice the backtest’s." in TEXT
        assert (
            f"a fall of {RETIRING_LIMIT * 100:.0f} percent at closing prices, would have switched"
            in TEXT
        )
        assert LATER.best_five > 1
        assert (
            f"made {LATER.best_five:.1f} times the whole profit, so the other "
            f"{LATER.positions - 5} lost money between them."
        ) in TEXT

    def test_what_the_failure_says(self) -> None:
        assert round(10 * (1 - PASSES_WITH_HALF)) == 4
        assert "would fail this test about 4 times in 10" in TEXT
        assert "**It does not prove that the band has no edge.**" in TEXT
        assert LATER.low < EARLIER.sharpe / 2 < LATER.high
        assert f"the later range still holds half of {signed(EARLIER.sharpe)}." in TEXT
        assert (
            f"An edge has to be about {SMALLEST_FOUND} before the test finds it 4 times in 5."
            in TEXT
        )
        words = {8: "Eight"}
        assert (
            f"the platform had {EARLIER_READS} earlier uses of prices from those years on record. "
            f"{words[SETTINGS_FROM_READS]} of the band’s settings on the platform came from them"
        ) in TEXT
        assert f"One of the {EARLIER_READS} had worked out this pair’s 20-day z-scores" in TEXT
        assert (
            f"on {GAP_TOO_LOW['GLD']:,} of the {DECISIONS:,} days for GLD and on "
            f"{GAP_TOO_LOW['USO']:,} for USO"
        ) in TEXT

    def test_the_moved_settings(self) -> None:
        assert (
            f"both on 15 days rather than {LOOKBACK}, the Sharpe ratio after costs falls from "
            f"{signed(EARLIER.sharpe)} to {signed(WINDOWS[15])}. With both on 25 days, it falls "
            f"to {signed(WINDOWS[25])}."
        ) in TEXT
        assert WINDOWS[15] < 0
        assert "One run on Chan’s own file with a 15-day lookback lost money after costs." in TEXT
        assert "a lookback of 15 days turned the platform’s run into a loss" in TEXT
        assert "Moving either threshold by 0.25 changed it by less than 0.2." in TEXT
        assert max(abs(v - EARLIER.sharpe) for v in THRESHOLDS.values()) < 0.2
        assert (
            "while moving either threshold by 0.25 changed its Sharpe ratio by less than 0.2."
        ) in TEXT

    def test_the_kelly_section(self) -> None:
        low, high = LATER_A_YEAR_RANGE
        assert low < 0 < high
        assert (
            f"about {kelly_size(LATER):.1f} times the bankroll. The formula’s answer is also the "
            "square of the Sharpe ratio divided by the average yearly return. After costs those "
            f"are {signed(LATER.sharpe)} and {_percent(LATER.a_year)} percent of the position’s "
            f"size. The 90 percent range of that average runs from −{_percent(-low)} to "
            f"{_percent(high)} percent."
        ) in TEXT
        assert DECISIONS > 2 * EARLIER_SESSIONS
        assert "The later run is also more than twice as long, which by itself" in TEXT
        at_the_top = high / (LATER.a_year / LATER.sharpe) ** 2
        assert (
            f"It holds zero, where the Kelly size is zero too. Its top end, with daily swings of "
            f"the same size, would give about {at_the_top:.1f}."
        ) in TEXT
        assert (
            f"the deepest fall went from {_percent(EARLIER.deepest_fall)} percent of the "
            f"position’s size on these years to {_percent(LATER.deepest_fall)} percent on the "
            "later ones."
        ) in TEXT

    def test_the_habit(self) -> None:
        assert (
            f"Here it was a Sharpe ratio of {BAR:.2f}, the band scored {signed(LATER.sharpe)},"
            in TEXT
        )

    def test_the_post_calls_the_test_exploratory_and_never_a_holdout(self) -> None:
        section = TEXT.split("## The band on later prices", 1)[1].split("\n## ", 1)[0]
        assert "the result counts as exploratory and in-sample." in section
        assert (
            "so a failure can count against the band and a pass could not have counted" in section
        )
        assert not re.search(r"hold-?out|held[- ]out|out[- ]of[- ]sample", TEXT, re.IGNORECASE)


@pytest.fixture(scope="module")
def drawn(tmp_path_factory: pytest.TempPathFactory):
    out = tmp_path_factory.mktemp("bollinger_later") / LATER_FIGURE
    figure = make_later_figure(out=out)
    assert out.stat().st_size > 0
    return figure


def _by_gid(artists) -> dict:
    return {a.get_gid(): a for a in artists if a.get_gid()}


class TestTheChart:
    def test_each_row_draws_its_run_s_range_and_ratio(self, drawn) -> None:
        (ax,) = drawn.axes
        lines, texts = _by_gid(ax.lines), _by_gid(ax.texts)
        for gid, run, _, colour, height in ROWS:
            assert list(lines[gid].get_xdata()) == [run.low, run.high]
            assert set(lines[gid].get_ydata()) == {height}
            assert list(lines[f"{gid}-ratio"].get_xdata()) == [run.sharpe]
            assert list(lines[f"{gid}-ratio"].get_ydata()) == [height]
            assert same_color(lines[gid].get_color(), colour)
            for name, value in (("low", run.low), ("high", run.high), ("ratio", run.sharpe)):
                label = texts[f"{gid}-{name}-label"]
                assert (label.get_text(), label.xy) == (signed(value), (value, height))
            dot, line = lines[f"{gid}-ratio"], lines[gid]
            assert dot.get_marker() == "o" and dot.get_markersize() > 0
            assert same_color(dot.get_markerfacecolor(), colour)
            assert line.get_linewidth() > 0 and line.get_alpha() > 0
            for artist in (dot, *(texts[f"{gid}-{n}-label"] for n in ("low", "high", "ratio"))):
                assert same_color(artist.get_color(), colour)
        assert [row[1:4] for row in ROWS] == [
            (EARLIER, "2006 to 2012,\nChan's file", GOOD),
            (LATER, "2012 to 2026,\nthe one test", LOST),
        ]
        ticks = dict(
            zip(ax.get_yticks(), (t.get_text() for t in ax.get_yticklabels()), strict=True)
        )
        assert ticks == {row[4]: row[2] for row in ROWS}

    def test_every_mark_and_label_shows(self, drawn) -> None:
        """Hiding any one of them changes the picture, so none is drawn invisible."""
        (ax,) = drawn.axes
        canvas = FigureCanvasAgg(drawn)

        def picture() -> np.ndarray:
            canvas.draw()
            return np.asarray(canvas.buffer_rgba()).copy()

        whole = picture()
        for artist in (*_by_gid(ax.lines).values(), *_by_gid(ax.texts).values()):
            shown = artist.get_visible()
            artist.set_visible(False)
            changed = np.any(picture() != whole, axis=-1).sum()
            artist.set_visible(shown)
            assert changed > 50, artist.get_gid()

    def test_the_axis_reads_as_the_ratio_after_costs(self, drawn) -> None:
        (ax,) = drawn.axes
        assert ax.get_xlabel() == "Sharpe ratio after trading costs"
        assert ax.get_title(loc="left") == (
            "A dot is the run's ratio, and its line the 90 percent range."
        )
        names = [t.get_text().replace("−", "-") for t in ax.get_xticklabels()]
        assert [float(name) for name in names] == list(ax.get_xticks())

    def test_each_label_sits_beside_its_mark(self, drawn) -> None:
        (ax,) = drawn.axes
        drawn.canvas.draw()
        texts = {k: t.get_window_extent() for k, t in _by_gid(ax.texts).items()}
        for gid, run, _, _, height in ROWS:
            (low, y), (high, _), (dot, _) = ax.transData.transform(
                [(run.low, height), (run.high, height), (run.sharpe, height)]
            )
            assert 0 < low - texts[f"{gid}-low-label"].x1 < 30
            assert 0 < texts[f"{gid}-high-label"].x0 - high < 30
            assert texts[f"{gid}-low-label"].y0 < y < texts[f"{gid}-low-label"].y1
            assert texts[f"{gid}-high-label"].y0 < y < texts[f"{gid}-high-label"].y1
            ratio = texts[f"{gid}-ratio-label"]
            assert ratio.x0 < dot < ratio.x1 and 0 < ratio.y0 - y < 40
        (bar, _), (_, top) = ax.transData.transform([(BAR, 0), (BAR, 0.42)])
        label = texts["bar-label"]
        assert 0 < label.x0 - bar < 30 and label.y0 < top

    def test_the_bar_crosses_the_later_row_alone(self, drawn) -> None:
        (ax,) = drawn.axes
        bar = _by_gid(ax.lines)["bar"]
        assert set(bar.get_xdata()) == {BAR}
        low, high = bar.get_ydata()
        heights = {gid: height for gid, *_, height in ROWS}
        assert low < heights["later"] < high < heights["earlier"]
        assert bar.get_linestyle() == "--" and bar.get_linewidth() > 0
        label = _by_gid(ax.texts)["bar-label"]
        assert same_color(bar.get_color(), ACCENT) and same_color(label.get_color(), ACCENT)
        assert label.get_text() == f"the pass mark, {BAR:.2f}"
        zero = _by_gid(ax.lines)["zero"]
        assert set(zero.get_xdata()) == {0} and zero.get_linewidth() > 0

    def test_every_mark_and_label_sits_inside_the_axis(self, drawn) -> None:
        (ax,) = drawn.axes
        drawn.canvas.draw()
        box = ax.get_window_extent()
        for text in ax.texts:
            extent = text.get_window_extent()
            assert box.x0 < extent.x0 and extent.x1 < box.x1, text.get_text()
            assert box.y0 < extent.y0 and extent.y1 < box.y1, text.get_text()
        low, high = ax.get_xlim()
        assert low < LATER.low and EARLIER.high < high
        bottom, top = ax.get_ylim()
        assert all(bottom < row[4] < top for row in ROWS)

    def test_the_title_and_the_note_hold(self, drawn) -> None:
        assert drawn._suptitle.get_text() == module.LATER_TITLE
        assert LATER.sharpe < BAR and LATER.low < 0 < LATER.high
        (note,) = [t.get_text() for t in drawn.texts if t is not drawn._suptitle]
        assert note == (
            "Exploratory and in-sample. Both runs are the trading platform's, with the same rule "
            "and cost rates. The ranges take no account of how\nthe settings were chosen. "
            "Borrowing and financing are not charged, and each trade fills at the close its "
            "decision read."
        )

    def test_with_no_path_it_writes_its_own_file(self, monkeypatch, tmp_path) -> None:
        monkeypatch.setattr("chan.coin_flip_figures.FIGURES_DIR", tmp_path)
        make_later_figure()
        assert [path.name for path in tmp_path.iterdir()] == [LATER_FIGURE]

    def test_the_command_draws_it(self, monkeypatch, capsys) -> None:
        calls = []
        monkeypatch.setattr(module, "make_later_figure", lambda: calls.append(1))
        module.main()
        assert calls == [1]
        assert capsys.readouterr().out.endswith(f"{LATER_FIGURE}\n")


class TestTheChartsWords:
    paragraphs = [p for p in TEXT.split("\n\n") if p.strip()]

    def test_the_chart_follows_the_result_and_carries_a_caption(self) -> None:
        (index,) = [k for k, p in enumerate(self.paragraphs) if p.endswith(f"/{LATER_FIGURE})")]
        assert self.paragraphs[index - 1].startswith("The band’s Sharpe ratio on the later prices")
        caption = self.paragraphs[index + 1]
        assert caption.startswith("*Each run’s Sharpe ratio") and caption.endswith("*")
        assert "after trading costs, with its 90 percent range." in caption
        assert f"rebuilt each run {REDRAWS:,} times out of its own positions" in caption

    def test_the_alt_text_says_what_the_chart_draws(self, drawn) -> None:
        (alt,) = [p for p in self.paragraphs if p.endswith(f"/{LATER_FIGURE})")]
        for label in (row[2].replace("\n", " ") for row in ROWS):
            assert f"“{label}”" in alt
        assert f"from {signed(EARLIER.low)} to {signed(EARLIER.high)} with a dot at 0.95" in alt
        assert f"from {signed(LATER.low)} to {signed(LATER.high)}, across 0, with a dot" in alt
        assert f"with a dot at {signed(LATER.sharpe)}." in alt
        assert f"“the pass mark, {BAR:.2f}”" in alt
        assert f"“{module.LATER_TITLE}”" in alt
        first, *_, last = [t.get_text() for t in drawn.axes[0].get_xticklabels()]
        assert f"marked from {first} to {last}. A thin vertical line marks 0." in alt
        assert EARLIER.low > 0 and "all to the right of 0." in alt
