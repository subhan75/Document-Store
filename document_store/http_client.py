"""Reusable HTTP client with retry logic and error handling"""

import asyncio
from typing import Optional, Dict, Any
import httpx
from .exceptions import ExternalServiceError
from .utils import get_logger

logger = get_logger(__name__)


class APIClient:
    """
    A reusable HTTP client with:
    - Async support (non-blocking)
    - Configurable base URL, headers, timeout
    - Automatic retry on 429 and 5xx with exponential backoff
    - Graceful error handling
    """

    def __init__(
        self,
        base_url: str,
        headers: Optional[Dict[str, str]] = None,
        timeout: float = 5.0,
        max_retries: int = 3,
    ):
        """
        Initialize the API client.

        Args:
            base_url: The base URL for all requests (e.g., "https://api.example.com")
            headers: Optional custom headers (e.g., {"Authorization": "Bearer token"})
            timeout: Request timeout in seconds (default 5.0)
            max_retries: Maximum number of retries on transient failures (default 3)
        """
        self.base_url = base_url
        self.headers = headers or {}
        self.timeout = timeout
        self.max_retries = max_retries

    async def get(self, endpoint: str, **kwargs) -> httpx.Response:
        """
        Make a GET request with retry logic.

        Args:
            endpoint: The endpoint path (e.g., "/weather")
            **kwargs: Additional arguments to pass to httpx.get()

        Returns:
            httpx.Response: The response object

        Raises:
            ExternalServiceError: If all retries fail or status code indicates error
        """
        url = f"{self.base_url}{endpoint}"
        logger.info(f"GET request to {url}")

        return await self._request_with_retry("GET", url, **kwargs)

    async def post(self, endpoint: str, **kwargs) -> httpx.Response:
        """
        Make a POST request with retry logic.

        Args:
            endpoint: The endpoint path
            **kwargs: Additional arguments (json, data, etc.)

        Returns:
            httpx.Response: The response object
        """
        url = f"{self.base_url}{endpoint}"
        logger.info(f"POST request to {url}")

        return await self._request_with_retry("POST", url, **kwargs)

    async def _request_with_retry(
        self, method: str, url: str, **kwargs
    ) -> httpx.Response:
        """
        Make a request with exponential backoff retry logic.

        This method:
        1. Tries to make the request
        2. If it fails with 429 or 5xx, waits and retries
        3. Increases wait time exponentially (1s, 2s, 4s, etc.)
        4. Raises ExternalServiceError if all retries fail

        Args:
            method: HTTP method ("GET", "POST", etc.)
            url: Full URL to request
            **kwargs: Additional httpx arguments

        Returns:
            httpx.Response: The response if successful

        Raises:
            ExternalServiceError: If request fails after all retries
        """
        delay = 1  # Start with 1 second delay

        for attempt in range(self.max_retries + 1):
            try:
                # Create an async HTTP client
                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    # Make the actual request
                    response = await client.request(method, url, headers=self.headers, **kwargs)

                # Check if response is successful (2xx status code)
                if 200 <= response.status_code < 300:
                    logger.info(f"{method} {url} - Status {response.status_code}")
                    return response

                # Check if error is transient (429 or 5xx)
                if response.status_code in [429, 500, 502, 503, 504]:
                    if attempt < self.max_retries:
                        logger.warning(
                            f"{method} {url} - Status {response.status_code}. "
                            f"Retrying in {delay}s (attempt {attempt + 1}/{self.max_retries})"
                        )
                        # Wait before retrying
                        await asyncio.sleep(delay)
                        # Double the delay for next attempt (exponential backoff)
                        delay *= 2
                        continue
                    else:
                        # Max retries exhausted
                        logger.error(f"Max retries exhausted for {method} {url}")
                        raise ExternalServiceError(
                            f"Request failed after {self.max_retries} retries. "
                            f"Status: {response.status_code}"
                        )

                # Non-transient error (4xx except 429)
                logger.error(f"{method} {url} - Status {response.status_code}")
                raise ExternalServiceError(
                    f"HTTP {response.status_code}: {response.text}"
                )

            except asyncio.TimeoutError:
                logger.error(f"Request timeout for {method} {url}")
                raise ExternalServiceError(f"Request timeout: {url}")
            except ExternalServiceError:
                # Re-raise our custom exceptions
                raise
            except Exception as e:
                # Unexpected error
                logger.error(f"Unexpected error for {method} {url}: {e}")
                raise ExternalServiceError(f"Unexpected error: {e}")

        # Should never reach here, but safety fallback
        raise ExternalServiceError("Request failed")
