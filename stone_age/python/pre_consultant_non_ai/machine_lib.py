"""
WorldQuant Brain machine library (pre-consultant non-AI variant).

This module re-exports the canonical implementation from shared.machine_lib.
Previously this was a 896-line file duplicated identically across three locations.
"""

import sys
from pathlib import Path

# Add project root to path for shared module access
_project_root = Path(__file__).resolve().parent.parent.parent.parent
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from shared.machine_lib import WorldQuantBrain  # noqa: E402, F401
from shared.operators import ARSENAL_OPS as arsenal  # noqa: E402, F401
from shared.operators import GROUP_OPS as group_ops  # noqa: E402, F401
from shared.operators import TWIN_FIELD_OPS as twin_field_ops  # noqa: E402, F401

__all__ = ["WorldQuantBrain", "arsenal", "group_ops", "twin_field_ops"]
