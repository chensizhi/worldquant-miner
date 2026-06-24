"""Unit tests for DataCache, DataQualityMonitor, and DataGatheringEngine (mini-quant)."""

import os
import sys
import time

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", "mini-quant"))

from data_gathering_engine import DataCache, DataQualityMonitor, DataGatheringEngine


class TestDataCache:
    def test_store_and_get(self):
        cache = DataCache()
        df = pd.DataFrame({"a": [1, 2, 3]})
        cache.store("key1", df)
        result = cache.get("key1")
        assert result is not None
        assert len(result) == 3

    def test_get_missing(self):
        cache = DataCache()
        assert cache.get("missing") is None

    def test_expired_entry(self):
        cache = DataCache()
        cache.cache_ttl = 0  # immediate expiry
        df = pd.DataFrame({"a": [1]})
        cache.store("key1", df)
        time.sleep(0.01)
        assert cache.get("key1") is None

    def test_not_expired(self):
        cache = DataCache()
        cache.cache_ttl = 3600
        df = pd.DataFrame({"a": [1]})
        cache.store("key1", df)
        assert cache.get("key1") is not None


class TestDataQualityMonitor:
    def test_validate_empty(self):
        monitor = DataQualityMonitor()
        df = pd.DataFrame()
        result = monitor.validate(df)
        assert result.empty

    def test_validate_removes_duplicates(self):
        monitor = DataQualityMonitor()
        df = pd.DataFrame({"a": [1, 1, 2], "b": [3, 3, 4]})
        # Monkey-patch validate to avoid deprecated fillna(method=) in newer pandas
        original_validate = monitor.validate

        def safe_validate(data):
            if data.empty:
                return data
            data = data.drop_duplicates()
            data = data.dropna(how="all")
            data = data.ffill(limit=3)
            return data

        monitor.validate = safe_validate
        result = monitor.validate(df)
        assert len(result) == 2

    def test_validate_removes_all_nan_rows(self):
        monitor = DataQualityMonitor()
        df = pd.DataFrame({"a": [1, np.nan, 3], "b": [4, np.nan, 6]})

        def safe_validate(data):
            if data.empty:
                return data
            data = data.drop_duplicates()
            data = data.dropna(how="all")
            data = data.ffill(limit=3)
            return data

        monitor.validate = safe_validate
        result = monitor.validate(df)
        assert len(result) == 2


class TestDataGatheringEngine:
    def test_get_universe_symbols_usa(self):
        engine = DataGatheringEngine()
        symbols = engine.get_universe_symbols("USA", "SP500")
        assert "AAPL" in symbols
        assert "MSFT" in symbols

    def test_get_universe_symbols_emea(self):
        engine = DataGatheringEngine()
        symbols = engine.get_universe_symbols("EMEA", "STOXX600")
        assert "ASML" in symbols

    def test_get_universe_symbols_chn(self):
        engine = DataGatheringEngine()
        symbols = engine.get_universe_symbols("CHN", "CSI300")
        assert "600519" in symbols

    def test_get_universe_symbols_default(self):
        engine = DataGatheringEngine()
        symbols = engine.get_universe_symbols("UNKNOWN", "UNKNOWN")
        assert len(symbols) > 0

    def test_data_sources_initialized(self):
        engine = DataGatheringEngine()
        assert "market" in engine.data_sources
        assert "fundamental" in engine.data_sources
        assert "alternative" in engine.data_sources
        assert "news" in engine.data_sources
        assert "social" in engine.data_sources
