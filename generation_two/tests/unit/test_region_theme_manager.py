"""Unit tests for RegionThemeManager."""

from datetime import datetime
from unittest.mock import patch

import pytest

from generation_two.ollama.region_theme_manager import RegionThemeManager


@pytest.fixture
def manager():
    return RegionThemeManager()


class TestRegionThemeManager:
    def test_init_themes(self, manager):
        assert "IND" in manager.active_themes
        assert "ATOM" in manager.active_themes

    def test_ind_theme_schedule(self, manager):
        assert len(manager.ind_theme_schedule) == 4
        for week_num in [1, 2, 3, 4]:
            assert week_num in manager.ind_theme_schedule
            assert "dates" in manager.ind_theme_schedule[week_num]
            assert "categories" in manager.ind_theme_schedule[week_num]

    def test_excluded_datasets(self, manager):
        assert "imbalance5" in manager.excluded_datasets
        assert "model110" in manager.excluded_datasets

    def test_permitted_pv1_fields(self, manager):
        assert "country" in manager.permitted_pv1_fields
        assert "sector" in manager.permitted_pv1_fields

    def test_get_current_ind_week_in_range(self, manager):
        # Mock datetime to be within week 1
        with patch("generation_two.ollama.region_theme_manager.datetime") as mock_dt:
            mock_dt.now.return_value = datetime(2025, 12, 10)
            mock_dt.strptime = datetime.strptime
            result = manager.get_current_ind_week()
            assert result is not None
            assert result["week"] == 1
            assert "Fundamental" in result["categories"]

    def test_get_current_ind_week_out_of_range(self, manager):
        with patch("generation_two.ollama.region_theme_manager.datetime") as mock_dt:
            mock_dt.now.return_value = datetime(2024, 1, 1)
            mock_dt.strptime = datetime.strptime
            result = manager.get_current_ind_week()
            assert result is None

    def test_get_required_categories_ind_in_range(self, manager):
        with patch("generation_two.ollama.region_theme_manager.datetime") as mock_dt:
            mock_dt.now.return_value = datetime(2025, 12, 10)
            mock_dt.strptime = datetime.strptime
            cats = manager.get_required_categories("IND")
            assert len(cats) > 0

    def test_get_required_categories_non_ind(self, manager):
        cats = manager.get_required_categories("USA")
        assert cats == []

    def test_is_theme_active_ind(self, manager):
        # IND has no date range, just 'active': True
        assert manager.is_theme_active("IND") is True

    def test_is_theme_active_atom_in_range(self, manager):
        with patch("generation_two.ollama.region_theme_manager.datetime") as mock_dt:
            mock_dt.now.return_value = datetime(2025, 12, 20)
            mock_dt.strptime = datetime.strptime
            assert manager.is_theme_active("ATOM") is True

    def test_is_theme_active_atom_out_of_range(self, manager):
        with patch("generation_two.ollama.region_theme_manager.datetime") as mock_dt:
            mock_dt.now.return_value = datetime(2024, 1, 1)
            mock_dt.strptime = datetime.strptime
            assert manager.is_theme_active("ATOM") is False

    def test_is_theme_active_unknown(self, manager):
        assert manager.is_theme_active("UNKNOWN") is False

    def test_get_theme_multiplier_active(self, manager):
        mult = manager.get_theme_multiplier("IND")
        assert mult == 2.0

    def test_get_theme_multiplier_inactive(self, manager):
        mult = manager.get_theme_multiplier("USA")
        assert mult == 1.0

    def test_get_theme_requirements_ind(self, manager):
        with patch("generation_two.ollama.region_theme_manager.datetime") as mock_dt:
            mock_dt.now.return_value = datetime(2025, 12, 10)
            mock_dt.strptime = datetime.strptime
            reqs = manager.get_theme_requirements("IND")
            assert "multiplier" in reqs
            assert "excluded_datasets" in reqs
            assert "required_categories" in reqs

    def test_get_theme_requirements_inactive(self, manager):
        reqs = manager.get_theme_requirements("USA")
        assert reqs == {}

    def test_validate_alpha_no_theme(self, manager):
        is_valid, reasons = manager.validate_alpha_for_theme("ts_rank(close, 20)", "USA")
        assert is_valid is True
        assert reasons == []

    def test_validate_alpha_excluded_dataset(self, manager):
        with patch("generation_two.ollama.region_theme_manager.datetime") as mock_dt:
            mock_dt.now.return_value = datetime(2025, 12, 10)
            mock_dt.strptime = datetime.strptime
            is_valid, reasons = manager.validate_alpha_for_theme(
                "ts_rank(imbalance5, 20)", "IND"
            )
            assert is_valid is False
            assert len(reasons) > 0

    def test_validate_alpha_with_datasets_used(self, manager):
        with patch("generation_two.ollama.region_theme_manager.datetime") as mock_dt:
            mock_dt.now.return_value = datetime(2025, 12, 10)
            mock_dt.strptime = datetime.strptime
            is_valid, reasons = manager.validate_alpha_for_theme(
                "ts_rank(close, 20)", "IND", datasets_used=["imbalance5"]
            )
            assert is_valid is False
