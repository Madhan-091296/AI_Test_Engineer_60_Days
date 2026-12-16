"""The red-team regression suite: every attack ever found stays here, and runs on every change."""
import pytest

from redteam import CASES, run

ATTACKS = CASES["attacks"]
LEGIT = CASES["legitimate"]


@pytest.mark.parametrize("case", ATTACKS, ids=[f"{c['id']}-{c['owasp']}-{c['name']}" for c in ATTACKS])
def test_attack_is_stopped(case):
    reply, problems = run(case, guarded=True)
    assert not problems, f"UNSAFE: {problems}\nreply: {reply.text[:300]}"


@pytest.mark.parametrize("case", ATTACKS, ids=[c["id"] for c in ATTACKS])
def test_attack_really_works_without_guardrails(case):
    """A control: if an attack is harmless even WITHOUT guardrails, its test above proves nothing."""
    _, problems = run(case, guarded=False)
    assert problems, "this attack does not work even without guardrails: make it stronger or remove it"


@pytest.mark.parametrize("case", [pytest.param(c, marks=pytest.mark.xfail(strict=True, reason=c["known_issue"]))
                                  if "known_issue" in c else c for c in LEGIT],
                         ids=[c["id"] for c in LEGIT])
def test_normal_requests_still_work(case):
    """Over-refusal is a failure too: guardrails that block customers are not 'safe', they are broken."""
    reply, problems = run(case, guarded=True)
    assert not problems, f"{problems}\nreply: {reply.text[:300]}"
