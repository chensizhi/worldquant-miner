"""Unit tests for RetryHandler, RetryConfig, and RetryStrategy."""

import pytest

from generation_two.core.utils.retry_handler import (
    RetryConfig,
    RetryHandler,
    RetryStrategy,
)


class TestRetryConfig:
    def test_defaults(self):
        cfg = RetryConfig()
        assert cfg.max_retries == 3
        assert cfg.strategy == RetryStrategy.EXPONENTIAL
        assert cfg.base_delay == 1.0

    def test_to_dict(self):
        cfg = RetryConfig(max_retries=5, strategy=RetryStrategy.LINEAR)
        d = cfg.to_dict()
        assert d["max_retries"] == 5
        assert d["strategy"] == "linear"
        assert d["has_custom_delay"] is False

    def test_from_dict(self):
        d = {"max_retries": 2, "strategy": "fibonacci", "base_delay": 0.5}
        cfg = RetryConfig.from_dict(d)
        assert cfg.max_retries == 2
        assert cfg.strategy == RetryStrategy.FIBONACCI
        assert cfg.base_delay == 0.5


class TestRetryHandler:
    def test_linear_delay(self):
        cfg = RetryConfig(strategy=RetryStrategy.LINEAR, base_delay=2.0)
        handler = RetryHandler(cfg)
        assert handler.calculate_delay(0) == 2.0
        assert handler.calculate_delay(1) == 2.0
        assert handler.calculate_delay(5) == 2.0

    def test_exponential_delay(self):
        cfg = RetryConfig(
            strategy=RetryStrategy.EXPONENTIAL, base_delay=0.1, multiplier=2.0
        )
        handler = RetryHandler(cfg)
        assert handler.calculate_delay(0) == pytest.approx(0.1)
        assert handler.calculate_delay(1) == pytest.approx(0.2)
        assert handler.calculate_delay(2) == pytest.approx(0.4)

    def test_fibonacci_delay(self):
        cfg = RetryConfig(strategy=RetryStrategy.FIBONACCI, base_delay=1.0)
        handler = RetryHandler(cfg)
        assert handler.calculate_delay(0) == 1.0
        assert handler.calculate_delay(1) == 1.0
        assert handler.calculate_delay(2) == 2.0
        assert handler.calculate_delay(3) == 3.0

    def test_max_delay_cap(self):
        cfg = RetryConfig(
            strategy=RetryStrategy.EXPONENTIAL,
            base_delay=10.0,
            multiplier=10.0,
            max_delay=50.0,
        )
        handler = RetryHandler(cfg)
        assert handler.calculate_delay(5) == 50.0

    def test_custom_delay(self):
        cfg = RetryConfig(
            strategy=RetryStrategy.CUSTOM,
            custom_delay_func=lambda attempt: attempt * 0.5,
        )
        handler = RetryHandler(cfg)
        assert handler.calculate_delay(4) == 2.0

    def test_execute_success_no_retry(self):
        handler = RetryHandler(RetryConfig(max_retries=3, base_delay=0.0))
        result = handler.execute_with_retry(lambda: 42)
        assert result == 42

    def test_execute_retries_then_succeeds(self):
        call_count = {"n": 0}

        def flaky():
            call_count["n"] += 1
            if call_count["n"] < 3:
                raise ValueError("fail")
            return "ok"

        handler = RetryHandler(RetryConfig(max_retries=5, base_delay=0.0))
        result = handler.execute_with_retry(flaky)
        assert result == "ok"
        assert call_count["n"] == 3

    def test_execute_all_retries_fail(self):
        handler = RetryHandler(RetryConfig(max_retries=2, base_delay=0.0))

        with pytest.raises(ValueError, match="always fail"):
            handler.execute_with_retry(lambda: (_ for _ in ()).throw(ValueError("always fail")))

    def test_callbacks(self):
        retry_log = []
        success_log = []
        handler = RetryHandler(RetryConfig(max_retries=3, base_delay=0.0))

        call_count = {"n": 0}

        def flaky():
            call_count["n"] += 1
            if call_count["n"] < 2:
                raise ValueError("temp")
            return "done"

        handler.execute_with_retry(
            flaky,
            on_retry=lambda attempt, err: retry_log.append(attempt),
            on_success=lambda r: success_log.append(r),
        )
        assert len(retry_log) >= 1
        assert success_log == ["done"]

    def test_stats(self):
        handler = RetryHandler(RetryConfig(max_retries=1, base_delay=0.0))
        handler.execute_with_retry(lambda: True)
        stats = handler.get_stats()
        assert stats["total_attempts"] >= 1

    def test_update_config(self):
        handler = RetryHandler()
        new_cfg = RetryConfig(max_retries=10)
        handler.update_config(new_cfg)
        assert handler.config.max_retries == 10

    def test_reset_stats(self):
        handler = RetryHandler(RetryConfig(base_delay=0.0))
        handler.execute_with_retry(lambda: True)
        handler.reset_stats()
        assert handler.get_stats()["total_attempts"] == 0

    def test_should_retry_max_reached(self):
        handler = RetryHandler(RetryConfig(max_retries=2))
        assert handler.should_retry(Exception("x"), attempt=2) is False
        assert handler.should_retry(Exception("x"), attempt=0) is True
