GRAINS = ("session", "user")


class FunnelReport:
    def __init__(self, warehouse):
        self.warehouse = warehouse

    def check_grain(self, grain):
        if grain not in GRAINS:
            raise ValueError(f"grain must be one of {GRAINS}, got {grain}")

    def steps(self, grain="session"):
        self.check_grain(grain)
        return self.warehouse.query(
            "select * from fct_funnel where grain = ? order by step_order", [grain]
        )

    def biggest_drop(self, grain="session"):
        df = self.steps(grain)
        rows = df.reset_index(drop=True)
        best = rows["drop_off_pct"].idxmax()
        return {
            "from_step": rows.loc[best - 1, "step"],
            "to_step": rows.loc[best, "step"],
            "drop_off_pct": float(rows.loc[best, "drop_off_pct"]),
            "conversion": float(rows.loc[best, "conversion_from_prev"]),
        }
