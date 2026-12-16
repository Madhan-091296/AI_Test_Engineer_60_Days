"""Tests for pattern 7, the tester-flavoured problems."""
import pytest

from problems.p07_tester_problems import (LRUCache, RateLimiter, compare_versions, find_flaky_tests, json_diff,
                                          retry, summarise_log)

LOG = """2026-12-01 10:00:01 INFO [api] started
2026-12-01 10:00:02 ERROR [payments] order 123 failed: card declined
2026-12-01 10:00:03 ERROR [payments] order 456 failed: card declined
2026-12-01 10:00:04 WARN [api] slow response 2300 ms
2026-12-01 10:00:05 ERROR [search] index 7 unavailable
garbage line without a format
2026-12-01 10:00:06 DEBUG [api] cache hit""".splitlines()


def test_summarise_log():
    s = summarise_log(LOG)
    assert s["levels"] == {"INFO": 1, "ERROR": 3, "WARN": 1, "DEBUG": 1}
    assert s["top_errors"][0] == ("order N failed: card declined", 2)
    assert s["noisiest_service"] == "payments" and s["unparsed"] == 1
    assert summarise_log([]) == {"levels": {}, "top_errors": [], "noisiest_service": None, "unparsed": 0}


def test_find_flaky_tests_separates_flaky_from_regressions():
    runs = [
        {"test": "test_login", "commit": "a1", "outcome": "pass"},
        {"test": "test_login", "commit": "a1", "outcome": "fail"},     # same code, both results: flaky
        {"test": "test_cart", "commit": "a1", "outcome": "pass"},
        {"test": "test_cart", "commit": "b2", "outcome": "fail"},      # broke on a new commit: regression
        {"test": "test_cart", "commit": "b2", "outcome": "fail"},
        {"test": "test_pay", "commit": "b2", "outcome": "fail"},
        {"test": "test_pay", "commit": "b2", "outcome": "pass"},
    ]
    assert find_flaky_tests(runs) == ["test_login", "test_pay"]
    assert find_flaky_tests([]) == []


def test_json_diff_reports_every_difference_with_a_path():
    expected = {"id": 1, "items": [{"sku": "A", "price": 9.99}], "coupon": "SAVE10", "paid": True}
    actual = {"id": 1, "items": [{"sku": "A", "price": 10.99}, {"sku": "B", "price": 1}], "paid": 1, "debug": "x"}
    assert json_diff(expected, actual) == [
        "$.items[0].price: 9.99 != 10.99",
        "$.items: length 1 != 2",
        "$.coupon: missing",
        "$.paid: True != 1",          # 1 == True in Python; an API contract must still catch it
        "$.debug: unexpected",
    ]
    assert json_diff({"a": [1, {"b": None}]}, {"a": [1, {"b": None}]}) == []


@pytest.mark.parametrize("a, b, expected", [
    ("1.10", "1.9", 1), ("1.0", "1", 0), ("2.0.1", "2.0.10", -1), ("0.0.0", "0", 0), ("3", "2.99.99", 1),
])
def test_compare_versions(a, b, expected):
    assert compare_versions(a, b) == expected


def test_lru_cache_evicts_least_recently_used():
    cache = LRUCache(2)
    cache.put("a", 1); cache.put("b", 2)
    assert cache.get("a") == 1                  # a is now most recent
    cache.put("c", 3)                           # evicts b
    assert cache.get("b") == -1 and cache.get("a") == 1 and cache.get("c") == 3
    cache.put("a", 10)                          # update counts as use
    cache.put("d", 4)                           # evicts c
    assert cache.get("c") == -1 and cache.get("a") == 10
    with pytest.raises(ValueError):
        LRUCache(0)


def test_rate_limiter_with_a_fake_clock():
    now = [0.0]
    limiter = RateLimiter(limit=2, window=10, clock=lambda: now[0])
    assert limiter.allow("u1") and limiter.allow("u1") and not limiter.allow("u1")
    assert limiter.allow("u2")                  # limits are per client
    now[0] = 9.99
    assert not limiter.allow("u1")
    now[0] = 10.0                               # both calls from t=0 left the window
    assert limiter.allow("u1") and limiter.allow("u1") and not limiter.allow("u1")


def test_retry_backs_off_then_succeeds_without_real_sleeping():
    attempts, waits = iter([ConnectionError(), TimeoutError(), "ok"]), []

    def flaky():
        value = next(attempts)
        if isinstance(value, Exception):
            raise value
        return value
    assert retry(flaky, attempts=3, base_delay=0.5, sleep=waits.append) == "ok"
    assert waits == [0.5, 1.0]


def test_retry_does_not_retry_real_bugs_and_gives_up_eventually():
    waits = []
    with pytest.raises(ValueError):
        retry(lambda: int("x"), sleep=waits.append)
    assert waits == []
    with pytest.raises(ConnectionError):
        retry(lambda: (_ for _ in ()).throw(ConnectionError()), attempts=2, sleep=waits.append)
    assert waits == [0.1]
