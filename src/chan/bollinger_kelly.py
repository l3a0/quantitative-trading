"""How many dollars to put behind the Bollinger band's unit, by the Kelly criterion.

:mod:`chan.bollinger` holds at most one unit and leaves the unit's size open. The Kelly
criterion sizes it: the leverage that grows capital fastest, ``m / s²``, which
:func:`chan.kelly_leverage.annualised_moments` already computes. This module applies it to
the band's daily returns for ``blog/bollinger-band-lessons.md`` and asks what a fraction of
it would have cost in drawdown.

**The specification.** The returns are the band's 1,480 daily returns on Chan's file, before
trading and borrowing costs. The risk-free rate is zero, because ``bollinger.m``'s Sharpe
ratio subtracts none. A leverage ``f`` earns ``f`` times each day's return and compounds, so
the position is reset to ``f`` times capital every day. The drawdown is
:func:`chan.matlab_helpers.calculate_max_dd`'s.

Every result here is exploratory. The leverage is computed from the days it is then run on,
and the rule's 20-day lookback was tuned on them too, so nothing here says what size to trade.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
import pandas as pd

from chan.kelly_leverage import annualised_moments
from chan.khandani_lo_book_two import compounded_apr
from chan.matlab_helpers import calculate_max_dd

#: The normal distribution's two-sided 95 percent point.
Z_95 = 1.96


@dataclass(frozen=True)
class KellySize:
    """The full Kelly leverage of a daily return series, and how loosely the data pins it.

    ``standard_error`` carries the uncertainty in the mean alone. It treats the days as
    independent and the variance as known, so the true uncertainty is larger.
    """

    mean: float
    deviation: float
    leverage: float
    standard_error: float

    @property
    def low(self) -> float:
        return self.leverage - Z_95 * self.standard_error

    @property
    def high(self) -> float:
        return self.leverage + Z_95 * self.standard_error


@dataclass(frozen=True)
class Levered:
    """A daily return series run at a constant leverage."""

    leverage: float
    growth: float
    drawdown: float


def kelly_size(daily: np.ndarray) -> KellySize:
    """``m / s²`` with no risk-free rate, and the standard error the mean gives it."""
    leverage = annualised_moments(pd.Series(daily), risk_free=0.0).leverage
    mean, deviation = float(np.mean(daily)), float(np.std(daily, ddof=1))
    # The mean's standard error is s / √n, and the leverage is the mean over s².
    standard_error = 1 / (deviation * math.sqrt(len(daily)))
    return KellySize(mean, deviation, leverage, standard_error)


def levered(daily: np.ndarray, leverage: float) -> Levered:
    """The compounded growth per year and the deepest drawdown at ``leverage``.

    A leverage at which some day loses all the capital is refused, because nothing is left
    to compound after it.
    """
    returns = leverage * np.asarray(daily, dtype=float)
    if (returns <= -1).any():
        raise ValueError(f"a leverage of {leverage:g} loses all the capital in one day")
    drawdown, _ = calculate_max_dd(np.cumprod(1 + returns) - 1)
    return Levered(leverage, compounded_apr(returns), drawdown)


def chance_of_falling_to(remaining: float, fraction: float) -> float:
    """The chance capital ever falls to ``remaining`` of its start at ``fraction`` of Kelly.

    With returns that follow a random walk of known mean and variance, log capital at a
    fraction ``c`` of Kelly drifts at ``c(2 − c)·m²/(2s²)`` with variance ``c²·m²/s²``. A
    walk with drift ``g`` and variance ``v`` ever reaches ``ln x`` below its start with
    chance ``exp(2g·ln x / v)``, which is ``x^(2/c − 1)``. From twice Kelly up the drift is
    not positive, and the chance is 1.
    """
    if not 0 < remaining < 1:
        raise ValueError("remaining is a share of the starting capital, between 0 and 1")
    if fraction <= 0:
        raise ValueError("fraction is a positive share of the Kelly leverage")
    return 1.0 if fraction >= 2 else remaining ** (2 / fraction - 1)


def largest_within(daily: np.ndarray, limit: float) -> float:
    """The largest leverage whose deepest drawdown on ``daily`` is no deeper than ``limit``.

    The drawdown deepens as the leverage rises, so bisection finds it. ``limit`` is a
    positive share, 0.2 for a fall of 20 percent.
    """
    if not 0 < limit < 1:
        raise ValueError("limit is a share of capital, between 0 and 1")
    worst = float(np.min(daily))
    if worst >= 0:
        raise ValueError("a series with no losing day has no drawdown to limit")
    low, high = 0.0, limit / -worst
    for _ in range(60):
        middle = (low + high) / 2
        if -levered(daily, middle).drawdown <= limit:
            low = middle
        else:
            high = middle
    return low
