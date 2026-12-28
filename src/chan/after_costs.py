"""Fifteen candidate rows charged 5 bp a side, on the spans their entries already read.

``docs/candidate-ranking.md`` left fifteen rows with a Sharpe ratio before
costs and none after them. This module charges each one. A row whose Sharpe
ratio after costs needs more years than its unloaded history holds cannot pass
a holdout test, so the figure decides which rows are worth one.

**The charge.** Every row pays :data:`chan.khandani_lo.ONE_WAY_COST`, 5 bp, on
``Σ|w[t] − w[t−1]|``, the day's change in weight summed over the legs, which is
:func:`chan.khandani_lo.trading_cost`'s form. A weight is a leg's dollars over
the gross dollars the entry's own daily return divides by. Four points fix
what that leaves open.

1. **The first entry is charged.** The day before the first row holds nothing,
   so opening the first position costs its whole weight. Entries 28, 34 and 35
   already hold a position when their windows begin, and
   :func:`opened_in_window` charges it as opened on the first day.
2. **A position is resized every day.** A change in weight is what an account
   held at a constant gross would trade. ``w[t−1]`` is yesterday's target rather
   than what it drifted to.
3. **A futures roll is two sides**, one to close the old contract and one to
   open the new. The strips of Entries 34, 35 and 36 hold a column per
   contract, so the roll is a change in weight like any other. Entry 28 reads
   two continuous series that name no contract, so :func:`vx_against_es` charges
   its rolls separately, on an assumed calendar.
4. **A position opened at the open and closed at the close is two sides a day.**

Each row keeps the denominator its entry's daily return uses. Entries 12 and
46 divide by 30 slots and Entry 18 by 10 whether or not every slot is filled,
so they pay on the slots that traded.

**What it leaves out.** No row pays to borrow the shares it sells short, and
none pays market impact. A cost above 5 bp a side lowers every figure here.

Every figure is exploratory. Each span was read by the entry that reproduced
the book on it, so none of these is evidence out of sample. Nothing here
computes on a day outside those spans.

Run it with ``uv run python -m chan.after_costs``.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from numpy.typing import ArrayLike, NDArray

from chan import (
    aud_cad_johansen,
    buy_on_gap,
    calendar_spread_reversion,
    etf_cointegration,
    kalman_hedge,
    khandani_lo_book_two,
    opening_gap,
    pead,
    pead_rerun,
    price_spread,
    roll_momentum,
    vix_filter,
    vx_calendar_spread,
    vx_es,
)
from chan.khandani_lo import ONE_WAY_COST, TRADING_DAYS
from chan.matlab_helpers import moving_avg, moving_std, smartmean, smartstd_book_two
from chan.roll_returns import Strip, load_strip, roll_returns
from chan.series import load_panel

Array = NDArray[np.float64]

#: The months E-mini S&P 500 futures expire in. VX futures expire every month.
ES_ROLL_MONTHS = (3, 6, 9, 12)


def sharpe(daily: ArrayLike, ddof: int = 1) -> float:
    """``√252 · mean / std`` over the finite days, dividing by their count less ``ddof``."""
    values = np.asarray(daily, dtype=float)
    count = np.count_nonzero(np.isfinite(values))
    spread = smartstd_book_two(values) * np.sqrt(count / (count - ddof))
    return float(np.sqrt(TRADING_DAYS) * smartmean(values) / spread)


@dataclass(frozen=True)
class Charged:
    """One row: its daily returns before costs, and what it trades each day.

    ``traded`` is in units of the denominator ``daily`` divides by. ``ddof`` is
    1 where the entry's Sharpe ratio divides by n − 1, and 0 where it uses the
    second book's ``smartstd``, which divides by n.
    """

    daily: Array
    traded: Array
    ddof: int = 1

    def __post_init__(self) -> None:
        if self.daily.shape != self.traded.shape:
            raise ValueError("a row needs one traded figure for each day's return")
        if not np.isfinite(self.traded).all():
            raise ValueError("what a row trades must be finite on every day")
        if (self.traded[~np.isfinite(self.daily)] != 0).any():
            raise ValueError("a day with no return trades, so its cost would be skipped")

    @property
    def before(self) -> float:
        return sharpe(self.daily, self.ddof)

    @property
    def after(self) -> float:
        return self.after_at(ONE_WAY_COST)

    def after_at(self, one_way_cost: float) -> float:
        return sharpe(self.daily - one_way_cost * self.traded, self.ddof)

    @property
    def break_even(self) -> float:
        """The one-way cost at which the mean day earns nothing."""
        held = np.isfinite(self.daily)
        return float(self.daily[held].mean() / self.traded[held].mean())


def gross_weights(positions: ArrayLike) -> Array:
    """Each leg's dollars over the row's gross dollars, and 0 on a row that holds nothing."""
    dollars = np.nan_to_num(np.asarray(positions, dtype=float))
    gross = np.abs(dollars).sum(axis=1, keepdims=True)
    return np.divide(dollars, gross, out=np.zeros_like(dollars), where=gross > 0)


def weight_change(weights: Array, charge: Array | float = 1.0) -> Array:
    """``Σ|w[t] − w[t−1]|``, with the row before the first holding nothing.

    ``charge`` weights each cell's change, for a cost that differs by price.
    """
    flat = np.zeros((1, weights.shape[1]))
    return (np.abs(np.diff(weights, axis=0, prepend=flat)) * charge).sum(axis=1)


def round_trips(positions: ArrayLike, slots: int) -> Array:
    """Two sides a day on each position of ±1, over the ``slots`` the return divides by."""
    return 2 * np.abs(np.asarray(positions, dtype=float)).sum(axis=1) / slots


def kalman_pair(
    closes: pd.DataFrame, *, closes_late: int = 0, tick: float | None = None
) -> Charged:
    """Entry 32, the Kalman filter's hedge on EWA and EWC.

    ``closes_late`` holds each day's shares that many closes after the close
    that set them. The entry trades at the same close it reads, which is 0.
    ``tick`` charges half of one price step a side, on each fund's own price,
    instead of 5 bp.
    """
    result = kalman_hedge.kalman_hedge(closes)
    prices = closes[["EWA", "EWC"]].to_numpy(dtype=float)
    shares = result.trade.units[:, None] * np.column_stack(
        [-result.filter.slope, np.ones(len(prices))]
    )
    held = np.zeros_like(shares)
    held[closes_late:] = shares[: len(shares) - closes_late]
    weights = gross_weights(held * prices)
    charge = 1.0 if tick is None else tick / 2 / prices / ONE_WAY_COST
    return Charged(
        daily=price_spread.daily_returns(held * prices, prices),
        traded=weight_change(weights, charge),
    )


def johansen_triplet(closes: pd.DataFrame) -> Charged:
    """Entry 23, Example 2.8's linear mean reversion on EWA, EWC and IGE."""
    run = etf_cointegration.etf_cointegration(closes).strategy
    prices = closes[list(etf_cointegration.TRIPLET)].to_numpy(dtype=float)
    value = etf_cointegration.portfolio_value(prices, run.weights)
    with np.errstate(invalid="ignore", divide="ignore"):
        units = -(value - moving_avg(value, run.lookback)) / moving_std(value, run.lookback)
    positions = units[:, None] * run.weights[None, :] * prices
    return Charged(daily=run.daily, traded=weight_change(gross_weights(positions)))


