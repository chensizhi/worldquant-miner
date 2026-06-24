"""
Simulation utilities for WorldQuant Brain API.

Consolidates the duplicated simulation patterns found across:
- machine_lib.py (generate_sim_data, _monitor_single_progress, single_simulate)
- pre_consultant/*.py (monitor_simulation)
- generation_one/*/alpha_generator_ollama.py
- generation_two/core/simulator_tester.py
"""

import logging
import time
from time import sleep
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd
import requests

logger = logging.getLogger(__name__)

API_BASE_URL = "https://api.worldquantbrain.com"
SIMULATIONS_ENDPOINT = f"{API_BASE_URL}/simulations"
ALPHAS_ENDPOINT = f"{API_BASE_URL}/alphas"


def build_simulation_data(
    alpha_list: List[Tuple[str, int]],
    region: str = "USA",
    universe: str = "TOP3000",
    neutralization: str = "INDUSTRY",
    delay: int = 1,
    decay: Optional[int] = None,
    truncation: float = 0.08,
    pasteurization: str = "ON",
    unit_handling: str = "VERIFY",
    nan_handling: str = "OFF",
    language: str = "FASTEXPR",
) -> List[Dict[str, Any]]:
    """
    Build simulation data payloads from a list of (alpha_expression, decay) tuples.

    This replaces the duplicated generate_sim_data() method found in:
    - stone_age/python/pre_consultant_non_ai/machine_lib.py
    - stone_age/python/consultant/machine_lib.py
    - generation_one/naive-ollama/machine_lib.py
    - generation_one/consultant-naive-ollama/machine_lib.py

    Args:
        alpha_list: List of (expression, decay) tuples.
        region: Trading region (e.g., "USA", "EUR", "ASI").
        universe: Stock universe (e.g., "TOP3000", "TOP500").
        neutralization: Neutralization type (e.g., "INDUSTRY", "MARKET", "SUBINDUSTRY").
        delay: Signal delay in days.
        decay: Override decay for all alphas (uses per-alpha decay if None).
        truncation: Truncation threshold.
        pasteurization: Pasteurization setting.
        unit_handling: Unit handling mode.
        nan_handling: NaN handling mode.
        language: Expression language.

    Returns:
        List of simulation data dictionaries ready to POST to the API.
    """
    sim_data_list = []
    for alpha, alpha_decay in alpha_list:
        simulation_data = {
            "type": "REGULAR",
            "settings": {
                "instrumentType": "EQUITY",
                "region": region,
                "universe": universe,
                "delay": delay,
                "decay": decay if decay is not None else alpha_decay,
                "neutralization": neutralization,
                "truncation": truncation,
                "pasteurization": pasteurization,
                "unitHandling": unit_handling,
                "nanHandling": nan_handling,
                "language": language,
                "visualization": False,
            },
            "regular": alpha,
        }
        sim_data_list.append(simulation_data)
    return sim_data_list


def monitor_simulation_progress(
    session: requests.Session,
    progress_url: str,
    max_timeout_minutes: int = 30,
    on_status: Optional[Any] = None,
) -> Optional[Dict]:
    """
    Poll a simulation progress URL until completion or failure.

    Replaces the duplicated _monitor_single_progress / monitor_simulation
    patterns found across 17+ files.

    Args:
        session: Authenticated requests session.
        progress_url: URL to poll for simulation status.
        max_timeout_minutes: Maximum time to wait before giving up.
        on_status: Optional callback(status_str) for progress reporting.

    Returns:
        Simulation result dict if COMPLETE, None if failed/timed out.
    """
    start_time = time.time()
    timeout_seconds = max_timeout_minutes * 60

    while True:
        elapsed = time.time() - start_time
        if elapsed > timeout_seconds:
            logger.warning(f"Simulation timed out after {max_timeout_minutes} minutes")
            return None

        try:
            response = session.get(progress_url)
            retry_after = response.headers.get("Retry-After")

            if retry_after:
                sleep(float(retry_after))
                continue

            result = response.json()
            status = result.get("status", "UNKNOWN")

            if on_status:
                on_status(status)

            logger.info(f"Simulation status: {status}")

            if status == "COMPLETE":
                return result
            elif status in ("FAILED", "ERROR"):
                logger.error(f"Simulation failed: {result.get('message', '')}")
                return None

            sleep(1)

        except Exception as e:
            logger.error(f"Error monitoring simulation progress: {e}")
            return None


def check_alpha_submission(
    session: requests.Session,
    alpha_id: str,
) -> Optional[str]:
    """
    Check if an alpha passes submission checks.

    Polls the alpha check endpoint until done, then evaluates results.

    Replaces the duplicated get_check_submission() pattern found in
    machine_lib.py copies and other files.

    Args:
        session: Authenticated requests session.
        alpha_id: The alpha ID to check.

    Returns:
        - PROD_CORRELATION value (float as string) if all checks pass
        - "fail" if any check failed
        - "sleep" if session appears expired
        - "error" on unexpected errors
    """
    check_url = f"{ALPHAS_ENDPOINT}/{alpha_id}/check"

    while True:
        result = session.get(check_url)
        if "retry-after" in result.headers:
            time.sleep(float(result.headers["Retry-After"]))
        else:
            break

    try:
        data = result.json()
        if data.get("is", 0) == 0:
            logger.warning("Session appears expired during submission check")
            return "sleep"

        checks_df = pd.DataFrame(data["is"]["checks"])
        pc = checks_df[checks_df.name == "PROD_CORRELATION"]["value"].values[0]

        if not any(checks_df["result"] == "FAIL"):
            return pc
        else:
            return "fail"
    except Exception as e:
        logger.error(f"Error checking submission for {alpha_id}: {e}")
        return "error"
