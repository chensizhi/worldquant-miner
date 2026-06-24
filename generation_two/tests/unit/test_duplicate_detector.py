"""Unit tests for DuplicateDetector (ollama module)."""

import os

import pytest

from generation_two.ollama.duplicate_detector import DuplicateDetector, ExpressionSignature


@pytest.fixture
def detector(tmp_path):
    db_path = os.path.join(tmp_path, "test_dup.db")
    return DuplicateDetector(db_path=db_path)


class TestExpressionSignature:
    def test_fields(self):
        sig = ExpressionSignature(
            template="ts_rank(close, 20)",
            normalized="ts_rank(close,20)",
            hash="abc",
            operators={"ts_rank"},
            structure_hash="def",
        )
        assert sig.template == "ts_rank(close, 20)"
        assert "ts_rank" in sig.operators


class TestDuplicateDetector:
    def test_normalize_expression(self, detector):
        result = detector.normalize_expression("  TS_Rank( Close , 20 ) ")
        assert " " not in result
        assert result == "ts_rank(close,20)"

    def test_extract_structure(self, detector):
        structure = detector.extract_structure("ts_rank(close, 20)")
        assert "close" not in structure
        assert "20" not in structure
        assert "ts_rank" in structure

    def test_create_signature(self, detector):
        sig = detector.create_signature("ts_rank(close, 20)")
        assert isinstance(sig, ExpressionSignature)
        assert sig.hash is not None
        assert "ts_rank" in sig.operators

    def test_is_duplicate_false_initial(self, detector):
        assert detector.is_duplicate("ts_rank(close, 20)") is False

    def test_register_then_duplicate(self, detector):
        detector.register_expression("ts_rank(close, 20)", "USA")
        assert detector.is_duplicate("ts_rank(close, 20)") is True

    def test_different_expressions_not_duplicate(self, detector):
        detector.register_expression("ts_rank(close, 20)", "USA")
        assert detector.is_duplicate("zscore(volume)") is False

    def test_memory_cache(self, detector):
        detector.register_expression("ts_rank(close, 20)", "USA")
        sig = detector.create_signature("ts_rank(close, 20)")
        assert sig.hash in detector._memory_cache

    def test_get_avoidance_context_empty(self, detector):
        ctx = detector.get_avoidance_context()
        assert ctx == ""

    def test_get_avoidance_context_with_data(self, detector):
        detector.register_expression("ts_rank(close, 20)", "USA")
        detector.register_expression("zscore(volume)", "EUR")
        ctx = detector.get_avoidance_context()
        assert "ts_rank" in ctx or "zscore" in ctx

    def test_get_operator_statistics(self, detector):
        detector.register_expression("ts_rank(close, 20)", "USA")
        detector.register_expression("ts_rank(open, 10)", "EUR")
        stats = detector.get_operator_statistics()
        assert "ts_rank" in stats
        assert stats["ts_rank"] >= 2

    def test_get_statistics(self, detector):
        detector.register_expression("ts_rank(close, 20)", "USA")
        stats = detector.get_statistics()
        assert stats["total_expressions"] >= 1
        assert stats["cached_signatures"] >= 1

    def test_calculate_similarity_identical(self, detector):
        sim = detector._calculate_similarity("ts_rank(close,20)", "ts_rank(close,20)")
        assert sim == 1.0

    def test_calculate_similarity_empty(self, detector):
        sim = detector._calculate_similarity("", "")
        assert sim == 1.0

    def test_calculate_similarity_different(self, detector):
        sim = detector._calculate_similarity("ts_rank(close,20)", "zscore(volume)")
        assert sim < 1.0

    def test_similarity_threshold_default(self, detector):
        assert detector.similarity_threshold == 0.85
