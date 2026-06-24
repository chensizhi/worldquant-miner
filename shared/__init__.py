"""
Shared utilities for the WorldQuant Miner project.

This package provides common functionality used across multiple modules:
- Authentication with WorldQuant Brain API
- Credential loading and management
- Simulation data building and monitoring
- Data fields fetching with pagination
- Rate limiting and retry logic
"""

from shared.auth import WorldQuantAuth
from shared.credentials import load_credentials, find_credential_file
from shared.simulation import (
    build_simulation_data,
    monitor_simulation_progress,
    check_alpha_submission,
)
from shared.data_fields import fetch_data_fields, get_vector_fields, process_data_fields
from shared.rate_limiter import RateLimiter
from shared.operators import (
    BASIC_OPS,
    TS_OPS,
    ARSENAL_OPS,
    GROUP_OPS,
    TWIN_FIELD_OPS,
    INACCESSIBLE_OPS,
    ALL_OPS,
    ts_factory,
    ts_comp_factory,
    group_factory,
    vector_factory,
    twin_field_factory,
)

__all__ = [
    "WorldQuantAuth",
    "load_credentials",
    "find_credential_file",
    "build_simulation_data",
    "monitor_simulation_progress",
    "check_alpha_submission",
    "fetch_data_fields",
    "get_vector_fields",
    "process_data_fields",
    "RateLimiter",
    "BASIC_OPS",
    "TS_OPS",
    "ARSENAL_OPS",
    "GROUP_OPS",
    "TWIN_FIELD_OPS",
    "INACCESSIBLE_OPS",
    "ALL_OPS",
    "ts_factory",
    "ts_comp_factory",
    "group_factory",
    "vector_factory",
    "twin_field_factory",
]
