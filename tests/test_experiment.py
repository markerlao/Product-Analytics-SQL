import math

import pytest
from scipy.stats import norm

from analytics.experiment import ExperimentDesign


def closed_form(p1, p2, alpha=0.05, power=0.8):
    h = 2 * math.asin(math.sqrt(p2)) - 2 * math.asin(math.sqrt(p1))
    z = norm.ppf(1 - alpha / 2) + norm.ppf(power)
    # two arms, each arcsine estimate has variance 1/n, so the difference has 2/n
    return math.ceil(2 * (z / h) ** 2)


def test_known_value():
    design = ExperimentDesign(0.10, 0.10)
    assert design.target_rate() == pytest.approx(0.11)
    n = design.sample_size_per_arm()
    assert n == closed_form(0.10, 0.11)
    assert 14_700 < n < 14_800


def test_bigger_mde_needs_fewer_users():
    small = ExperimentDesign(0.10, 0.05).sample_size_per_arm()
    big = ExperimentDesign(0.10, 0.20).sample_size_per_arm()
    assert big < small


def test_days_needed():
    design = ExperimentDesign(0.10, 0.10)
    n = design.sample_size_per_arm()
    assert design.days_needed(1000) == math.ceil(2 * n / 1000)


@pytest.mark.parametrize("baseline,mde", [(0, 0.1), (1, 0.1), (0.1, 0), (0.1, -0.5), (0.95, 0.1)])
def test_bad_inputs(baseline, mde):
    with pytest.raises(ValueError):
        ExperimentDesign(baseline, mde)


def test_days_needed_rejects_zero():
    with pytest.raises(ValueError):
        ExperimentDesign(0.1, 0.1).days_needed(0)
