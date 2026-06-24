"""
Credential loading utilities for WorldQuant Brain API.

Consolidates the duplicated credential loading patterns found across:
- stone_age/python/pre_consultant/*.py (setup_auth)
- generation_one/naive-ollama/*.py (setup_auth)
- generation_one/consultant-naive-ollama/*.py (setup_auth)
- generation_two/core/credential_manager.py
"""

import json
import logging
import os
from pathlib import Path
from typing import Optional, Tuple

logger = logging.getLogger(__name__)

CREDENTIAL_FILE_NAMES = ["credential.txt", "credentials.txt"]


def find_credential_file(base_path: Optional[str] = None) -> Optional[Path]:
    """
    Search for credential file in common locations.

    Checks (in order): base_path, parent dir, home dir, cwd.

    Args:
        base_path: Starting directory to search from. Defaults to cwd.

    Returns:
        Path to credential file if found, None otherwise.
    """
    base = Path(base_path) if base_path else Path.cwd()

    search_paths = [
        base,
        base.parent,
        Path.home(),
        Path.cwd(),
    ]

    for search_path in search_paths:
        for filename in CREDENTIAL_FILE_NAMES:
            credential_file = search_path / filename
            if credential_file.exists() and credential_file.is_file():
                logger.info(f"Found credential file: {credential_file}")
                return credential_file

    logger.warning("No credential file found in standard locations")
    return None


def load_credentials(credentials_path: str) -> Tuple[str, str]:
    """
    Load username and password from a credential file.

    Supports two formats:
    - JSON array: ["username", "password"]
    - JSON object: {"username": "...", "password": "..."}

    Args:
        credentials_path: Path to the credentials file.

    Returns:
        Tuple of (username, password).

    Raises:
        FileNotFoundError: If the credential file doesn't exist.
        ValueError: If the file format is unrecognized.
    """
    logger.info(f"Loading credentials from {credentials_path}")

    if not os.path.exists(credentials_path):
        raise FileNotFoundError(f"Credential file not found: {credentials_path}")

    with open(credentials_path) as f:
        credentials = json.load(f)

    if isinstance(credentials, list) and len(credentials) >= 2:
        return credentials[0], credentials[1]
    elif isinstance(credentials, dict):
        username = credentials.get("username") or credentials.get("email", "")
        password = credentials.get("password", "")
        if username and password:
            return username, password

    raise ValueError(
        f"Unrecognized credential format in {credentials_path}. "
        "Expected JSON array [username, password] or object {username, password}."
    )
