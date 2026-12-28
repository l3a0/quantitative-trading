"""The pins for the Bollinger band's one test on later years, which ran in a sibling repository.

``blog/bollinger-band-lessons.md`` quotes the test, and :mod:`chan.bollinger_later` copies the
figures it quotes. Nothing here can derive them, because the saved run is private and the rules
allowed one load of the prices. So this file does three things.

1. It pins each copied figure at the precision the post prints, with its source beside it, so a
   changed digit in the module fails here.
2. It reads the post and checks each figure it quotes against the module.
3. It checks what the chart draws and what its alt text says.

- **Source.** ``research/chan_bollinger/figures.json`` for the earlier run and
  ``research/chan_bollinger/later_figures.json`` for the later one, in l3a0/ithildin-runtime at
  the commit :data:`chan.bollinger_later.SOURCE_COMMIT` names.
- **Vintage.** Chan's ``inputData_ETF.mat``, saved 2012-04-10, for the earlier run. For the later
  one, a vendor's daily closes of GLD and USO from 2012-04-10 to 2026-09-03, which stay private.
- **Specification.** Chan's thresholds and 20-day lookback, one fixed dollar size, the platform's
  assumed trading costs, and the Sharpe ratio of the daily result times √252.

Exploratory and in-sample: 23 earlier reads of the later years were on record, so the test can
count against the band and never support it.
"""

from __future__ import annotations

import re

import pytest
from matplotlib.colors import same_color

