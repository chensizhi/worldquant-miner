"""
Data fields fetching utilities for WorldQuant Brain API.

Consolidates the duplicated get_datafields / get_vec_fields / process_datafields
patterns found across the machine_lib.py copies and GUI code.
"""

import logging
from typing import List, Optional

import pandas as pd
import requests

logger = logging.getLogger(__name__)

API_BASE_URL = "https://api.worldquantbrain.com"
DATA_FIELDS_ENDPOINT = f"{API_BASE_URL}/data-fields"


def fetch_data_fields(
    session: requests.Session,
    instrument_type: str = "EQUITY",
    region: str = "USA",
    delay: int = 1,
    universe: str = "TOP3000",
    dataset_id: str = "",
    search: str = "",
    page_size: int = 50,
) -> pd.DataFrame:
    """
    Fetch data fields from WorldQuant Brain API with pagination.

    Replaces the duplicated get_datafields() method found in:
    - stone_age/python/pre_consultant_non_ai/machine_lib.py
    - stone_age/python/consultant/machine_lib.py
    - generation_one/naive-ollama/machine_lib.py
    - generation_one/consultant-naive-ollama/machine_lib.py

    Args:
        session: Authenticated requests session.
        instrument_type: Instrument type filter.
        region: Region filter.
        delay: Delay filter.
        universe: Universe filter.
        dataset_id: Dataset ID filter.
        search: Search query for filtering fields.
        page_size: Number of results per page.

    Returns:
        DataFrame containing all fetched data fields.
    """
    base_params = (
        f"&instrumentType={instrument_type}"
        f"&region={region}&delay={delay}&universe={universe}"
        f"&limit={page_size}"
    )

    if search:
        url_template = f"{DATA_FIELDS_ENDPOINT}?{base_params}&search={search}&offset={{x}}"
        count = 100
    else:
        url_template = (
            f"{DATA_FIELDS_ENDPOINT}?{base_params}"
            f"&dataset.id={dataset_id}&offset={{x}}"
        )
        first_response = session.get(url_template.format(x=0))
        count = first_response.json().get("count", 0)

    datafields_list = []
    for x in range(0, count, page_size):
        response = session.get(url_template.format(x=x))
        results = response.json().get("results", [])
        datafields_list.extend(results)

    return pd.DataFrame(datafields_list)


def get_vector_fields(fields: List[str]) -> List[str]:
    """
    Expand vector fields with all vector operations.

    Replaces the duplicated get_vec_fields() method found across
    all machine_lib.py copies.

    Args:
        fields: List of base vector field names.

    Returns:
        List of expanded vector field expressions.
    """
    vec_ops = [
        "vec_avg", "vec_sum", "vec_ir", "vec_max",
        "vec_count", "vec_skewness", "vec_stddev", "vec_choose",
    ]
    vec_fields = []

    for field in fields:
        for vec_op in vec_ops:
            if vec_op == "vec_choose":
                vec_fields.append(f"{vec_op}({field}, nth=-1)")
                vec_fields.append(f"{vec_op}({field}, nth=0)")
            else:
                vec_fields.append(f"{vec_op}({field})")

    return vec_fields


def process_data_fields(
    df: pd.DataFrame,
    data_type: str,
    backfill_days: int = 120,
    winsorize_std: int = 4,
) -> List[str]:
    """
    Process data fields into usable alpha expressions with backfill and winsorization.

    Replaces the duplicated process_datafields() method found across
    all machine_lib.py copies.

    Args:
        df: DataFrame of data fields (from fetch_data_fields).
        data_type: "matrix" or "vector".
        backfill_days: Number of days for ts_backfill.
        winsorize_std: Standard deviations for winsorization.

    Returns:
        List of processed field expressions.
    """
    if data_type == "matrix":
        datafields = df[df["type"] == "MATRIX"]["id"].tolist()
    elif data_type == "vector":
        datafields = get_vector_fields(df[df["type"] == "VECTOR"]["id"].tolist())
    else:
        raise ValueError(f"Unknown data_type: {data_type}. Expected 'matrix' or 'vector'.")

    return [
        f"winsorize(ts_backfill({field}, {backfill_days}), std={winsorize_std})"
        for field in datafields
    ]
