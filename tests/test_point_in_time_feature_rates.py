"""Outcome eligibility regressions for expected-risk feature histories."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.features.build_analytical_feature_layer import (
    GLOBAL_PRIORS,
    SMOOTHING_STRENGTH,
    _compute_entity_prior_rates,
)


def _history() -> pd.DataFrame:
    return pd.DataFrame({
        "order_id":[1,2,3,4,5],
        "seller_id":[10,10,10,10,20],
        "order_date":pd.to_datetime(["2025-01-01","2025-01-15","2025-03-02","2025-03-03","2025-03-03"]),
        "refund_flag":[1,0,1,0,0],
        "dispute_flag":[0,1,0,0,0],
        "chargeback_flag":[0,1,0,0,0],
    })


def test_outcomes_enter_only_after_maturation_and_entities_stay_separate() -> None:
    out = _compute_entity_prior_rates(_history(), "seller_id", "seller", 60).set_index("order_id")
    assert out.loc[1,"seller_prior_orders"] == 0
    assert out.loc[2,"seller_prior_orders"] == 0
    # Exactly 60 days after Jan 1: its completed outcome becomes eligible.
    assert out.loc[3,"seller_prior_orders"] == 1
    assert out.loc[4,"seller_prior_orders"] == 1
    assert out.loc[5,"seller_prior_orders"] == 0
    expected = (1 + SMOOTHING_STRENGTH*GLOBAL_PRIORS["refund_flag"])/(1+SMOOTHING_STRENGTH)
    assert np.isclose(out.loc[3,"seller_prior_refund_flag_rate"], expected)


def test_recent_and_future_outcome_changes_cannot_rewrite_an_earlier_feature() -> None:
    original = _history()
    changed = original.copy()
    changed.loc[changed.order_id.isin([2,3,4]), ["refund_flag","dispute_flag","chargeback_flag"]] = 1
    a = _compute_entity_prior_rates(original,"seller_id","seller",60).set_index("order_id")
    b = _compute_entity_prior_rates(changed,"seller_id","seller",60).set_index("order_id")
    pd.testing.assert_series_equal(a.loc[3],b.loc[3])


def test_order_independent_same_timestamp_history_and_zero_lag_current_exclusion() -> None:
    frame = _history()
    frame.loc[frame.order_id.eq(2),"order_date"] = pd.Timestamp("2025-01-01")
    out = _compute_entity_prior_rates(frame,"seller_id","seller",0).set_index("order_id")
    assert out.loc[1,"seller_prior_orders"] == 0
    assert out.loc[2,"seller_prior_orders"] == 0
    assert out.loc[3,"seller_prior_orders"] == 2
    shuffled = _compute_entity_prior_rates(frame.sample(frac=1,random_state=1),"seller_id","seller",0).set_index("order_id")
    pd.testing.assert_frame_equal(out.sort_index(),shuffled.sort_index())


def test_negative_maturation_lag_rejected() -> None:
    with pytest.raises(ValueError,match="non-negative"):
        _compute_entity_prior_rates(_history(),"seller_id","seller",-1)
