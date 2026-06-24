"""Unit tests for SimulationCounter."""

import os
import tempfile

import pytest

from generation_two.core.simulation_counter import SimulationCounter


@pytest.fixture
def counter(tmp_path):
    db_path = os.path.join(tmp_path, "test_counter.db")
    return SimulationCounter(db_path=db_path)


class TestSimulationCounter:
    def test_initial_count_zero(self, counter):
        assert counter.get_today_count() == 0

    def test_increment_count(self, counter):
        result = counter.increment_count()
        assert result["count"] == 1
        assert result["can_simulate"] is True
        assert result["limit_reached"] is False

    def test_multiple_increments(self, counter):
        for _ in range(5):
            counter.increment_count()
        assert counter.get_today_count() == 5

    def test_can_simulate_true(self, counter):
        assert counter.can_simulate() is True

    def test_get_status(self, counter):
        status = counter.get_status()
        assert status["count"] == 0
        assert status["limit"] == 5000
        assert status["remaining"] == 5000
        assert status["can_simulate"] is True

    def test_get_status_after_increment(self, counter):
        counter.increment_count()
        status = counter.get_status()
        assert status["count"] == 1
        assert status["remaining"] == 4999

    def test_warning_threshold(self, counter):
        # Simulate approaching the warning threshold
        result = counter.increment_count()
        assert result["warning_needed"] is False

    def test_est_date_format(self, counter):
        date_str = counter.get_est_date()
        assert len(date_str) == 10  # YYYY-MM-DD
        parts = date_str.split("-")
        assert len(parts) == 3
        assert len(parts[0]) == 4
