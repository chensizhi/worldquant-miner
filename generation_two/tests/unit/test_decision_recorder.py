"""Unit tests for DecisionRecorder and DecisionRecord."""

import json
import os

import pytest

from generation_two.core.recorder.decision_recorder import (
    DecisionRecord,
    DecisionRecorder,
)


class TestDecisionRecord:
    def test_basic_fields(self):
        r = DecisionRecord(
            timestamp=1000.0,
            decision_type="test",
            context={"a": 1},
            parameters={"b": 2},
        )
        assert r.decision_type == "test"
        assert r.success is None
        assert r.metadata == {}

    def test_to_dict(self):
        r = DecisionRecord(
            timestamp=1000.0,
            decision_type="test",
            context={"a": 1},
            parameters={"b": 2},
            result={"c": 3},
            success=True,
        )
        d = r.to_dict()
        assert d["decision_type"] == "test"
        assert d["success"] is True
        assert d["result"]["c"] == 3


@pytest.fixture
def recorder(tmp_path):
    db_path = os.path.join(tmp_path, "test_decisions.db")
    return DecisionRecorder(db_path=db_path)


class TestDecisionRecorder:
    def test_record_and_query(self, recorder):
        recorder.record(
            decision_type="test_decision",
            context={"env": "test"},
            parameters={"param": 1},
            result={"output": "ok"},
            success=True,
        )
        records = recorder.query(decision_type="test_decision")
        assert len(records) == 1
        assert records[0].decision_type == "test_decision"
        assert records[0].success is True

    def test_query_by_success(self, recorder):
        recorder.record("a", {}, {}, success=True)
        recorder.record("b", {}, {}, success=False)
        recorder.record("c", {}, {}, success=True)

        successes = recorder.query(success=True)
        failures = recorder.query(success=False)
        assert len(successes) == 2
        assert len(failures) == 1

    def test_query_limit(self, recorder):
        for i in range(10):
            recorder.record(f"type_{i}", {}, {}, success=True)
        records = recorder.query(limit=3)
        assert len(records) == 3

    def test_get_statistics(self, recorder):
        recorder.record("a", {}, {}, success=True)
        recorder.record("a", {}, {}, success=False)
        recorder.record("b", {}, {}, success=True)

        stats = recorder.get_statistics()
        assert stats["total_records"] == 3
        assert stats["successful"] == 2
        assert stats["failed"] == 1
        assert "a" in stats["by_type"]

    def test_export_to_json(self, recorder, tmp_path):
        recorder.record("test", {"x": 1}, {"y": 2}, success=True)
        export_path = os.path.join(tmp_path, "export.json")
        recorder.export_to_json(export_path, decision_type="test")

        assert os.path.exists(export_path)
        with open(export_path) as f:
            data = json.load(f)
        assert len(data) == 1
        assert data[0]["decision_type"] == "test"

    def test_record_no_result(self, recorder):
        recorder.record("test", {}, {})
        records = recorder.query(decision_type="test")
        assert len(records) == 1
        assert records[0].result is None

    def test_internal_stats(self, recorder):
        recorder.record("a", {}, {}, success=True)
        assert recorder._stats["total_records"] == 1
        assert recorder._stats["successful"] == 1
