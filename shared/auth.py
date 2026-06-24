"""
WorldQuant Brain API authentication.

Consolidates the duplicated login/authentication patterns found in 41+ files
across the project (machine_lib.py copies, setup_auth methods, etc.).
"""

import logging
import requests
from typing import Optional

from shared.credentials import load_credentials

logger = logging.getLogger(__name__)

API_BASE_URL = "https://api.worldquantbrain.com"
AUTH_ENDPOINT = f"{API_BASE_URL}/authentication"


class WorldQuantAuth:
    """
    Manages authenticated sessions with the WorldQuant Brain API.

    Replaces the duplicated login() and setup_auth() patterns across:
    - stone_age/python/*/machine_lib.py
    - stone_age/python/pre_consultant/*.py
    - generation_one/naive-ollama/*.py
    - generation_one/consultant-naive-ollama/*.py
    """

    def __init__(
        self,
        username: Optional[str] = None,
        password: Optional[str] = None,
        credentials_path: Optional[str] = None,
        timeout: tuple = (30, 300),
    ):
        """
        Initialize auth manager.

        Provide either (username, password) directly or a credentials_path.

        Args:
            username: WorldQuant Brain username/email.
            password: WorldQuant Brain password.
            credentials_path: Path to credential file (alternative to username/password).
            timeout: Request timeout as (connect_timeout, read_timeout).
        """
        if credentials_path and not (username and password):
            username, password = load_credentials(credentials_path)

        if not username or not password:
            raise ValueError("Must provide either (username, password) or credentials_path")

        self.username = username
        self.password = password
        self.timeout = timeout
        self.session: Optional[requests.Session] = None
        self.login()

    def login(self) -> requests.Session:
        """
        Authenticate with WorldQuant Brain and return the session.

        Creates a new requests.Session with basic auth, posts to the
        authentication endpoint, and configures JSON headers.

        Returns:
            Authenticated requests.Session.

        Raises:
            Exception: If authentication fails (non-201 response).
        """
        logger.info("Authenticating with WorldQuant Brain...")
        self.session = requests.Session()
        self.session.auth = (self.username, self.password)

        response = self.session.post(AUTH_ENDPOINT, timeout=self.timeout)

        if response.status_code != 201:
            raise Exception(f"Authentication failed: {response.text}")

        self.session.headers.update({
            "Content-Type": "application/json",
            "Accept": "application/json",
        })
        logger.info("Authentication successful")
        return self.session

    def ensure_session(self) -> requests.Session:
        """
        Return the current session, re-authenticating if needed.

        Returns:
            Active authenticated session.
        """
        if self.session is None:
            return self.login()
        return self.session

    def refresh_on_401(self, response: requests.Response) -> bool:
        """
        Re-authenticate if we received a 401 response.

        Args:
            response: The HTTP response to check.

        Returns:
            True if re-authentication was triggered, False otherwise.
        """
        if response.status_code == 401:
            logger.info("Session expired (401), re-authenticating...")
            self.login()
            return True
        return False
