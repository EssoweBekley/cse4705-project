import csv
from pathlib import Path


ROOT = Path(__file__).parents[1]
MODEL_OUTPUTS = ROOT / "data" / "out" / "modeling" / "20250101_20250129"


def read_csv(name: str) -> list[dict[str, str]]:
    with (MODEL_OUTPUTS / name).open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def test_graph_model_decision_has_rolling_origin_evidence() -> None:
    report = (ROOT / "FINAL_RESULTS.md").read_text(encoding="utf-8")
    summary = read_csv("rolling_origin_neural_summary.csv")

    assert "SpatialTemporalGRU" in report
    assert "full STGCN/DCRNN" in report
    assert {row["model"] for row in summary} == {"GRU", "SpatialTemporalGRU"}
    assert len(summary) == 12


def test_xgboost_is_excluded_from_final_fair_ranking() -> None:
    report = (ROOT / "FINAL_RESULTS.md").read_text(encoding="utf-8")
    final_rows = read_csv("final_model_comparison.csv")

    assert "XGBoost is excluded" in report
    assert "XGBoost" not in {row["model"] for row in final_rows}


def test_final_report_recommendations_have_supporting_rows() -> None:
    report = (ROOT / "FINAL_RESULTS.md").read_text(encoding="utf-8")
    winners = read_csv("final_model_winners.csv")

    assert "Manhattan | 30 min | Persistence" in report
    assert "Brooklyn | 60 min | Persistence" in report
    assert "Queens | 30 min | SpatialTemporalGRU" in report
    assert len(winners) == 6
    assert {row["borough"] for row in winners} == {
        "Manhattan",
        "Brooklyn",
        "Queens",
    }


def test_primary_artifacts_are_present_without_superseded_outputs() -> None:
    required = [
        "final_model_comparison.csv",
        "final_model_winners.csv",
        "final_peak_offpeak_comparison.csv",
        "model_mae_bootstrap_intervals.csv",
        "stage5_stage6_common_mask_comparison.csv",
        "rolling_origin_baseline_summary.csv",
        "rolling_origin_neural_summary.csv",
    ]
    for name in required:
        assert (MODEL_OUTPUTS / name).exists(), name

    superseded = [
        "stage5_model_comparison.csv",
        "stage5_stage6_comparison.csv",
        "baseline_results.csv",
        "persistence_results_by_borough.csv",
        "xgboost_results_manhattan.csv",
    ]
    assert not any((MODEL_OUTPUTS / name).exists() for name in superseded)
