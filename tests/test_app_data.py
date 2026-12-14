import pandas as pd

from app.data import CSV_FILES, ResultsData


def test_missing_files_give_none(tmp_path):
    pd.DataFrame({"step": ["view"], "reached": [5]}).to_csv(tmp_path / "funnel.csv", index=False)
    data = ResultsData(tmp_path)
    funnel = data.table("funnel")
    assert list(funnel["reached"]) == [5]
    for name in CSV_FILES:
        if name != "funnel":
            assert data.table(name) is None
    assert data.sizing_text() is None


def test_reads_sizing_text(tmp_path):
    (tmp_path / "experiment_sizing.md").write_text("# sizing\n")
    assert ResultsData(tmp_path).sizing_text() == "# sizing\n"
