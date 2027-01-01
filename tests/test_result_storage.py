import time

from app.routes import (
    MAX_STORED_RESULTS,
    RESULT_CREATED_AT_KEY,
    RESULT_TTL_SECONDS,
    cleanup_expired_results,
    results,
    store_result,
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


def test_configured_maximum_stored_results_is_50():
    assert MAX_STORED_RESULTS == 50


def test_store_result_adds_creation_timestamp():
    now = 1_000_000
    result_data = {"extracted_text": "resume content"}

    store_result("new-result", result_data, current_time=now)

    assert results["new-result"][RESULT_CREATED_AT_KEY] == now
    assert results["new-result"]["extracted_text"] == "resume content"


def test_store_result_keeps_results_at_or_below_capacity():
    now = 1_000_000

    for index in range(MAX_STORED_RESULTS):
        store_result(
            f"result-{index}",
            {"extracted_text": f"resume {index}"},
            current_time=now + index,
        )

    assert len(results) == MAX_STORED_RESULTS


def test_store_result_evicts_oldest_result_when_capacity_is_reached():
    now = 1_000_000

    for index in range(MAX_STORED_RESULTS):
        store_result(
            f"result-{index}",
            {"extracted_text": f"resume {index}"},
            current_time=now + index,
        )

    store_result(
        "new-result",
        {"extracted_text": "new resume"},
        current_time=now + MAX_STORED_RESULTS,
    )

    assert len(results) == MAX_STORED_RESULTS
    assert "result-0" not in results
    assert "result-1" in results
    assert "new-result" in results


def test_store_result_cleans_expired_results_before_evicting_recent_results():
    now = 1_000_000

    results["expired"] = {
        RESULT_CREATED_AT_KEY: now - RESULT_TTL_SECONDS,
        "extracted_text": "expired resume",
    }

    for index in range(MAX_STORED_RESULTS - 1):
        results[f"recent-{index}"] = {
            RESULT_CREATED_AT_KEY: now - 100 + index,
            "extracted_text": f"recent resume {index}",
        }

    store_result(
        "new-result",
        {"extracted_text": "new resume"},
        current_time=now,
    )

    assert len(results) == MAX_STORED_RESULTS
    assert "expired" not in results
    assert "recent-0" in results
    assert "new-result" in results


def test_store_result_evicts_oldest_when_cache_is_already_over_capacity():
    now = 1_000_000

    for index in range(MAX_STORED_RESULTS + 2):
        results[f"existing-{index}"] = {
            RESULT_CREATED_AT_KEY: now + index,
            "extracted_text": f"resume {index}",
        }

    store_result(
        "new-result",
        {"extracted_text": "new resume"},
        current_time=now + MAX_STORED_RESULTS + 2,
    )

    assert len(results) == MAX_STORED_RESULTS
    assert "existing-0" not in results
    assert "existing-1" not in results
    assert "existing-2" not in results
    assert "new-result" in results


def test_store_result_evicts_malformed_timestamp_before_valid_results():
    now = 1_000_000

    results["malformed"] = {
        RESULT_CREATED_AT_KEY: "invalid",
        "extracted_text": "malformed result",
    }

    for index in range(MAX_STORED_RESULTS - 1):
        results[f"valid-{index}"] = {
            RESULT_CREATED_AT_KEY: now - 100 + index,
            "extracted_text": f"resume {index}",
        }

    store_result(
        "new-result",
        {"extracted_text": "new resume"},
        current_time=now,
    )

    assert len(results) == MAX_STORED_RESULTS
    assert "malformed" not in results
    assert "valid-0" in results
    assert "new-result" in results
