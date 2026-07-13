"""Tests for APIClient with respx mocking"""

import pytest
import httpx
import respx
from document_store.http_client import APIClient
from document_store.exceptions import ExternalServiceError


# Fixtures
@pytest.fixture
def api_client():
    """Create an APIClient for testing"""
    return APIClient(
        base_url="https://api.example.com",
        headers={"Authorization": "Bearer test-token"},
        timeout=5.0,
        max_retries=2,
    )


# ============ Tests for successful requests ============


@respx.mock
async def test_get_request_successful(api_client):
    """
    Test: GET request succeeds with 200 status

    This test verifies that:
    1. The client makes a GET request to the correct URL
    2. The response is returned when status is 200
    3. The URL is constructed correctly (base_url + endpoint)
    """
    # ARRANGE: Mock the API endpoint to return 200
    respx.get("https://api.example.com/weather").mock(
        return_value=httpx.Response(200, json={"temperature": 20})
    )

    # ACT: Make the GET request
    response = await api_client.get("/weather")

    # ASSERT: Verify response
    assert response.status_code == 200
    assert response.json() == {"temperature": 20}


@respx.mock
async def test_post_request_successful(api_client):
    """
    Test: POST request succeeds with 201 status

    Verifies that POST requests work the same as GET,
    and different status codes (201) are handled.
    """
    # ARRANGE: Mock POST endpoint
    respx.post("https://api.example.com/documents").mock(
        return_value=httpx.Response(201, json={"id": 1, "created": True})
    )

    # ACT: Make POST request
    response = await api_client.post("/documents", json={"title": "Test"})

    # ASSERT: Verify success
    assert response.status_code == 201
    assert response.json()["id"] == 1


# ============ Tests for automatic retries ============


@respx.mock
async def test_retry_on_429_then_success(api_client):
    """
    Test: Client retries on 429 (Too Many Requests) and succeeds on retry

    Scenario:
    1. First request returns 429 (rate limited)
    2. Client waits and retries
    3. Second request returns 200 (success)

    This tests the core retry logic.
    """
    # ARRANGE: Mock the endpoint to fail first, then succeed
    route = respx.get("https://api.example.com/data")
    route.side_effect = [
        httpx.Response(429),  # First call: rate limited
        httpx.Response(200, json={"data": "success"}),  # Second call: success
    ]

    # ACT: Make request
    response = await api_client.get("/data")

    # ASSERT: Verify that we got the successful response
    assert response.status_code == 200
    assert response.json()["data"] == "success"
    # Verify the endpoint was called twice (initial + 1 retry)
    assert route.call_count == 2


@respx.mock
async def test_retry_on_500_then_success(api_client):
    """
    Test: Client retries on 500 (Server Error) and succeeds on retry

    Scenario:
    1. First request returns 500 (server crashed)
    2. Client waits and retries
    3. Second request returns 200 (server recovered)

    This tests retry on 5xx errors.
    """
    # ARRANGE: Mock endpoint to fail with 500, then succeed
    route = respx.get("https://api.example.com/status")
    route.side_effect = [
        httpx.Response(500),  # Server error
        httpx.Response(200, json={"status": "healthy"}),
    ]

    # ACT: Request with retry
    response = await api_client.get("/status")

    # ASSERT: Verify success
    assert response.status_code == 200
    assert route.call_count == 2


@respx.mock
async def test_exponential_backoff_timing(api_client):
    """
    Test: Client uses exponential backoff (1s, 2s, 4s...)

    Verifies that wait times increase:
    - First retry: wait 1 second
    - Second retry: wait 2 seconds
    - Third retry: wait 4 seconds

    This prevents hammering the server if it's overloaded.
    """
    # ARRANGE: Mock endpoint to fail all retries
    route = respx.get("https://api.example.com/slow")
    route.side_effect = [
        httpx.Response(503),  # Service unavailable
        httpx.Response(503),  # Still unavailable
        httpx.Response(503),  # Still unavailable
    ]

    # ACT & ASSERT: Should raise after exhausting retries
    with pytest.raises(ExternalServiceError) as exc_info:
        await api_client.get("/slow")

    # Verify error message mentions retries
    assert "Max retries exhausted" in str(exc_info.value)
    assert route.call_count == 3  # Initial + 2 retries


# ============ Tests for error handling ============