def aud_cad(result: aud_cad_johansen.AudCad) -> Charged:
    """Entry 25, AUD.USD against CAD.USD, over the days it tests."""
    traded = weight_change(gross_weights(result.positions))
    return Charged(daily=result.test, traded=traded[result.training :])


def opened_in_window(weights: Array, traded: Array, first: int) -> Array:
    """``traded`` from row ``first`` on, paying there for the whole position it holds."""
    window = traded[first:].copy()
    window[0] = np.abs(weights[first]).sum()
    return window


def vx_es_rolls(days: pd.DatetimeIndex) -> NDArray[np.bool_]:
    """Which of VX and ES rolls on each day, by :func:`vx_against_es`'s calendar."""
    month = days.month.to_numpy()
    turns = np.concatenate([[False], month[1:] != month[:-1]])
    return np.column_stack([turns, turns & np.isin(month, ES_ROLL_MONTHS)])


def vx_against_es(legs: pd.DataFrame, *, rolls: bool = True) -> Charged:
    """Entry 28, VX against ES, over the days it tests.

    The save's two series are continuous and name no contract, so the day of a
    roll is not in the data. ``rolls`` charges two sides on a leg's weight on
    the first trading day of each month the leg expires in, which fixes how many
    rolls are paid for and not which day they fell on.
    """
    fitted, trade = vx_es.specification(legs)
    rows = vx_es.anchored(legs)
    contracts = trade.units[:, None] * np.array(
        [[fitted.hedge * vx_es.VX_POINT_VALUE, vx_es.ES_POINT_VALUE]]
    )
    weights = gross_weights(contracts * rows[[vx_es.VX, vx_es.ES]].to_numpy(dtype=float))
    traded = weight_change(weights)
    if rolls:
        traded = traded + 2 * (np.abs(weights) * vx_es_rolls(rows.index)).sum(axis=1)
    first = len(rows) - len(trade.daily)
    return Charged(daily=trade.daily, traded=opened_in_window(weights, traded, first))


