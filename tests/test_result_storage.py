import time

from app.routes import (
    RESULT_CREATED_AT_KEY,
    RESULT_TTL_SECONDS,
    cleanup_expired_results,
    results,
)


def setup_function():
    results.clear()


def teardown_function():
    results.clear()


def test_cleanup_removes_results_older_than_ttl():
    now = 1_000_000
    results["expired"] = {
        RESULT_CREATED_AT_KEY: now - RESULT_TTL_SECONDS - 1,
        "extracted_text": "private resume content",
    }

    removed_count = cleanup_expired_results(current_time=now)

    assert removed_count == 1
    assert "expired" not in results


def test_cleanup_keeps_results_younger_than_ttl():
    now = 1_000_000
    results["recent"] = {
        RESULT_CREATED_AT_KEY: now - RESULT_TTL_SECONDS + 1,
        "extracted_text": "resume content",
    }

    removed_count = cleanup_expired_results(current_time=now)

    assert removed_count == 0
    assert "recent" in results


def test_cleanup_removes_result_at_exact_expiration_boundary():
    now = 1_000_000
    results["boundary"] = {
        RESULT_CREATED_AT_KEY: now - RESULT_TTL_SECONDS,
        "extracted_text": "resume content",
    }

    removed_count = cleanup_expired_results(current_time=now)

    assert removed_count == 1
    assert "boundary" not in results


def test_cleanup_removes_entries_with_missing_creation_time():
    results["invalid"] = {
        "extracted_text": "resume content",
    }

    removed_count = cleanup_expired_results(current_time=1_000_000)

    assert removed_count == 1
    assert "invalid" not in results


def test_cleanup_removes_entries_with_invalid_creation_time():
    results["invalid"] = {
        RESULT_CREATED_AT_KEY: "not-a-timestamp",
        "extracted_text": "resume content",
    }

    removed_count = cleanup_expired_results(current_time=1_000_000)

    assert removed_count == 1
    assert "invalid" not in results


def test_cleanup_returns_zero_when_no_results_are_expired():
    results["recent"] = {
        RESULT_CREATED_AT_KEY: time.time(),
        "extracted_text": "resume content",
    }

    removed_count = cleanup_expired_results()

    assert removed_count == 0
    assert "recent" in results


def test_cleanup_removes_multiple_expired_results_and_preserves_recent_ones():
    now = 1_000_000
    results["expired_one"] = {
        RESULT_CREATED_AT_KEY: now - RESULT_TTL_SECONDS - 10,
    }
    results["expired_two"] = {
        RESULT_CREATED_AT_KEY: now - RESULT_TTL_SECONDS - 1,
    }
    results["recent"] = {
        RESULT_CREATED_AT_KEY: now - 30,
    }

    removed_count = cleanup_expired_results(current_time=now)

    assert removed_count == 2
    assert "expired_one" not in results
    assert "expired_two" not in results
    assert "recent" in results


def test_configured_result_retention_is_15_minutes():
    assert RESULT_TTL_SECONDS == 900
