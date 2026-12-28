"""The charge ``chan.after_costs`` puts on the ranking rows, on positions small enough to add up.

Each row's own figure is pinned in its entry's test file, on that entry's
vintage. What is tested here is the charge itself.
"""

from __future__ import annotations

import numpy as np
import pytest

from chan import after_costs
from chan.after_costs import Charged, gross_weights, round_trips, weight_change
from chan.khandani_lo import ONE_WAY_COST, plain_sharpe


class TestTheWeights:
    def test_each_leg_is_its_dollars_over_the_gross(self) -> None:
        weights = gross_weights([[30.0, -10.0], [0.0, 0.0], [np.nan, np.nan]])
        assert weights.tolist() == [[0.75, -0.25], [0.0, 0.0], [0.0, 0.0]]

    def test_the_first_entry_a_reversal_and_the_exit_are_charged(self) -> None:
        """Open one unit of gross, hold it, reverse it, close it: 1, 0, 2 and 1 sides."""
        weights = gross_weights([[3.0, -1.0], [6.0, -2.0], [-3.0, 1.0], [0.0, 0.0]])
        assert weight_change(weights).tolist() == [1.0, 0.0, 2.0, 1.0]

    def test_a_roll_is_two_sides(self) -> None:
        """The same position moved from one contract's column to the next."""
        assert weight_change(np.array([[1.0, 0.0], [0.0, 1.0]])).tolist() == [1.0, 2.0]

    def test_an_open_to_close_position_is_two_sides_of_its_slot(self) -> None:
        assert round_trips([[1.0, -1.0, 0.0], [0.0, 0.0, 0.0]], 10).tolist() == [0.4, 0.0]


class TestTheCharge:
    def test_five_basis_points_leave_each_days_return(self) -> None:
        daily = np.array([0.01, -0.002, 0.004])
        traded = np.array([1.0, 0.0, 2.0])
        row = Charged(daily=daily, traded=traded)
        assert ONE_WAY_COST == 0.0005
        assert row.before == pytest.approx(plain_sharpe(daily))
        assert row.after == pytest.approx(plain_sharpe(np.array([0.0095, -0.002, 0.003])))

    def test_at_the_break_even_cost_the_sharpe_ratio_is_zero(self) -> None:
        row = Charged(daily=np.array([0.01, -0.002, 0.004]), traded=np.array([1.0, 0.0, 2.0]))
        assert row.break_even == pytest.approx(0.004)
        assert row.after_at(row.break_even) == pytest.approx(0, abs=1e-12)

    def test_a_day_with_no_return_is_skipped(self) -> None:
        """The second book's ``smartstd`` skips a day that held nothing, and divides by n."""
        row = Charged(
            daily=np.array([np.nan, 0.01, -0.004]), traded=np.array([0.0, 1.0, 1.0]), ddof=0
        )
        assert row.after == pytest.approx(after_costs.sharpe([0.0095, -0.0045], ddof=0))

    @pytest.mark.parametrize(
        ("traded", "message"),
        [
            ([1.0], "one traded figure"),
            ([np.nan, 1.0], "finite"),
            ([1.0, 1.0], "cost would be skipped"),
        ],
    )
    def test_a_cost_that_could_go_missing_is_refused(self, traded: list, message: str) -> None:
        with pytest.raises(ValueError, match=message):
            Charged(daily=np.array([np.nan, 0.01]), traded=np.array(traded))


def test_the_report_labels_every_row_exploratory(capsys: pytest.CaptureFixture[str]) -> None:
    row = Charged(daily=np.array([0.01, -0.002, 0.004]), traded=np.array([1.0, 0.0, 2.0]))
    after_costs.report({"a row": row})
    out = capsys.readouterr().out
    assert "before and after 5 bp a side" in out and "40.00 bp" in out
    assert "Exploratory." in out