from chan import bollinger_later as module
from chan.bollinger import ENTRY_ZSCORE, EXIT_ZSCORE
from chan.bollinger_kelly import kelly_size as kelly_of_returns
from chan.bollinger_later import (
    BAR,
    DECISIONS,
    DECISIONS_MADE,
    DECISIONS_NEEDED,
    EARLIER,
    EARLIER_READS,
    EARLIER_SESSIONS,
    FIRST_DECISION,
    GAP_TOO_LOW,
    LAST_DECISION,
    LATER,
    LATER_A_YEAR_RANGE,
    LATER_FIGURE,
    LEVEL,
    PASSES_WITH_HALF,
    PASSES_WITH_THE_EDGE,
    RETIRING_LIMIT,
    ROWS,
    SETTINGS_FROM_READS,
    SMALLEST_FOUND,
    SOURCE_COMMIT,
    THRESHOLDS,
    WINDOWS,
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


class TestTheKellySize:
    def test_two_published_figures_give_the_size_the_returns_give(self) -> None:
        """On the band's own daily returns the shortcut equals ``m / s²``."""
        from chan.bollinger import example_three_two
        from chan.price_spread import read_sources

        band = example_three_two(read_sources()[1]).bollinger
        size = kelly_of_returns(band.daily)
        assert band.sharpe**2 / (252 * size.mean) == pytest.approx(size.leverage, rel=1e-12)

    def test_the_later_size_is_about_0_4(self) -> None:
        assert f"{kelly_size(LATER):.2f}" == "0.42", SPEC
        assert f"{kelly_size(EARLIER):.2f}" == "4.99", SPEC


class TestThePostQuotesTheTest:
    """One copy of each figure the post takes from the platform's two runs."""

    def test_the_opening(self) -> None:
        assert (
            f"Its Sharpe ratio after trading costs was {signed(LATER.sharpe)}, against a pass "
            f"mark of {BAR:.2f} written down before any of those prices was loaded."
        ) in TEXT

    def test_the_rules(self) -> None:
        assert (
            f"a {LOOKBACK}-day hedge ratio, a {LOOKBACK}-day z-score, entries at ±{ENTRY_ZSCORE} "
            f"and exits at {EXIT_ZSCORE}."
        ) in TEXT
        assert f"the day after Chan’s file ends, to {LAST_DECISION}, and the test could" in TEXT
        assert f"so the first of the {DECISIONS:,} decisions falls on {FIRST_DECISION}." in TEXT
        assert (
            f"The band had to reach a Sharpe ratio of {BAR:.2f}. In simulations built from the "
            f"2006 to 2012 results, a rule with no edge gets that far {LEVEL * 100:.0f} percent "
            "of the time."
        ) in TEXT
        assert (
            f"a rule as good as the backtest passes {PASSES_WITH_THE_EDGE * 100:.0f} percent of "
            f"the time, and one with half that edge passes only {PASSES_WITH_HALF * 100:.0f} "
            "percent."
        ) in TEXT

    def test_the_platform_s_backtest(self) -> None:
        assert f"got a Sharpe ratio of {signed(EARLIER.sharpe)} after costs." in TEXT
        assert _percent(EARLIER.cost_a_year) == _percent(LATER.cost_a_year) == "0.5"
        assert "they take about 0.5 percent of the position’s size a year." in TEXT
        assert "at about 0.5 percent of the position’s size a year." in TEXT
        assert (
            f"{DECISIONS - DECISIONS_MADE} of the {DECISIONS:,} decisions were not made."
        ) in TEXT
        assert f"**It counts {EARLIER_SESSIONS:,} days rather than 1,480**" in TEXT

    def test_the_result(self) -> None:
        assert (
            f"The band’s Sharpe ratio on the later prices was {signed(LATER.sharpe)}, so it "
            "failed. Costs are not the reason, because the ratio before costs was "
            f"{signed(LATER.before_cost)}."
        ) in TEXT
        assert LATER.low < 0 and LATER.high < EARLIER.sharpe
        assert (
            f"The later range holds zero and leaves out the backtest’s {signed(EARLIER.sharpe)}."
        ) in TEXT
        two = (EARLIER, LATER)
        rows = [
            ("Profit a year", [f"{_percent(r.a_year)}\\%" for r in two]),
            ("Deepest fall", [f"{_percent(r.deepest_fall)}\\%" for r in two]),
            ("Positions", [str(r.positions) for r in two]),
            ("Positions that won", [str(r.won) for r in two]),
            ("Best five, of profit", [f"{_percent(r.best_five, 0)}\\%" for r in two]),
        ]
        table = " \\\\\n".join(f"\\text{{{name}}} & {a} & {b}" for name, (a, b) in rows)
        assert f"\\hline\n{table}\n\\end{{array}}" in TEXT

    def test_the_two_notes_under_the_table(self) -> None:
        assert LATER.deepest_fall > 2 * EARLIER.deepest_fall
        assert LATER.deepest_fall > RETIRING_LIMIT > EARLIER.deepest_fall
        assert "is more than twice the backtest’s." in TEXT
        assert f"a fall of {RETIRING_LIMIT * 100:.0f} percent, would have switched" in TEXT
        assert LATER.best_five > 1
        assert (
            f"made {LATER.best_five:.1f} times the whole profit, so the other "
            f"{LATER.positions - 5} lost money between them."
        ) in TEXT

    def test_what_the_failure_says(self) -> None:
        assert round(10 * (1 - PASSES_WITH_HALF)) == 4
        assert "would fail this test about 4 times in 10" in TEXT
        assert LATER.low < EARLIER.sharpe / 2 < LATER.high
        assert f"the range above still holds half of {signed(EARLIER.sharpe)}." in TEXT
        assert f"4 times in 5 is a Sharpe ratio of {SMALLEST_FOUND}." in TEXT
        words = {8: "Eight"}
        assert (
            f"The platform had {EARLIER_READS} earlier reads of prices from those years on "
            f"record. {words[SETTINGS_FROM_READS]} of its settings came from them"
        ) in TEXT
        assert f"One of the {EARLIER_READS} had worked out this pair’s z-scores" in TEXT
        assert (
            f"on {GAP_TOO_LOW['GLD']:,} of the days for GLD and {GAP_TOO_LOW['USO']:,} for USO"
        ) in TEXT

    def test_the_moved_settings(self) -> None:
        assert (
            f"both on 15 days rather than {LOOKBACK}, the Sharpe ratio after costs falls from "
            f"{signed(EARLIER.sharpe)} to {signed(WINDOWS[15])}. With both on 25 days, it falls "
            f"to {signed(WINDOWS[25])}."
        ) in TEXT
        assert WINDOWS[15] < 0
        assert (
            "One run with a shorter lookback, in the section on later prices, lost money." in TEXT
        )
        assert max(abs(v - EARLIER.sharpe) for v in THRESHOLDS.values()) < 0.2
        assert (
            "while moving either threshold by 0.25 changed its Sharpe ratio by less than 0.2."
        ) in TEXT

    def test_the_kelly_section(self) -> None:
        low, high = LATER_A_YEAR_RANGE
        assert low < 0 < high
        assert (
            f"The band’s average on them, {_percent(LATER.a_year)} percent of the position’s size "
            f"a year after costs, gives a Kelly size of about {kelly_size(LATER):.1f} times the "
            f"bankroll by the same formula. The 90 percent range of that average runs from "
            f"−{_percent(-low)} to {_percent(high)} percent, so it holds zero"
        ) in TEXT
        assert (
            f"the deepest fall went from {_percent(EARLIER.deepest_fall)} percent of the "
            f"position’s size on these years to {_percent(LATER.deepest_fall)} percent on the "
            "later ones."
        ) in TEXT

    def test_the_habit(self) -> None:
        assert f"Here the bar was {BAR:.2f}, the band scored {signed(LATER.sharpe)}," in TEXT

    def test_the_post_calls_the_test_exploratory_and_never_a_holdout(self) -> None:
        section = TEXT.split("## The band on later prices", 1)[1].split("\n## ", 1)[0]
        assert "the result counts as exploratory and in-sample." in section
        assert not re.search(r"holdout|out-of-sample|out of sample", section)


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
        assert [(row[1], row[3]) for row in ROWS] == [(EARLIER, GOOD), (LATER, LOST)]
        assert [t.get_text() for t in ax.get_yticklabels()] == [row[2] for row in ROWS]

    def test_the_bar_crosses_the_later_row_alone(self, drawn) -> None:
        (ax,) = drawn.axes
        bar = _by_gid(ax.lines)["bar"]
        assert set(bar.get_xdata()) == {BAR}
        low, high = bar.get_ydata()
        heights = {gid: height for gid, *_, height in ROWS}
        assert low < heights["later"] < high < heights["earlier"]
        assert same_color(bar.get_color(), ACCENT)
        assert _by_gid(ax.texts)["bar-label"].get_text() == f"the bar, {BAR:.2f}"
        assert set(_by_gid(ax.lines)["zero"].get_xdata()) == {0}

    def test_every_mark_and_label_sits_inside_the_axis(self, drawn) -> None:
        (ax,) = drawn.axes
        drawn.canvas.draw()
        box = ax.get_window_extent()
        for text in ax.texts:
            extent = text.get_window_extent()
            assert box.x0 < extent.x0 and extent.x1 < box.x1, text.get_text()
        low, high = ax.get_xlim()
        assert low < LATER.low and EARLIER.high < high

    def test_the_title_and_the_note_hold(self, drawn) -> None:
        assert drawn._suptitle.get_text() == module.LATER_TITLE
        assert LATER.sharpe < BAR and LATER.low < 0 < LATER.high
        (note,) = [t.get_text() for t in drawn.texts if t is not drawn._suptitle]
        assert note.startswith("Exploratory and in-sample.")
        assert "Borrowing and financing are not charged" in note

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

    def test_the_alt_text_says_what_the_chart_draws(self) -> None:
        (alt,) = [p for p in self.paragraphs if p.endswith(f"/{LATER_FIGURE})")]
        for label in (row[2].replace("\n", " ") for row in ROWS):
            assert f"“{label}”" in alt
        assert f"from {signed(EARLIER.low)} to {signed(EARLIER.high)} with a dot at 0.95" in alt
        assert f"from {signed(LATER.low)} to {signed(LATER.high)}, across 0, with a dot" in alt
        assert f"with a dot at {signed(LATER.sharpe)}." in alt
        assert f"“the bar, {BAR:.2f}”" in alt
        assert f"“{module.LATER_TITLE}”" in alt
