"""
Rate limiting utilities for WorldQuant Brain API.

Consolidates the duplicated rate limiting patterns found in:
- stone_age/python/pre_consultant/promising_alpha_miner.py (RateLimiter class)
- stone_age/python/pre_consultant/improved_alpha_expression_miner.py (rate_limit_wait)
- generation_one/*/alpha_orchestrator.py
"""

import logging
import threading
import time
from datetime import datetime, timedelta
from time import sleep
from typing import Optional

logger = logging.getLogger(__name__)


class RateLimiter:
    """
    Thread-safe rate limiter using a sliding window.

    Tracks request timestamps and blocks when the limit is reached
    within the configured time window.
    """

    def __init__(self, max_requests: int = 10, time_window: int = 60):
        """
        Args:
            max_requests: Maximum number of requests allowed in the time window.
            time_window: Time window in seconds.
        """
        self.max_requests = max_requests
        self.time_window = time_window
        self._requests: list = []
        self._lock = threading.Lock()

    def can_make_request(self) -> bool:
        """
        Check if a request can be made and record it if so.

        Returns:
            True if the request is allowed, False if rate limited.
        """
        now = datetime.now()
        cutoff = now - timedelta(seconds=self.time_window)

        with self._lock:
            self._requests = [t for t in self._requests if t > cutoff]
            if len(self._requests) < self.max_requests:
                self._requests.append(now)
                return True
            return False

    def wait_for_slot(self, poll_interval: float = 1.0) -> None:
        """
        Block until a request slot is available.

        Args:
            poll_interval: Seconds between checks.
        """
        while not self.can_make_request():
            sleep(poll_interval)

    def wait_between_requests(self, min_delay: float = 1.0) -> None:
        """
        Simple delay-based rate limiting (non-sliding-window).

        Useful for sequential request patterns where you just want
        a minimum gap between requests.

        Args:
            min_delay: Minimum seconds between requests.
        """
        with self._lock:
            if self._requests:
                last_request = self._requests[-1]
                elapsed = (datetime.now() - last_request).total_seconds()
                if elapsed < min_delay:
                    wait_time = min_delay - elapsed
                    logger.debug(f"Rate limiting: waiting {wait_time:.1f}s")
                    sleep(wait_time)
            self._requests.append(datetime.now())

    @property
    def current_count(self) -> int:
        """Number of requests in the current window."""
        cutoff = datetime.now() - timedelta(seconds=self.time_window)
        with self._lock:
            self._requests = [t for t in self._requests if t > cutoff]
            return len(self._requests)
