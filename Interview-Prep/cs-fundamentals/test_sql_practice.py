import pytest

from sql_practice import QUESTIONS, answer

EXPECTED = {
    "duplicate_emails": [("asha@example.com", 2)],
    "users_without_orders": [(3, "ASHA@example.com"), (5, "dina@example.com")],
    "orphan_orders": [(15, 99)],
    "orders_per_user": [(1, 2), (2, 2), (3, 0), (4, 0), (5, 0)],
    "second_highest_order": [(59.98,)],
    "failure_rate_per_test": [("test_cart", 0.67), ("test_login", 0.33), ("test_pay", 0.0)],
    "latest_run_per_test": [("test_cart", "fail"), ("test_login", "fail"), ("test_pay", "pass")],
    "newly_broken_tests": [("test_login",)],
    "duration_jump": [("test_login", 3, 5100, 1300)],
    "running_revenue": [("2026-11-10", 59.98, 59.98), ("2026-11-12", 135.99, 195.97),
                        ("2026-11-14", 45.0, 240.97), ("2026-11-15", 30.0, 270.97)],
}


@pytest.mark.parametrize("name", [n for n in QUESTIONS if n != "totals_that_do_not_match_items"])
def test_answers(name):
    result = answer(name)
    if name == "running_revenue":
        result = [(d, round(t, 2), round(r, 2)) for d, t, r in result]
    assert result == EXPECTED[name]


def test_reconciliation_finds_no_mismatch_in_clean_data_and_catches_a_planted_one():
    from sql_practice import connect
    db = connect()
    assert answer("totals_that_do_not_match_items", db) == []
    db.execute("UPDATE orders SET total = 99.99 WHERE id = 14")        # plant a bug
    assert answer("totals_that_do_not_match_items", db) == [(14, 99.99, 45.0)]


def test_every_question_has_a_lesson():
    assert all(len(q) == 3 and q[2] for q in QUESTIONS.values())