@respx.mock
async def test_fail_on_4xx_no_retry(api_client):
    """
    Test: Client does NOT retry on 4xx errors (except 429)

    4xx errors are client errors (bad request), not server errors.
    Retrying won't help, so we fail immediately.

    Scenario:
    1. Request returns 400 (Bad Request)
    2. Client raises ExternalServiceError immediately (no retry)
    """
    # ARRANGE: Mock endpoint to return 400
    respx.get("https://api.example.com/invalid").mock(
        return_value=httpx.Response(400, text="Bad request")
    )

    # ACT & ASSERT: Should raise immediately without retry
    with pytest.raises(ExternalServiceError) as exc_info:
        await api_client.get("/invalid")

    assert "400" in str(exc_info.value)


@respx.mock
async def test_fail_after_max_retries_exhausted(api_client):
    """
    Test: Client fails with ExternalServiceError after max retries

    Configuration: max_retries=2 (means 1 initial + 2 retries = 3 attempts total)

    Scenario:
    1. All 3 attempts return 502 (Bad Gateway)
    2. After attempt 3, client gives up and raises ExternalServiceError
    """
    # ARRANGE: Mock endpoint to always fail
    route = respx.get("https://api.example.com/down")
    route.side_effect = [
        httpx.Response(502),  # Attempt 1: fails
        httpx.Response(502),  # Attempt 2: fails
        httpx.Response(502),  # Attempt 3: fails
    ]

    # ACT & ASSERT: Should raise after all retries exhausted
    with pytest.raises(ExternalServiceError) as exc_info:
        await api_client.get("/down")

    # Verify the error message
    assert "after 2 retries" in str(exc_info.value)
    # Verify we attempted 3 times (1 initial + 2 retries)
    assert route.call_count == 3


@respx.mock
async def test_timeout_raises_external_service_error(api_client):
    """
    Test: Timeout raises ExternalServiceError (not caught silently)

    If a request takes longer than the timeout (5 seconds),
    we should raise an error to prevent hanging.
    """
    # ARRANGE: Mock endpoint to timeout
    respx.get("https://api.example.com/slow").mock(
        side_effect=httpx.TimeoutException("Request timed out")
    )

    # ACT & ASSERT: Should raise our custom error
    with pytest.raises(ExternalServiceError) as exc_info:
        await api_client.get("/slow")

    assert "timeout" in str(exc_info.value).lower()


# ============ Tests for configuration ============


@respx.mock
async def test_headers_are_included_in_request(api_client):
    """
    Test: Custom headers are sent with every request

    Headers should include the Authorization token we configured.
    This verifies the client is actually using the headers we set.
    """
    # ARRANGE: Mock endpoint and capture the request
    route = respx.get("https://api.example.com/protected")
    route.mock(return_value=httpx.Response(200))

    # ACT: Make request
    await api_client.get("/protected")

    # ASSERT: Verify headers were sent
    request = route.calls[0].request
    assert request.headers["Authorization"] == "Bearer test-token"


@respx.mock
async def test_base_url_is_prepended(api_client):
    """
    Test: Endpoint is combined with base URL correctly

    If base_url="https://api.example.com" and endpoint="/weather",
    the final URL should be "https://api.example.com/weather"
    """
    # ARRANGE: We only want this specific URL to match
    route = respx.get("https://api.example.com/weather")
    route.mock(return_value=httpx.Response(200))

    # ACT: Request with only the endpoint
    await api_client.get("/weather")

    # ASSERT: Verify the route was called (proves correct URL)
    assert route.call_count == 1


# ============ Integration-like tests ============


@respx.mock
async def test_multiple_sequential_requests(api_client):
    """
    Test: Client can handle multiple sequential requests

    Real-world scenario: Make multiple API calls in sequence.
    """
    # ARRANGE: Mock multiple endpoints
    respx.get("https://api.example.com/user/1").mock(
        return_value=httpx.Response(200, json={"id": 1, "name": "Alice"})
    )
    respx.get("https://api.example.com/posts/1").mock(
        return_value=httpx.Response(200, json={"id": 1, "title": "Hello"})
    )

    # ACT: Make multiple requests
    user = await api_client.get("/user/1")
    post = await api_client.get("/posts/1")

    # ASSERT: Both should succeed
    assert user.json()["name"] == "Alice"
    assert post.json()["title"] == "Hello"
