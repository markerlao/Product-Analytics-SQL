class RetentionReport:
    def __init__(self, df):
        self.df = df

    @classmethod
    def from_warehouse(cls, warehouse):
        df = warehouse.query("select * from fct_retention order by cohort_week, week_number")
        return cls(df)

    def matrix(self):
        return self.df.pivot(index="cohort_week", columns="week_number", values="retention_rate")

    def average_curve(self):
        # weighted by cohort size. the grid only has weeks a cohort reached, so a week
        # is averaged over the cohorts that could see it
        curve = self.df.groupby("week_number").agg(
            cohorts=("cohort_week", "count"),
            users=("cohort_users", "sum"),
            active_users=("active_users", "sum"),
        )
        curve["retention_rate"] = curve["active_users"] / curve["users"]
        return curve.reset_index()

    def week_rate(self, n):
        curve = self.average_curve()
        row = curve[curve["week_number"] == n]
        if row.empty:
            raise ValueError(f"no cohort reached week {n}")
        return float(row["retention_rate"].iloc[0])
