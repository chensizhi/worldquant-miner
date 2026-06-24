"""Unit tests for ClusterAnalyzer and Cluster."""

import pytest

from generation_two.storage.cluster_analysis import Cluster, ClusterAnalyzer


class TestCluster:
    def test_fields(self):
        c = Cluster(
            cluster_id=0,
            name="test",
            alphas=["a1", "a2"],
            centroid={"key": "val"},
            size=2,
            avg_sharpe=1.5,
            avg_fitness=0.8,
            description="test cluster",
        )
        assert c.cluster_id == 0
        assert c.size == 2
        assert c.avg_sharpe == 1.5


class TestClusterAnalyzerFeatures:
    @pytest.fixture
    def analyzer(self, tmp_path):
        import os
        db_path = os.path.join(tmp_path, "test_cluster.db")
        return ClusterAnalyzer(db_path=db_path)

    def test_extract_template_features_operators(self, analyzer):
        features = analyzer._extract_template_features("ts_rank(close, 20)")
        assert "ts_rank" in features["operators"]
        assert features["operator_count"] == 1

    def test_extract_template_features_fields(self, analyzer):
        features = analyzer._extract_template_features("rank(close + volume)")
        assert "close" in features["fields"]
        assert "volume" in features["fields"]

    def test_extract_template_features_nesting(self, analyzer):
        features = analyzer._extract_template_features("rank(ts_mean(close, 10))")
        assert features["nesting_depth"] == 2

    def test_calculate_similarity_identical(self, analyzer):
        features = analyzer._extract_template_features("ts_rank(close, 20)")
        sim = analyzer._calculate_similarity(features, features)
        assert sim == 1.0

    def test_calculate_similarity_different(self, analyzer):
        f1 = analyzer._extract_template_features("ts_rank(close, 20)")
        f2 = analyzer._extract_template_features("zscore(volume)")
        sim = analyzer._calculate_similarity(f1, f2)
        assert sim < 1.0

    def test_calculate_correlation_similarity_empty(self, analyzer):
        sim = analyzer._calculate_correlation_similarity(
            {"correlations": {}}, {"correlations": {}}
        )
        assert sim == 0.0

    def test_calculate_correlation_similarity_identical(self, analyzer):
        data = {"correlations": {"a": 0.5, "b": 0.3}}
        sim = analyzer._calculate_correlation_similarity(data, data)
        assert sim > 0.9

    def test_get_cluster_summary(self, analyzer):
        clusters = [
            Cluster(0, "c0", ["a1", "a2"], {}, 2, 1.5, 0.8),
            Cluster(1, "c1", ["a3", "a4", "a5"], {}, 3, 2.0, 0.9),
        ]
        summary = analyzer.get_cluster_summary(clusters)
        assert summary["total_clusters"] == 2
        assert summary["total_alphas"] == 5
        assert summary["largest_cluster"] == 3
        assert summary["smallest_cluster"] == 2

    def test_get_cluster_summary_empty(self, analyzer):
        assert analyzer.get_cluster_summary([]) == {}