def tu_on_the_roll(strip: Strip, *, rolls: bool = True) -> Charged:
    """Entry 36, TU traded on its lagged roll return, over its window.

    The position set on a row is held in the contract the next row earns on, so
    a change of contract closes one column and opens another. Without
    ``rolls`` only a change of position is charged.
    """
    result = roll_momentum.roll_momentum(strip)
    held = strip.contracts.columns.get_indexer(roll_momentum.held_contracts(strip.contracts))
    ahead = np.append(held[1:], held[-1])
    weights = np.zeros(strip.contracts.shape)
    rows = np.flatnonzero(ahead >= 0)
    weights[rows, ahead[rows]] = result.position[rows]
    traded = weight_change(weights if rolls else weights.sum(axis=1, keepdims=True))
    window = result.window
    return Charged(daily=result.daily[window], traded=traded[window], ddof=0)


def calendar_spread(run: calendar_spread_reversion.CalendarSpreadRun) -> Charged:
    """Entry 34's run S or Entry 35's B3, one contract against another a fixed gap away.

    The entries' return is the mean of the two legs', so each leg weighs a half.
    """
    weights = run.positions.to_numpy(dtype=float) / 2
    first = run.positions.index.get_loc(run.returns.index[0])
    traded = opened_in_window(weights, weight_change(weights), first)
    return Charged(
        daily=run.returns.to_numpy(dtype=float),
        traded=pd.Series(traded, run.positions.index[first:]).loc[run.returns.index].to_numpy(),
    )


def fstx_gap(result: opening_gap.OpeningGap) -> Charged:
    """Entry 40, the FSTX opening gap as the script runs it, in at the open and out at the close."""
    return Charged(daily=result.literal, traded=round_trips(result.positions[:, None], 1))


def gap_side(side: buy_on_gap.Side) -> Charged:
    """Entry 18, one side of the buy-on-gap rule."""
    return Charged(daily=side.daily, traded=round_trips(side.positions, buy_on_gap.TOP_N))


def half_a_tick(
    positions: Array,
    prices: Array,
    daily: Array,
    *,
    tick: float,
    slots: int,
    ddof: int = 1,
    exit_cost: float | None = None,
) -> Charged:
    """An open-to-close rule paying half of one price step at the open instead of 5 bp.

    US shares moved in eighths of a dollar until June 1997 and in sixteenths
    until January 2001. Half a step is half the narrowest spread a stock could
    then quote, taken on each stock's own price. The close pays the same, or
    ``exit_cost`` as a fraction of the position, since a closing auction fills
    every order at one price. ``.after`` reads the result.
    """
    held = positions != 0
    half = np.divide(tick / 2, prices, out=np.zeros_like(prices), where=held)
    out = half if exit_cost is None else exit_cost * held
    return Charged(daily=daily, traded=((half + out) / ONE_WAY_COST).sum(axis=1) / slots, ddof=ddof)


def gap_side_on_a_tick(
    side: buy_on_gap.Side, opens: pd.DataFrame, tick: float, exit_cost: float | None = None
) -> Charged:
    """Entry 18, one side, at :func:`half_a_tick`."""
    return half_a_tick(
        side.positions,
        opens.to_numpy(dtype=float),
        side.daily,
        tick=tick,
        slots=buy_on_gap.TOP_N,
        exit_cost=exit_cost,
    )


def drift_on_a_tick(
    run: pead.Drift, opens: pd.DataFrame, tick: float, exit_cost: float | None = None
) -> Charged:
    """Entry 12, or one run of Entry 46, at :func:`half_a_tick`. ``opens`` holds its stocks."""
    return half_a_tick(
        run.positions,
        opens.loc[run.days].to_numpy(dtype=float),
        run.daily,
        tick=tick,
        slots=pead.DENOMINATOR,
        ddof=0,
        exit_cost=exit_cost,
    )


def gap_under_vix(side: buy_on_gap.Side, kept: vix_filter.Filtered) -> Charged:
    """Entry 47, the buy side on the days its VIX filter keeps.

    The entry annualises over the kept days alone. :func:`with_idle_days` puts
    the days between them back.
    """
    rows = side.days.get_indexer(kept.kept_days)
    return Charged(daily=kept.filtered, traded=round_trips(side.positions[rows], buy_on_gap.TOP_N))


