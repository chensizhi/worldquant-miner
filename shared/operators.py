"""
WorldQuant Brain operator constants and alpha expression factories.

Consolidates the duplicated operator lists and factory methods found in:
- stone_age/python/pre_consultant_non_ai/machine_lib.py
- stone_age/python/consultant/machine_lib.py
- generation_one/naive-ollama/machine_lib.py
- generation_one/consultant-naive-ollama/machine_lib.py
"""

from typing import List

# Basic unary operators
BASIC_OPS = [
    "log", "sqrt", "reverse", "inverse", "rank", "zscore",
    "log_diff", "s_log_1p", "fraction", "quantile", "normalize", "scale_down",
]

# Time-series operators
TS_OPS = [
    "ts_rank", "ts_zscore", "ts_delta", "ts_sum", "ts_product",
    "ts_ir", "ts_std_dev", "ts_mean", "ts_arg_min", "ts_arg_max",
    "ts_min_diff", "ts_max_diff", "ts_returns", "ts_scale",
    "ts_skewness", "ts_kurtosis", "ts_quantile",
]

# Advanced/arsenal operators
ARSENAL_OPS = [
    "ts_moment", "ts_entropy", "ts_min_max_cps", "ts_min_max_diff",
    "inst_tvr", "sigmoid", "ts_decay_exp_window", "ts_percentage",
    "vector_neut", "vector_proj", "signed_power",
]

# Group operators
GROUP_OPS = [
    "group_rank", "group_sum", "group_max", "group_mean",
    "group_median", "group_min", "group_std_dev",
]

# Twin-field operators (require two data fields)
TWIN_FIELD_OPS = [
    "ts_corr", "ts_covariance", "ts_co_kurtosis",
    "ts_co_skewness", "ts_theilsen",
]

# Known inaccessible operators (pre-consultant level)
INACCESSIBLE_OPS = ["log_diff", "s_log_1p", "fraction", "quantile"]

# Combined set of all operators
ALL_OPS = BASIC_OPS + TS_OPS + ARSENAL_OPS + GROUP_OPS

# Time-series windows for factory methods
TS_WINDOWS = [5, 10, 20, 40, 60]

# Group neutralization subgroups by region
GROUP_SUBGROUPS = {
    "usa": ["sector", "industry", "subindustry"],
    "eur": ["sector", "industry", "subindustry", "market"],
    "asi": ["sector", "industry", "subindustry", "market"],
}


def ts_factory(op: str, field: str, windows: List[int] = None) -> List[str]:
    """
    Generate time-series operator expressions with multiple windows.

    Args:
        op: Time-series operator name (e.g., "ts_rank").
        field: Data field expression.
        windows: List of lookback windows. Defaults to TS_WINDOWS.

    Returns:
        List of alpha expressions.
    """
    if windows is None:
        windows = TS_WINDOWS
    return [f"{op}({field}, {w})" for w in windows]


def ts_comp_factory(
    op: str, field: str, param_name: str, param_values: List, windows: List[int] = None
) -> List[str]:
    """
    Generate time-series operator expressions with extra named parameters.

    Args:
        op: Operator name.
        field: Data field expression.
        param_name: Name of the extra parameter (e.g., "percentage").
        param_values: Values for the extra parameter.
        windows: Lookback windows. Defaults to TS_WINDOWS.

    Returns:
        List of alpha expressions.
    """
    if windows is None:
        windows = TS_WINDOWS
    result = []
    for w in windows:
        for v in param_values:
            result.append(f"{op}({field}, {w}, {param_name}={v})")
    return result


def group_factory(op: str, field: str, region: str = "usa") -> List[str]:
    """
    Generate group operator expressions for all subgroups in a region.

    Args:
        op: Group operator name (e.g., "group_rank").
        field: Data field expression.
        region: Region key for subgroup lookup.

    Returns:
        List of alpha expressions.
    """
    subgroups = GROUP_SUBGROUPS.get(region.lower(), ["sector", "industry", "subindustry"])
    return [f"{op}({field}, {sg})" for sg in subgroups]


def vector_factory(op: str, field: str) -> List[str]:
    """
    Generate vector operation expressions.

    Args:
        op: Vector operator name (e.g., "vector_neut").
        field: Data field expression.

    Returns:
        List of alpha expressions.
    """
    subgroups = ["sector", "industry", "subindustry"]
    return [f"{op}({field}, {sg})" for sg in subgroups]


def twin_field_factory(op: str, field: str, all_fields: List[str], windows: List[int] = None) -> List[str]:
    """
    Generate twin-field operator expressions.

    Args:
        op: Twin-field operator name (e.g., "ts_corr").
        field: First data field.
        all_fields: List of all fields to pair with.
        windows: Lookback windows. Defaults to TS_WINDOWS.

    Returns:
        List of alpha expressions.
    """
    if windows is None:
        windows = TS_WINDOWS
    result = []
    for other_field in all_fields:
        if other_field != field:
            for w in windows:
                result.append(f"{op}({field}, {other_field}, {w})")
    return result
