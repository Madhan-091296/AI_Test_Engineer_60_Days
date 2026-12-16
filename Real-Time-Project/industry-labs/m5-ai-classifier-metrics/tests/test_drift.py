"""The drift monitor must raise an alarm on this week's data, and stay quiet on the golden data."""
from drift import PSI_ALERT, distribution, drift_report, psi


def test_identical_distributions_have_no_drift():
    d = distribution(["a", "a", "b"])
    assert psi(d, d) == 0


def test_this_week_has_drifted():
    report = drift_report()
    assert report["language_psi"] > PSI_ALERT
    assert report["predicted_label_psi"] > PSI_ALERT
    assert report["unsure_rate_week"] > 2 * report["unsure_rate_golden"]