def with_idle_days(row: Charged, days: int) -> Charged:
    """``row`` over ``days`` calendar rows, the ones it leaves out earning and paying nothing."""
    idle = np.zeros(days - len(row.daily))
    return Charged(
        daily=np.concatenate([row.daily, idle]),
        traded=np.concatenate([row.traded, idle]),
        ddof=row.ddof,
    )


def drift(run: pead.Drift) -> Charged:
    """Entry 12, or one run of Entry 46, post-earnings drift from open to close."""
    return Charged(daily=run.daily, traded=round_trips(run.positions, pead.DENOMINATOR), ddof=0)


def reversal_open_to_close(opens: pd.DataFrame, closes: pd.DataFrame) -> Charged:
    """Entry 19, Example 4.4, whose weights sum to a gross of 1 on each day it trades."""
    run = khandani_lo_book_two.open_to_close(
        opens,
        closes,
        start=khandani_lo_book_two.WINDOW_START,
        end=khandani_lo_book_two.WINDOW_END,
    )
    gross = np.abs(np.nan_to_num(run.weights)).sum(axis=1)
    return Charged(daily=run.daily, traded=2 * gross)


def measure() -> dict[str, Charged]:
    """The fifteen rows, each from its entry's own committed sources."""
    pair = kalman_hedge.read_sources()[1]
    triplet = etf_cointegration.read_sources()[1]
    rates = aud_cad_johansen.read_sources()
    crosses = aud_cad_johansen.cross_rates(rates.audusd[1], rates.usdcad[1])
    crude = load_strip("CL")
    gaps = vix_filter.read_sources()
    stocks = gaps.stocks
    long = buy_on_gap.buy_on_gap(stocks["Open"], stocks["Low"], stocks["Close"])
    short = buy_on_gap.short_on_gap(stocks["Open"], stocks["High"], stocks["Close"])
    reruns = pead_rerun.committed_runs(pead_rerun.read_committed())
    panel = khandani_lo_book_two.SOURCE_FILE
    return {
        "Entry 19, Example 4.4": reversal_open_to_close(
            load_panel(panel, field="Open")[1], load_panel(panel)[1]
        ),
        "Entry 32, Kalman EWA and EWC": kalman_pair(pair),
        "Entry 36, TU on the roll": tu_on_the_roll(load_strip("TU")),
        "Entry 18, short on gap": gap_side(short),
        "Entry 46, drift run B1": drift(reruns["B1"]),
        "Entry 25, AUD.USD and CAD.USD": aud_cad(aud_cad_johansen.aud_cad(crosses)),
        "Entry 18, buy on gap": gap_side(long),
        "Entry 12, drift": drift(pead.guarded_drift()[2]),
        "Entry 35, VX B3": calendar_spread(
            vx_calendar_spread.vx_calendar_spread(load_strip("VX").contracts).rows["B3"]
        ),
        "Entry 40, FSTX": fstx_gap(opening_gap.opening_gap(opening_gap.read_sources()[1])),
        "Entry 47, buy on gap under VIX": gap_under_vix(
            long, vix_filter.vix_filters(gaps).buy_on_gap
        ),
        "Entry 28, VX against ES": vx_against_es(vx_es.read_legs()[1]),
        "Entry 23, EWA, EWC and IGE": johansen_triplet(triplet),
        "Entry 46, drift run A_U": drift(reruns["A_U"]),
        "Entry 34, CL calendar spread": calendar_spread(
            calendar_spread_reversion.run_spread(
                crude.contracts,
                roll_returns(crude.contracts),
                start=calendar_spread_reversion.START,
            )
        ),
    }


def report(rows: dict[str, Charged]) -> None:
    """Print each row before and after costs, what it trades, and its break-even cost."""
    print(f"Sharpe ratios before and after {ONE_WAY_COST * 1e4:.0f} bp a side")
    print(f"  {'Row':<32} {'Days':>5} {'Before':>9} {'After':>8} {'Traded':>8} {'Break-even':>11}")
    for name, row in rows.items():
        print(
            f"  {name:<32} {len(row.daily):>5} {row.before:>9.6f} {row.after:>8.4f} "
            f"{row.traded.mean():>8.4f} {row.break_even * 1e4:>8.2f} bp"
        )
    print("  Traded is the mean day's sides as a fraction of gross.")
    print("  Exploratory. Each span was already read by the entry that measured it.")


def main() -> None:
    report(measure())


if __name__ == "__main__":
    main()
