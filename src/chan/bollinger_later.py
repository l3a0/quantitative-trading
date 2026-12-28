"""The Bollinger band's one test on later years, as the trading platform reported it.

``blog/bollinger-band-lessons.md`` quotes one test that did not run here. The sibling repository
`l3a0/ithildin-runtime <https://github.com/l3a0/ithildin-runtime>`_ holds the platform that was
to trade Example 3.2's band on paper. It ran the band once on GLD and USO from 2012-04-10 to
2026-09-03, under rules merged before the test loaded any price, and the band failed.

**Nothing here can work the figures out again.** The run they come from holds a vendor's closing
prices, so it stays private. The rules allowed one load of the window, and it is spent. So this
module copies the summary figures the sibling committed, at full precision, and computes nothing
from a price. No GLD or USO price after 2012-04-09 is read here.

Each figure of a run comes from one of two files there, both read at :data:`SOURCE_COMMIT`. Two
settings, :data:`FIRST_PRICE` and :data:`DECISION_READS`, come from the files their comments name.

1. :data:`EARLIER` is ``research/chan_bollinger/figures.json``, the platform's own backtest on
   Chan's file, 2006-06-21 to 2012-04-09.
2. :data:`LATER` is ``research/chan_bollinger/later_figures.json``, the one test.

``docs/research-log.md`` there explains both, in its Entry 1 and Entry 2, and
``research/chan_bollinger/later_years.md`` holds the rules.

**The specification.** The band is Chan's: a 20-day hedge ratio, a 20-day z-score, entries at ±1
and exits at 0. Every position is sized to one fixed dollar amount, and each figure below that is
a share of money is a share of that amount, except ``best_five``. The Sharpe ratio is the average
daily result after trading costs over its standard deviation, times √252, and a flat day counts as
zero. The 90 percent ranges come from 10,000 redraws of whole positions, with replacement, and take
no account of how the settings were chosen. The costs are the fees of January 2027 and a gap to the
fill assumed from quotes of late 2026. Borrowing and financing are not charged, and each trade
fills at the close its decision read.

**The vintage.** The earlier run read this repository's ``inputdata_etf/gld.csv`` and ``uso.csv``.
The later one read Yahoo Finance's daily closes in two files downloaded on 2026-11-22, which stay
private. The USO file is adjusted for that fund's one-for-eight reverse split of 2020-04-29.
``src/ithildinruntime/data/held_out.toml`` there names both.

1. ``gld_daily_yahoo_2026-11-22.csv``, SHA-256
   ``b6675ed455acf0174854377f8a51061fb18c0b1bf0a9a0f7632ac557b6fcb4f9``.
2. ``uso_daily_yahoo_2026-11-22.csv``, SHA-256
   ``72bb286f57f637c9ef517b98631a68f7e8f2d7869af4935441b555b11f60d561``.

Every figure is **exploratory and in-sample**. Chan chose the rule on the earlier years, and 23
earlier uses of prices from the later ones were on record when the test ran. So the test can count
against the band and can never support it.

:func:`make_later_figure` draws the one chart, each run's Sharpe ratio with its range and the pass
mark the later run had to reach::

    uv run python -m chan.bollinger_later
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from matplotlib.figure import Figure

from chan.coin_flip_figures import _plain_text, _save, _style, _title
from chan.paths import FIGURES_DIR
from chan.regime_figure import ACCENT, GOOD, INK, LOST, MUTED, RULE, SURFACE

#: The commit of l3a0/ithildin-runtime both files were read at.
SOURCE_COMMIT = "c610b42599e4c1f11586b26e3388d61568d097ab"

LATER_FIGURE = "bollinger_later_years.png"
LATER_TITLE = "On later prices the band misses its pass mark, and its range holds zero"


@dataclass(frozen=True)
class PlatformRun:
    """One run of the band on the platform, after trading costs unless a name says otherwise.

    Every money figure is a share of the fixed dollar amount each position is sized to, except
    ``best_five``, the five best positions' share of the run's whole profit.
    """

    sharpe: float
    low: float
    high: float
    before_cost: float
    a_year: float
    cost_a_year: float
    deepest_fall: float
    positions: int
    won: int
    average_win: float
    average_loss: float
    best_five: float


#: ``backtest`` in ``figures.json``.
EARLIER = PlatformRun(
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
)
#: ``backtest.sessions`` there, the days from the first z-score on.
EARLIER_SESSIONS = 1461

#: ``later_figures.json``, whose names for the first two are ``edge`` and ``interval``.
LATER = PlatformRun(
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
)
#: ``a_year_interval``, the 90 percent range of ``a_year``.
LATER_A_YEAR_RANGE = (-0.07814871296032457, 0.11243870155806915)

#: ``first`` of the window in ``held_out.toml``, the day after Chan's file ends.
FIRST_PRICE = "2012-04-10"
#: ``data.lookback`` in ``src/ithildinruntime/strategies/chan_bollinger.toml``: the sessions of
#: prices each decision reads in the test.
DECISION_READS = 60
#: ``inputs.runs`` in ``figures.json`` and ``saved.runs`` in ``later_figures.json``: the redraws of
#: whole positions behind each 90 percent range.
REDRAWS = 10_000
#: ``first``, ``last``, ``sessions``, ``decisions.made`` and ``decisions.needed``.
FIRST_DECISION, LAST_DECISION = "2012-07-03", "2026-09-03"
DECISIONS, DECISIONS_MADE, DECISIONS_NEEDED = 3563, 3535, 3385
#: ``decisions.limit_cut``: decisions made on a target a limit shrank.
DECISIONS_SHRUNK = 2
#: ``bar`` and ``level``: the ratio a pass needs, and how often a rule with no edge reaches it.
BAR, LEVEL = 0.4, 0.05
#: ``earlier.reads`` and the length of ``earlier.settings``.
EARLIER_READS, SETTINGS_FROM_READS = 23, 8
#: ``gap_too_low``: the sessions on which a fund's own spread cost more than was charged.
GAP_TOO_LOW = {"GLD": 2931, "USO": 1939}

#: ``once.passes`` in ``figures.json``: how often a rule with no edge passes when both ETFs drift
#: as they did in the earlier years, and when they drift the opposite way.
PASSES_WITH_THE_DRIFT, PASSES_WITH_THE_DRIFT_REVERSED = 0.0088, 0.1744

#: ``once`` in ``figures.json``: how often a rule with the earlier edge, and with half of it,
#: passes the later test, and the smallest edge that passes 4 times in 5.
PASSES_WITH_THE_EDGE, PASSES_WITH_HALF, SMALLEST_FOUND = 0.9855, 0.6026, 0.62
#: ``retiring.limit`` there: the fall that would switch the band off on paper.
RETIRING_LIMIT = 0.45

#: ``neighbours`` there: the earlier run's Sharpe ratio with one setting moved.
WINDOWS = {15: -0.20091136127269515, 25: 0.07042675430283543}
THRESHOLDS = {
    "entry at 0.75": 0.9590584766291741,
    "entry at 1.25": 0.7832435942771815,
    "exit at -0.25": 1.0472408929549955,
    "exit at 0.25": 0.9302502103201963,
}


#: Each row of the chart, from the top: its gid, its run, its label, its colour and its height.
ROWS = (
    ("earlier", EARLIER, "2006 to 2012,\nChan's file", GOOD, 1.0),
    ("later", LATER, "2012 to 2026,\nthe one test", LOST, 0.0),
)


def signed(value: float) -> str:
    """Two decimals with a typographic minus, as the post writes a ratio."""
    return f"{value:.2f}".replace("-", "−")


@_plain_text
def make_later_figure(out: Path | None = None) -> Figure:
    """Each run's Sharpe ratio after cost with its 90 percent range, and the later pass mark."""
    fig = Figure(figsize=(10, 4.4), dpi=130)
    fig.patch.set_facecolor(SURFACE)
    ax = fig.subplots()
    _style(ax)
    ax.grid(visible=False, axis="y")
    ax.grid(visible=True, axis="x", color=RULE, lw=0.6, alpha=0.7)

    ax.axvline(0, color=MUTED, lw=1.0, gid="zero")
    for gid, run, _, colour, height in ROWS:
        ax.plot(
            [run.low, run.high],
            [height] * 2,
            color=colour,
            lw=5,
            alpha=0.45,
            solid_capstyle="butt",
            gid=gid,
        )
        ax.plot(run.sharpe, height, "o", color=colour, ms=11, gid=f"{gid}-ratio")
        for name, x in (("low", run.low), ("high", run.high)):
            ax.annotate(
                signed(x),
                (x, height),
                xytext=(-8 if name == "low" else 8, 0),
                textcoords="offset points",
                ha="right" if name == "low" else "left",
                va="center",
                color=colour,
                fontsize=10,
                gid=f"{gid}-{name}-label",
            )
        ax.annotate(
            signed(run.sharpe),
            (run.sharpe, height),
            xytext=(0, 12),
            textcoords="offset points",
            ha="center",
            color=colour,
            fontsize=12.5,
            fontweight="bold",
            gid=f"{gid}-ratio-label",
        )
    # The bar belongs to the later test alone, so it crosses that row and no other.
    ax.plot([BAR, BAR], [-0.32, 0.42], color=ACCENT, lw=2.2, ls="--", gid="bar")
    ax.text(
        BAR + 0.025,
        0.36,
        f"the pass mark, {BAR:.2f}",
        color=ACCENT,
        fontsize=10.5,
        va="center",
        gid="bar-label",
    )
    ax.set_ylim(-0.5, 1.5)
    ax.set_xlim(-0.7, 1.85)
    ax.set_yticks([row[-1] for row in ROWS], [row[2] for row in ROWS])
    ax.tick_params(axis="y", length=0, labelsize=10.5, labelcolor=INK)
    ax.set_xticks([-0.5, 0, 0.5, 1.0, 1.5], ["−0.5", "0", "0.5", "1.0", "1.5"])
    ax.set_xlabel("Sharpe ratio after trading costs", color=INK, fontsize=10)
    ax.set_title(
        "A dot is the run's ratio, and its line the 90 percent range.",
        loc="left",
        color=INK,
        fontsize=10.5,
    )
    _title(
        fig,
        LATER_TITLE,
        "Exploratory and in-sample. Both runs are the trading platform's, with the same rule and "
        "cost rates. The ranges take no account of how\nthe settings were chosen. Borrowing and "
        "financing are not charged, and each trade fills at the close its decision read.",
    )
    fig.tight_layout(rect=(0, 0.11, 1, 0.95))
    return _save(fig, out, LATER_FIGURE)


def main() -> None:
    make_later_figure()
    print(f"wrote {FIGURES_DIR / LATER_FIGURE}")


if __name__ == "__main__":
    main()
