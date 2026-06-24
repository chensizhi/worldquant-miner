"""Unit tests for SlotManager and Slot."""

import time

import pytest

from generation_two.core.slot_manager import Slot, SlotManager, SlotStatus


class TestSlot:
    def test_default_status(self):
        slot = Slot(slot_id=0)
        assert slot.status == SlotStatus.IDLE
        assert slot.template is None
        assert slot.region is None

    def test_add_log(self):
        slot = Slot(slot_id=0)
        slot.add_log("test message")
        logs = slot.get_logs()
        assert len(logs) == 1
        assert "test message" in logs[0]

    def test_add_log_handles_tuple(self):
        slot = Slot(slot_id=0)
        slot.add_log(("part1", "part2"))
        logs = slot.get_logs()
        assert "part1" in logs[0]
        assert "part2" in logs[0]

    def test_add_log_handles_none(self):
        slot = Slot(slot_id=0)
        slot.add_log(None)
        logs = slot.get_logs()
        assert len(logs) == 1

    def test_update_progress(self):
        slot = Slot(slot_id=0)
        slot.update_progress(50.0, "halfway", "RUNNING")
        assert slot.progress_percent == 50.0
        assert slot.progress_message == "halfway"
        assert slot.api_status == "RUNNING"

    def test_progress_clamped(self):
        slot = Slot(slot_id=0)
        slot.update_progress(150.0)
        assert slot.progress_percent == 100.0
        slot.update_progress(-10.0)
        assert slot.progress_percent == 0.0

    def test_log_buffer_max_size(self):
        slot = Slot(slot_id=0)
        for i in range(250):
            slot.add_log(f"msg {i}")
        assert len(slot.get_logs()) == 200  # maxlen=200


class TestSlotManager:
    def test_initial_state(self):
        mgr = SlotManager(max_slots=4)
        assert mgr.get_active_slots_count() == 0
        assert mgr.get_available_slots_count() == 4

    def test_get_slots_required_normal(self):
        mgr = SlotManager()
        assert mgr.get_slots_required("USA") == 1
        assert mgr.get_slots_required("EUR") == 1

    def test_get_slots_required_glb(self):
        mgr = SlotManager()
        assert mgr.get_slots_required("GLB") == 2

    def test_find_available_slots(self):
        mgr = SlotManager(max_slots=4)
        slots = mgr.find_available_slots(1)
        assert slots is not None
        assert len(slots) == 1

    def test_find_available_slots_two(self):
        mgr = SlotManager(max_slots=4)
        slots = mgr.find_available_slots(2)
        assert slots is not None
        assert len(slots) == 2

    def test_assign_slot(self):
        mgr = SlotManager(max_slots=4)
        slot_ids = mgr.assign_slot("ts_rank(close, 20)", "USA", 0)
        assert slot_ids is not None
        assert len(slot_ids) == 1
        assert mgr.get_active_slots_count() == 1

    def test_assign_slot_glb_takes_two(self):
        mgr = SlotManager(max_slots=4)
        slot_ids = mgr.assign_slot("ts_rank(close, 20)", "GLB", 0)
        assert slot_ids is not None
        assert len(slot_ids) == 2
        assert mgr.get_active_slots_count() == 2

    def test_assign_slot_no_available(self):
        mgr = SlotManager(max_slots=2)
        mgr.assign_slot("t1", "USA", 0)
        mgr.assign_slot("t2", "USA", 1)
        result = mgr.assign_slot("t3", "USA", 2)
        assert result is None

    def test_release_slot_success(self):
        mgr = SlotManager(max_slots=4)
        slot_ids = mgr.assign_slot("ts_rank(close, 20)", "USA", 0)
        mgr.release_slot(slot_ids[0], success=True, result={"alpha_id": "abc123"})
        slot = mgr.get_slot_status(slot_ids[0])
        assert slot.status == SlotStatus.COMPLETED

    def test_release_slot_failure(self):
        mgr = SlotManager(max_slots=4)
        slot_ids = mgr.assign_slot("ts_rank(close, 20)", "USA", 0)
        mgr.release_slot(slot_ids[0], success=False, error="sim failed")
        slot = mgr.get_slot_status(slot_ids[0])
        assert slot.status == SlotStatus.FAILED

    def test_update_slot_progress(self):
        mgr = SlotManager(max_slots=4)
        slot_ids = mgr.assign_slot("ts_rank(close, 20)", "USA", 0)
        mgr.update_slot_progress(slot_ids[0], progress_url="http://test.com", percent=75.0)
        slot = mgr.get_slot_status(slot_ids[0])
        assert slot.progress_url == "http://test.com"
        assert slot.progress_percent == 75.0

    def test_get_all_slots_status(self):
        mgr = SlotManager(max_slots=4)
        statuses = mgr.get_all_slots_status()
        assert len(statuses) == 4

    def test_release_slots_multiple(self):
        mgr = SlotManager(max_slots=4)
        slot_ids = mgr.assign_slot("ts_rank(close, 20)", "GLB", 0)
        mgr.release_slots(slot_ids, success=True, result={"alpha_id": "x"})
        for sid in slot_ids:
            s = mgr.get_slot_status(sid)
            assert s.status == SlotStatus.COMPLETED
