"""Unit tests for ConfigManager and ConfigSection."""

import json
import os
import tempfile

import pytest

from generation_two.core.config.config_manager import ConfigManager, ConfigSection


class TestConfigSection:
    def test_to_dict(self):
        section = ConfigSection(name="test", data={"key": "val"}, description="desc", editable=False)
        d = section.to_dict()
        assert d["name"] == "test"
        assert d["data"] == {"key": "val"}
        assert d["description"] == "desc"
        assert d["editable"] is False

    def test_update(self):
        section = ConfigSection(name="s", data={"a": 1})
        section.update({"b": 2, "a": 10})
        assert section.data["a"] == 10
        assert section.data["b"] == 2


class TestConfigManager:
    def _make_manager(self, tmp_path):
        path = os.path.join(tmp_path, "cfg.json")
        return ConfigManager(config_path=path)

    def test_default_sections_exist(self, tmp_path):
        mgr = self._make_manager(tmp_path)
        for name in ["retry", "request", "simulation", "evolution", "template_generation", "recording"]:
            assert mgr.get_section(name) is not None

    def test_get_set(self, tmp_path):
        mgr = self._make_manager(tmp_path)
        assert mgr.get("retry", "max_retries") == 3
        mgr.set("retry", "max_retries", 5)
        assert mgr.get("retry", "max_retries") == 5

    def test_get_default(self, tmp_path):
        mgr = self._make_manager(tmp_path)
        assert mgr.get("nonexistent", "key", 42) == 42

    def test_set_creates_section(self, tmp_path):
        mgr = self._make_manager(tmp_path)
        mgr.set("new_section", "foo", "bar")
        assert mgr.get("new_section", "foo") == "bar"

    def test_change_history(self, tmp_path):
        mgr = self._make_manager(tmp_path)
        mgr.set("retry", "max_retries", 10)
        history = mgr.get_change_history()
        assert len(history) > 0
        last = history[-1]
        assert last["section"] == "retry"
        assert last["key"] == "max_retries"
        assert last["new_value"] == 10

    def test_listener_notification(self, tmp_path):
        mgr = self._make_manager(tmp_path)
        changes = []
        mgr.add_listener(lambda s, k, ov, nv: changes.append((s, k, nv)))
        mgr.set("retry", "base_delay", 2.0)
        assert len(changes) == 1
        assert changes[0] == ("retry", "base_delay", 2.0)

    def test_save_and_load(self, tmp_path):
        path = os.path.join(tmp_path, "cfg.json")
        mgr = ConfigManager(config_path=path)
        mgr.set("retry", "max_retries", 7)
        mgr.save()
        assert os.path.exists(path)

        mgr2 = ConfigManager(config_path=path)
        assert mgr2.get("retry", "max_retries") == 7

    def test_update_section(self, tmp_path):
        mgr = self._make_manager(tmp_path)
        mgr.update_section("retry", {"max_retries": 99, "base_delay": 5.0})
        assert mgr.get("retry", "max_retries") == 99
        assert mgr.get("retry", "base_delay") == 5.0

    def test_reset_to_defaults(self, tmp_path):
        mgr = self._make_manager(tmp_path)
        mgr.set("retry", "max_retries", 999)
        mgr.reset_to_defaults()
        assert mgr.get("retry", "max_retries") == 3

    def test_to_dict(self, tmp_path):
        mgr = self._make_manager(tmp_path)
        d = mgr.to_dict()
        assert "retry" in d
        assert "data" in d["retry"]
