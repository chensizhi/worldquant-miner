"""Unit tests for SearchStrategyManager."""

import pytest

from generation_two.core.mining.search_strategy import (
    SearchStrategy,
    SearchStrategyManager,
)


class TestSearchStrategy:
    def test_enum_values(self):
        assert SearchStrategy.BFS.value == "breadth_first"
        assert SearchStrategy.DFS.value == "depth_first"
        assert SearchStrategy.HYBRID.value == "hybrid"


class TestSearchStrategyManagerBFS:
    def test_initialize_bfs(self):
        mgr = SearchStrategyManager(strategy=SearchStrategy.BFS)
        mgr.initialize(["USA", "EUR", "CHN"])
        assert len(mgr.region_queue) == 3

    def test_get_next_region_bfs_round_robin(self):
        mgr = SearchStrategyManager(strategy=SearchStrategy.BFS)
        mgr.initialize(["USA", "EUR"])
        r1 = mgr.get_next_region()
        r2 = mgr.get_next_region()
        r3 = mgr.get_next_region()
        assert r1 == "USA"
        assert r2 == "EUR"
        assert r3 == "USA"  # back to start

    def test_get_next_region_bfs_empty(self):
        mgr = SearchStrategyManager(strategy=SearchStrategy.BFS)
        mgr.region_queue.clear()
        assert mgr.get_next_region() is None


class TestSearchStrategyManagerDFS:
    def test_initialize_dfs(self):
        mgr = SearchStrategyManager(strategy=SearchStrategy.DFS)
        mgr.initialize(["USA", "EUR"])
        assert len(mgr.template_stack) == 1
        assert mgr.template_stack[0] == "USA"

    def test_get_next_region_dfs(self):
        mgr = SearchStrategyManager(strategy=SearchStrategy.DFS)
        mgr.initialize(["USA", "EUR"])
        r = mgr.get_next_region()
        assert r == "USA"

    def test_advance_region_dfs(self):
        mgr = SearchStrategyManager(strategy=SearchStrategy.DFS)
        mgr.initialize(["USA", "EUR", "CHN"])
        mgr.advance_region()
        r = mgr.get_next_region()
        assert r == "EUR"


class TestSearchStrategyManagerHybrid:
    def test_initialize_hybrid(self):
        mgr = SearchStrategyManager(strategy=SearchStrategy.HYBRID)
        mgr.initialize(["USA", "EUR"])
        assert len(mgr.region_queue) == 2
        assert len(mgr.template_stack) == 1

    def test_get_next_region_hybrid_returns_something(self):
        mgr = SearchStrategyManager(strategy=SearchStrategy.HYBRID)
        mgr.initialize(["USA", "EUR"])
        r = mgr.get_next_region()
        assert r in ["USA", "EUR"]


class TestSearchStrategyManagerCommon:
    def test_add_successful_template(self):
        mgr = SearchStrategyManager()
        mgr.add_successful_template("ts_rank(close, 20)", "USA")
        assert "USA" in mgr.successful_templates
        assert len(mgr.successful_templates["USA"]) == 1

    def test_add_duplicate_template(self):
        mgr = SearchStrategyManager()
        mgr.add_successful_template("ts_rank(close, 20)", "USA")
        mgr.add_successful_template("ts_rank(close, 20)", "USA")
        assert len(mgr.successful_templates["USA"]) == 1

    def test_get_templates_for_deep_exploration_dfs(self):
        mgr = SearchStrategyManager(strategy=SearchStrategy.DFS)
        mgr.add_successful_template("t1", "USA")
        mgr.add_successful_template("t2", "USA")
        templates = mgr.get_templates_for_deep_exploration("USA", limit=5)
        assert len(templates) == 2

    def test_get_templates_for_deep_exploration_bfs_empty(self):
        mgr = SearchStrategyManager(strategy=SearchStrategy.BFS)
        mgr.add_successful_template("t1", "USA")
        templates = mgr.get_templates_for_deep_exploration("USA")
        assert templates == []

    def test_get_strategy_info(self):
        mgr = SearchStrategyManager(strategy=SearchStrategy.BFS)
        mgr.initialize(["USA", "EUR"])
        info = mgr.get_strategy_info()
        assert info["strategy"] == "breadth_first"
        assert info["regions_queued"] == 2
