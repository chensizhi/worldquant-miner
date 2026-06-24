"""Unit tests for AlphaQualityMonitor."""

import time

import numpy as np
import pytest

from generation_two.evolution.alpha_quality_monitor import (
    AlphaPerformanceRecord,
    AlphaQualityMonitor,
)


@pytest.fixture
def monitor():
    return AlphaQualityMonitor(monitoring_window=30)


class TestAlphaPerformanceRecord:
    def test_fields(self):
        r = AlphaPerformanceRecord(
            timestamp=time.time(), sharpe=1.5, fitness=0.8, returns=0.02
        )
        assert r.sharpe == 1.5
        assert r.turnover is None


class TestAlphaQualityMonitor:
    def test_track_alpha(self, monitor):
        monitor.track_alpha("alpha1", {"sharpe": 1.0, "fitness": 0.5, "returns": 0.01})
        assert "alpha1" in monitor.alpha_history
        assert len(monitor.alpha_history["alpha1"]) == 1

    def test_track_multiple(self, monitor):
        for i in range(5):
            monitor.track_alpha("a", {"sharpe": 1.0 + i * 0.1, "fitness": 0.5, "returns": 0.01})
        assert len(monitor.alpha_history["a"]) == 5

    def test_detect_degradation_insufficient_data(self, monitor):
        monitor.track_alpha("a", {"sharpe": 1.0, "fitness": 0.5, "returns": 0.01})
        assert monitor.detect_degradation("a") is False

    def test_detect_degradation_no_alpha(self, monitor):
        assert monitor.detect_degradation("nonexistent") is False

    def test_detect_degradation_true(self, monitor):
        # Add older high-performing records
        for i in range(15):
            monitor.track_alpha("a", {"sharpe": 2.0, "fitness": 0.9, "returns": 0.05})
        # Add recent degraded records
        for i in range(10):
            monitor.track_alpha("a", {"sharpe": 0.5, "fitness": 0.2, "returns": 0.01})
        assert monitor.detect_degradation("a") is True

    def test_detect_degradation_false_stable(self, monitor):
        for i in range(25):
            monitor.track_alpha("a", {"sharpe": 1.5, "fitness": 0.7, "returns": 0.03})
        assert monitor.detect_degradation("a") is False

    def test_health_score_new_alpha(self, monitor):
        score = monitor.get_alpha_health_score("new")
        assert score == 1.0

    def test_health_score_insufficient_data(self, monitor):
        monitor.track_alpha("a", {"sharpe": 1.0, "fitness": 0.5, "returns": 0.01})
        assert monitor.get_alpha_health_score("a") == 1.0

    def test_health_score_range(self, monitor):
        for i in range(20):
            monitor.track_alpha("a", {"sharpe": 1.0 + np.random.randn() * 0.1, "fitness": 0.5, "returns": 0.01})
        score = monitor.get_alpha_health_score("a")
        assert 0.0 <= score <= 1.0

    def test_get_alpha_statistics(self, monitor):
        for i in range(5):
            monitor.track_alpha("a", {"sharpe": 1.0 + i * 0.1, "fitness": 0.5, "returns": 0.02})
        stats = monitor.get_alpha_statistics("a")
        assert stats is not None
        assert stats["num_records"] == 5
        assert stats["avg_sharpe"] > 0

    def test_get_alpha_statistics_none(self, monitor):
        assert monitor.get_alpha_statistics("nonexistent") is None

    def test_get_alpha_statistics_empty_history(self, monitor):
        monitor.alpha_history["empty"] = []
        assert monitor.get_alpha_statistics("empty") is None

    def test_get_all_alpha_ids(self, monitor):
        monitor.track_alpha("a1", {"sharpe": 1.0, "fitness": 0.5, "returns": 0.01})
        monitor.track_alpha("a2", {"sharpe": 1.5, "fitness": 0.7, "returns": 0.02})
        ids = monitor.get_all_alpha_ids()
        assert "a1" in ids
        assert "a2" in ids

    def test_remove_alpha(self, monitor):
        monitor.track_alpha("a", {"sharpe": 1.0, "fitness": 0.5, "returns": 0.01})
        monitor.remove_alpha("a")
        assert "a" not in monitor.alpha_history

    def test_remove_nonexistent(self, monitor):
        monitor.remove_alpha("nonexistent")  # should not raise
