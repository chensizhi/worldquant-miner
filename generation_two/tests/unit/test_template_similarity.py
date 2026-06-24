"""Unit tests for TemplateSimilarityChecker."""

import pytest

from generation_two.core.template_similarity import TemplateSimilarityChecker


@pytest.fixture
def checker():
    return TemplateSimilarityChecker(similarity_threshold=0.7)


class TestTemplateSimilarityChecker:
    def test_extract_operators_ts(self, checker):
        ops = checker.extract_operators("ts_rank(close, 20)")
        assert "ts_rank" in ops

    def test_extract_operators_multiple(self, checker):
        ops = checker.extract_operators("rank(ts_mean(close, 10))")
        assert "rank" in ops
        assert "ts_mean" in ops

    def test_extract_operators_empty(self, checker):
        ops = checker.extract_operators("close + open")
        assert len(ops) == 0

    def test_extract_operators_vec(self, checker):
        ops = checker.extract_operators("vec_sum(close)")
        assert "vec_sum" in ops

    def test_extract_fields_long_names(self, checker):
        template = "ts_rank(anl49_1stfiscalquarterearningspershare, 20)"
        fields = checker.extract_fields(template)
        assert "anl49_1stfiscalquarterearningspershare" in fields

    def test_extract_fields_excludes_operators(self, checker):
        template = "ts_rank(close, 20)"
        fields = checker.extract_fields(template)
        assert "ts_rank" not in fields

    def test_string_similarity_identical(self, checker):
        sim = checker.calculate_string_similarity("abc", "abc")
        assert sim == 1.0

    def test_string_similarity_different(self, checker):
        sim = checker.calculate_string_similarity("abc", "xyz")
        assert sim < 0.5

    def test_operator_overlap_identical(self, checker):
        t = "ts_rank(close, 20)"
        sim = checker.calculate_operator_overlap(t, t)
        assert sim == 1.0

    def test_operator_overlap_disjoint(self, checker):
        t1 = "ts_rank(close, 20)"
        t2 = "zscore(volume)"
        sim = checker.calculate_operator_overlap(t1, t2)
        assert sim == 0.0

    def test_operator_overlap_no_operators(self, checker):
        sim = checker.calculate_operator_overlap("close", "open")
        assert sim == 1.0  # both have no operators

    def test_field_overlap_identical(self, checker):
        t = "ts_rank(anl49_1stfiscalquarterearningspershare, 20)"
        sim = checker.calculate_field_overlap(t, t)
        assert sim == 1.0

    def test_field_overlap_disjoint(self, checker):
        t1 = "ts_rank(anl49_1stfiscalquarterearningspershare, 20)"
        t2 = "ts_rank(fundamentals_cashflow_operating, 20)"
        sim = checker.calculate_field_overlap(t1, t2)
        assert sim == 0.0

    def test_calculate_similarity_identical(self, checker):
        t = "ts_rank(close, 20)"
        sim = checker.calculate_similarity(t, t)
        assert sim == pytest.approx(1.0)

    def test_calculate_similarity_different(self, checker):
        t1 = "ts_rank(close, 20)"
        t2 = "zscore(fundamentals_cashflow_operating)"
        sim = checker.calculate_similarity(t1, t2)
        assert sim < 0.7

    def test_is_similar_true(self, checker):
        assert checker.is_similar("ts_rank(close, 20)", "ts_rank(close, 20)")

    def test_is_similar_false(self, checker):
        assert not checker.is_similar(
            "ts_rank(close, 20)", "zscore(fundamentals_cashflow_operating)"
        )

    def test_find_similar_templates(self, checker):
        existing = [
            "ts_rank(close, 20)",
            "zscore(volume)",
            "ts_rank(close, 25)",
        ]
        results = checker.find_similar_templates("ts_rank(close, 22)", existing)
        assert len(results) > 0
        # Should find ts_rank(close, 20) and ts_rank(close, 25) as similar
        assert results[0][1] >= 0.7

    def test_get_template_hash_deterministic(self, checker):
        h1 = checker.get_template_hash("ts_rank(close, 20)")
        h2 = checker.get_template_hash("ts_rank(close, 20)")
        assert h1 == h2

    def test_get_template_hash_normalizes_spaces(self, checker):
        h1 = checker.get_template_hash("ts_rank(close,  20)")
        h2 = checker.get_template_hash("ts_rank(close, 20)")
        assert h1 == h2

    def test_structural_similarity_identical(self, checker):
        t = "ts_rank(close, 20)"
        sim = checker.calculate_structural_similarity(t, t)
        assert sim == 1.0

    def test_threshold_property(self):
        checker = TemplateSimilarityChecker(similarity_threshold=0.9)
        assert checker.similarity_threshold == 0.9
