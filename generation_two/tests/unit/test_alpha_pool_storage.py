"""Unit tests for AlphaPoolStorage and PerformanceTracker (mini-quant)."""

import os
import sys

import pytest

# mini-quant is a separate package; add to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", "mini-quant"))

from alpha_pool_storage import AlphaPoolStorage, PerformanceTracker


class TestPerformanceTracker:
    def test_track(self):
        tracker = PerformanceTracker()
        tracker.track("a1", {"sharpe": 1.5})
        assert "a1" in tracker.metrics
        assert len(tracker.metrics["a1"]) == 1
        assert tracker.metrics["a1"][0]["sharpe"] == 1.5

    def test_track_multiple(self):
        tracker = PerformanceTracker()
        tracker.track("a1", {"sharpe": 1.5})
        tracker.track("a1", {"sharpe": 2.0})
        assert len(tracker.metrics["a1"]) == 2


@pytest.fixture
def storage(tmp_path):
    db_path = os.path.join(tmp_path, "test_pool.db")
    return AlphaPoolStorage(db_path=db_path)


class TestAlphaPoolStorage:
    def test_add_alpha(self, storage):
        storage.add_alpha("a1", "ts_rank(close, 20)")
        assert "a1" in storage.active_alphas

    def test_get_alpha_from_memory(self, storage):
        storage.add_alpha("a1", "ts_rank(close, 20)", metadata={"region": "USA"})
        alpha = storage.get_alpha("a1")
        assert alpha is not None
        assert alpha["expression"] == "ts_rank(close, 20)"
        assert alpha["metadata"]["region"] == "USA"

    def test_get_alpha_from_db(self, storage):
        storage.add_alpha("a1", "ts_rank(close, 20)")
        storage.active_alphas.clear()
        alpha = storage.get_alpha("a1")
        assert alpha is not None
        assert alpha["expression"] == "ts_rank(close, 20)"

    def test_get_alpha_nonexistent(self, storage):
        assert storage.get_alpha("nonexistent") is None

    def test_deactivate_alpha(self, storage):
        storage.add_alpha("a1", "ts_rank(close, 20)")
        storage.deactivate_alpha("a1")
        assert "a1" not in storage.active_alphas

    def test_calculate_composite_score(self, storage):
        alpha = {
            "avg_sharpe": 2.0,
            "num_regions": 5,
            "worst_drawdown": -0.05,
        }
        score = storage.calculate_composite_score(alpha)
        assert 0 < score <= 1.0

    def test_calculate_composite_score_zero(self, storage):
        alpha = {"avg_sharpe": 0, "num_regions": 0, "worst_drawdown": 0}
        score = storage.calculate_composite_score(alpha)
        assert score >= 0

    def test_select_alphas_empty(self, storage):
        alphas = storage.select_alphas_for_trading()
        assert alphas == []

    def test_select_alphas_with_data(self, storage):
        storage.add_alpha("a1", "ts_rank(close, 20)")
        storage.add_alpha("a2", "zscore(volume)")
        alphas = storage.select_alphas_for_trading(limit=5)
        assert len(alphas) == 2
