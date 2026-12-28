"""The Kelly size of the Bollinger band on GLD and USO, and what its fractions would have cost.

``blog/bollinger-band-lessons.md`` quotes these figures, and ``TestThePostQuotesThePins``
derives each one and reads it from the post.

- **Vintage.** GLD and USO from Chan's ``inputData_ETF.mat``, saved 2012-04-10, the file
  ``tests/test_bollinger.py`` names.
- **Specification.** The band's 1,480 daily returns, no risk-free rate, no cost, the position
  reset to a constant multiple of capital every day.

Every result is exploratory. The size is computed from the days it is run on.
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pytest

from chan.bollinger import example_three_two
from chan.bollinger_kelly import (
    chance_of_halving,
    kelly_size,
    largest_within,
    levered,
)
from chan.price_spread import Run, read_sources

POST = Path(__file__).resolve().parents[1] / "blog" / "bollinger-band-lessons.md"
SPEC = (
    "the band of bollinger.m on GLD and USO from inputData_ETF.mat saved 2012-04-10, 1,480 "
    "daily returns, no risk-free rate, before costs"
)
FRACTIONS = (0.1, 0.2, 0.25, 1 / 3, 0.5, 0.75, 1.0, 1.5, 2.0)
BANKROLL = 100_000


@pytest.fixture(scope="module")
def band() -> Run:
    _, closes = read_sources()
    return example_three_two(closes).bollinger


class TestTheFigures:
    def test_the_kelly_size_and_its_range(self, band: Run) -> None:
        size = kelly_size(band.daily)
        assert size.leverage == pytest.approx(5.11855497, abs=5e-9), SPEC
        assert size.leverage == pytest.approx(size.mean / size.deviation**2, rel=1e-12)
        assert size.standard_error == pytest.approx(2.18945847, abs=5e-9), SPEC
        assert (f"{size.low:.4f}", f"{size.high:.4f}") == ("0.8272", "9.4099"), SPEC

    @pytest.mark.parametrize(
        ("fraction", "growth", "drawdown"),
        [
            (0.1, "0.092423", "-0.114434"),
            (0.5, "0.417511", "-0.505683"),
            (1.0, "0.587218", "-0.811420"),
            (2.0, "-0.101656", "-0.991346"),
        ],
    )
    def test_growth_and_drawdown(
        self, band: Run, fraction: float, growth: str, drawdown: str
    ) -> None:
        run_ = levered(band.daily, fraction * kelly_size(band.daily).leverage)
        assert (f"{run_.growth:f}", f"{run_.drawdown:f}") == (growth, drawdown), SPEC

    def test_a_leverage_of_one_is_the_band_itself(self, band: Run) -> None:
        run_ = levered(band.daily, 1.0)
        assert run_.growth == band.apr
        assert f"{run_.drawdown:.4f}" == "-0.2183", SPEC


class TestTheRules:
    def test_a_leverage_that_loses_everything_in_a_day_is_refused(self, band: Run) -> None:
        with pytest.raises(ValueError, match="all the capital"):
            levered(band.daily, 1.001 / -band.daily.min())

    @pytest.mark.parametrize("limit", [0.1, 0.2, 0.3, 0.5])
    def test_the_largest_leverage_sits_on_its_limit(self, band: Run, limit: float) -> None:
        most = largest_within(band.daily, limit)
        assert -levered(band.daily, most).drawdown == pytest.approx(limit, abs=1e-9)
        assert -levered(band.daily, most * 1.001).drawdown > limit

    @pytest.mark.parametrize("limit", [0, 1, -0.2])
    def test_a_limit_outside_0_to_1_is_refused(self, band: Run, limit: float) -> None:
        with pytest.raises(ValueError, match="between 0 and 1"):
            largest_within(band.daily, limit)

    def test_a_series_that_never_loses_is_refused(self) -> None:
        with pytest.raises(ValueError, match="no losing day"):
            largest_within(np.array([0.0, 0.01, 0.02]), 0.2)

    def test_a_loss_of_exactly_everything_is_refused(self) -> None:
        with pytest.raises(ValueError, match="all the capital"):
            levered(np.array([0.1, -0.5, 0.1]), 2.0)

    def test_two_days_worked_by_hand(self) -> None:
        """Capital of 1 goes to 1.2 and then 0.96, a fall of 20 percent from its high."""
        days = np.array([0.0, 0.1, -0.1])
        assert levered(days, 2.0).drawdown == pytest.approx(-0.2, rel=1e-12)
        assert levered(days, 2.0).growth == pytest.approx(0.96 ** (252 / 3) - 1, rel=1e-12)

    def test_the_largest_leverage_when_one_day_sets_it(self) -> None:
        """A single loss of half the position reaches a fall of 20 percent at 0.4."""
        assert largest_within(np.array([0, -0.5, 0.1]), 0.2) == pytest.approx(0.4, abs=1e-9)

    def test_the_size_reads_only_the_mean_and_deviation(self) -> None:
        """The shortcut can pick a size that a loss already in the data would wipe out."""
        days = np.r_[np.full(990, 0.01), np.full(10, -0.2)]
        with pytest.raises(ValueError, match="all the capital"):
            levered(days, kelly_size(days).leverage)

    def test_the_formula_for_a_partial_loss_is_where_growth_peaks(self) -> None:
        """The slope of ``p·ln(1 + bf) + q·ln(1 − af)`` is zero at ``p/a − q/b``."""
        p, q, a, b = 0.55, 0.45, 0.3, 0.5
        best = p / a - q / b
        assert p * b / (1 + b * best) == pytest.approx(q * a / (1 - a * best), rel=1e-12)

    @pytest.mark.parametrize(
        ("fraction", "chance"), [(0.5, 0.125), (1.0, 0.5), (2.0, 1.0), (2.1, 1.0)]
    )
    def test_the_chance_of_halving(self, fraction: float, chance: float) -> None:
        assert chance_of_halving(fraction) == pytest.approx(chance, rel=1e-12)

    @pytest.mark.parametrize("fraction", [0.5, 0.75])
    def test_the_chance_of_halving_matches_simulated_accounts(self, fraction: float) -> None:
        """Compounds simulated returns, so it checks the drift as well as the barrier."""
        rng = np.random.default_rng(20261220)
        mean, deviation, paths = 0.0002, 0.01, 4000
        leverage = fraction * mean / deviation**2
        log_capital, lowest = np.zeros(paths), np.zeros(paths)
        for _ in range(30_000):
            log_capital += np.log1p(leverage * rng.normal(mean, deviation, paths))
            np.minimum(lowest, log_capital, out=lowest)
        share = float((lowest <= math.log(0.5)).mean())
        assert share == pytest.approx(chance_of_halving(fraction), abs=0.02)

    @pytest.mark.parametrize("fraction", [0, -0.5])
    def test_a_fraction_that_is_not_positive_is_refused(self, fraction: float) -> None:
        with pytest.raises(ValueError, match="positive share"):
            chance_of_halving(fraction)


def _dollars(value: float) -> str:
    """Rounded to the nearest ten, as the post gives each amount on a bankroll."""
    return f"\\${round(value, -1):,.0f}"


class TestThePostQuotesThePins:
    text = POST.read_text("utf-8")

    def test_the_size(self, band: Run) -> None:
        size = kelly_size(band.daily)
        assert (
            f"\\frac{{{size.mean:.6f}}}{{{size.deviation:.5f}^2}} \\approx {size.leverage:.2f}\n"
        ) in self.text
        day = band.signal.days.get_loc("2008-05-21")
        position = BANKROLL * size.leverage
        uso = int(position / np.abs(band.signal.unit_dollars[day]).sum())
        gld = round(uso * band.signal.hedge[day])
        assert (
            f"On a bankroll of \\${BANKROLL:,} it is about {_dollars(position)} of gross "
            f"position. At the prices of {band.signal.days[day].date()} that is {uso:,} shares of "
            f"USO long and {gld:,} shares of GLD short."
        ) in self.text

    def test_the_two_bets(self, band: Run) -> None:
        size = kelly_size(band.daily)
        swing, win = size.deviation, (1 + size.mean / size.deviation) / 2
        assert win / swing - (1 - win) / swing == pytest.approx(size.leverage, rel=1e-12)
        coin = 2 * win - 1
        assert (
            f"Matching the band’s average day takes a `p` of {win * 100:.2f} percent."
        ) in self.text
        lost = f"{size.leverage * swing * 100:.1f} percent of the bankroll"
        assert (
            f"one standard deviation takes {swing * 100:.3f} percent of the position. At full "
            f"Kelly that is {size.leverage:.2f} × {swing * 100:.3f} percent, or {lost}."
        ) in self.text
        assert f"Both bets lose {lost} when they lose." in self.text
        assert f"never lose more than its {_dollars(coin * BANKROLL)}, and" in self.text
        stake, position = coin * BANKROLL, size.leverage * BANKROLL
        assert (
            f"\\text{{Loss per dollar bet}} & 100\\% & {swing * 100:.3f}\\% \\\\\n"
            f"\\text{{Kelly size, in bankrolls}} & {coin:.3f} & {size.leverage:.2f} \\\\\n"
            f"\\text{{Stake or position}} & \\text{{{_dollars(stake)}}} & "
            f"\\text{{{_dollars(position)}}} \\\\\n"
            f"\\text{{Dollars lost on a loss}} & \\text{{{_dollars(stake)}}} & "
            f"\\text{{{_dollars(position * swing)}}} \\\\\n"
            f"\\text{{Bankroll lost}} & {coin * 100:.1f}\\% & "
            f"{size.leverage * swing * 100:.1f}\\%\n"
        ) in self.text

    def test_a_bad_day(self, band: Run) -> None:
        size = kelly_size(band.daily)
        worst = int(band.daily.argmin())
        losses = (size.deviation, -band.daily[worst], 1 / size.leverage)
        rows = " \\\\\n".join(
            f"{loss * 100:.2f}\\% & \\text{{{_dollars(loss * size.leverage * BANKROLL)}}} & "
            f"\\text{{{_dollars(loss * size.leverage * BANKROLL / 2)}}}"
            for loss in losses
        )
        assert f"\\hline\n{rows}\n\\end{{array}}" in self.text
        assert f"the worst day on Chan’s file, {band.signal.days[worst].date()}." in self.text
        assert round(3 * losses[1] * size.leverage, 1) == 1.0, "a third of the bankroll"
        assert "It would have taken a third of the bankroll at full Kelly." in self.text
        losing = band.daily[band.daily < 0]
        assert (
            f"Of the band’s {len(losing)} losing days, {(losing > -size.deviation).sum()} were "
            "smaller."
        ) in self.text

    def test_the_fractions(self, band: Run) -> None:
        size = kelly_size(band.daily)
        rows = []
        for fraction in FRACTIONS:
            run_ = levered(band.daily, fraction * size.leverage)
            chance = chance_of_halving(fraction) * 100
            shown = "{<}0.1" if chance < 0.1 else f"{chance:.1f}"
            rows.append(
                f"{fraction:.2f} & {run_.leverage:.2f} & {run_.growth * 100:.1f}\\% & "
                f"{run_.drawdown * 100:.0f}\\% & {shown}\\%"
            )
        table = " \\\\\n".join(rows)
        assert f"\\hline\n{table}\n\\end{{array}}" in self.text
        assert f"with its APR of {band.apr * 100:.1f} percent." in self.text
        assert (chance_of_halving(0.5), chance_of_halving(1.0)) == (1 / 8, 1 / 2)
        assert "goes from one in eight to one in two." in self.text

    def test_growth_against_the_fall(self, band: Run) -> None:
        size = kelly_size(band.daily)
        runs = {f: levered(band.daily, f * size.leverage) for f in FRACTIONS}
        ratios = [-run_.growth / run_.drawdown for f, run_ in runs.items() if f <= 0.5]
        above = [-run_.growth / run_.drawdown for f, run_ in runs.items() if f > 0.5]
        assert f"stays between {min(ratios):.2f} and {max(ratios):.2f}, so" in self.text
        assert max(above) < min(ratios)
        half, full = runs[0.5], runs[1.0]
        assert (
            f"adds {(full.growth - half.growth) * 100:.0f} points of growth and deepens the fall "
            f"from {-half.drawdown * 100:.0f} percent to {-full.drawdown * 100:.0f} percent."
        ) in self.text
        loss = -runs[2.0].growth * 100
        assert f"the file gives a loss of {loss:.1f} percent a year" in self.text

    @pytest.mark.parametrize("limit", [10, 20, 30, 50])
    def test_the_largest_fraction_within_a_fall(self, band: Run, limit: int) -> None:
        most, full = largest_within(band.daily, limit / 100), kelly_size(band.daily).leverage
        share, size = math.floor(100 * most / full) / 100, math.floor(10 * most) / 10
        assert -levered(band.daily, share * full).drawdown <= limit / 100
        assert (
            f"- **A fall of {limit} percent** allowed {share:.2f} of Kelly, or {size:.1f} times "
            "the bankroll."
        ) in self.text

    def test_the_range(self, band: Run) -> None:
        size = kelly_size(band.daily)
        assert f"comes from only {len(band.daily):,} days," in self.text
        assert (
            f"a 95 percent confidence range for the Kelly size runs from {size.low:.1f} to "
            f"{size.high:.1f}."
        ) in self.text
        assert 0.25 * size.leverage > size.low
        halved = chance_of_halving(0.25 * size.leverage / size.low) * 100
        assert (
            f"at that position is then {halved:.0f} percent, not the "
            f"{chance_of_halving(0.25) * 100:.1f} percent in the table."
        ) in self.text
        assert (
            f"A position of {size.low / size.leverage:.2f} of {size.leverage:.2f}, or "
            f"{size.low:.1f} times the bankroll,"
        ) in self.text
