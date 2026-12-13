import math

from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize


class ExperimentDesign:
    def __init__(self, baseline_rate, relative_mde, alpha=0.05, power=0.8):
        if not 0 < baseline_rate < 1:
            raise ValueError("baseline_rate must be between 0 and 1")
        if relative_mde <= 0:
            raise ValueError("relative_mde must be above 0")
        if baseline_rate * (1 + relative_mde) >= 1:
            raise ValueError("target rate would reach 100% or more")
        self.baseline_rate = baseline_rate
        self.relative_mde = relative_mde
        self.alpha = alpha
        self.power = power

    def target_rate(self):
        return self.baseline_rate * (1 + self.relative_mde)

    def sample_size_per_arm(self):
        # Cohen's h (arcsine transform) is the standard effect size for two proportions
        h = proportion_effectsize(self.target_rate(), self.baseline_rate)
        # two-sided because the change could also make conversion worse, and we'd want to know
        n = NormalIndPower().solve_power(
            effect_size=h,
            alpha=self.alpha,
            power=self.power,
            ratio=1.0,
            alternative="two-sided",
        )
        return math.ceil(n)

    def days_needed(self, eligible_per_day):
        if eligible_per_day <= 0:
            raise ValueError("eligible_per_day must be above 0")
        # two arms share the daily traffic
        return math.ceil(2 * self.sample_size_per_arm() / eligible_per_day)
