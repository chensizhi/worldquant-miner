"""Unit tests for region_config module."""

import pytest

from generation_two.core.region_config import (
    REGION_DEFAULT_NEUTRALIZATION,
    REGION_DEFAULT_UNIVERSE,
    REGION_NEUTRALIZATIONS,
    REGION_UNIVERSES,
    RegionConfig,
    get_all_neutralizations,
    get_all_universes,
    get_default_neutralization,
    get_default_universe,
    get_region_config,
)


class TestRegionConfig:
    def test_for_region_usa(self):
        cfg = RegionConfig.for_region("USA")
        assert cfg.region == "USA"
        assert cfg.default_universe == "TOP3000"
        assert "INDUSTRY" in cfg.neutralizations
        assert cfg.delay == 1

    def test_for_region_custom_delay(self):
        cfg = RegionConfig.for_region("EUR", delay=2)
        assert cfg.delay == 2

    def test_for_region_unknown_falls_back(self):
        cfg = RegionConfig.for_region("UNKNOWN")
        assert cfg.default_universe == "TOP3000"
        assert cfg.universes == ["TOP3000"]

    def test_get_all_universes(self):
        cfg = RegionConfig.for_region("USA")
        universes = cfg.get_all_universes()
        assert "TOP3000" in universes
        assert len(universes) > 1

    def test_get_all_neutralizations(self):
        cfg = RegionConfig.for_region("USA")
        neutralizations = cfg.get_all_neutralizations()
        assert "INDUSTRY" in neutralizations

    def test_chn_universe(self):
        cfg = RegionConfig.for_region("CHN")
        assert cfg.default_universe == "TOP2000U"

    def test_eur_universe(self):
        cfg = RegionConfig.for_region("EUR")
        assert cfg.default_universe == "TOP2500"

    def test_ind_universe(self):
        cfg = RegionConfig.for_region("IND")
        assert cfg.default_universe == "TOP500"


class TestModuleLevelFunctions:
    def test_get_region_config(self):
        cfg = get_region_config("USA")
        assert isinstance(cfg, RegionConfig)
        assert cfg.region == "USA"

    def test_get_default_universe(self):
        assert get_default_universe("USA") == "TOP3000"
        assert get_default_universe("CHN") == "TOP2000U"
        assert get_default_universe("UNKNOWN") == "TOP3000"

    def test_get_all_universes_func(self):
        universes = get_all_universes("USA")
        assert "TOP3000" in universes

    def test_get_all_neutralizations_func(self):
        neutralizations = get_all_neutralizations("USA")
        assert "INDUSTRY" in neutralizations

    def test_get_default_neutralization(self):
        assert get_default_neutralization("USA") == "INDUSTRY"
        assert get_default_neutralization("UNKNOWN") == "INDUSTRY"

    def test_all_regions_have_defaults(self):
        for region in ["USA", "GLB", "EUR", "ASI", "CHN", "IND"]:
            assert region in REGION_DEFAULT_UNIVERSE
            assert region in REGION_DEFAULT_NEUTRALIZATION
            assert region in REGION_UNIVERSES
            assert region in REGION_NEUTRALIZATIONS
