# Project Status

## Project objective

Forecast NYC traffic speed 30 and 60 minutes ahead using the prepared
five-minute traffic panel. The current modeling scope is Manhattan, Brooklyn,
and Queens.

For a beginner-friendly explanation of the full workflow, see
[`PROJECT_GUIDE.md`](PROJECT_GUIDE.md).

## Completed

### Data preparation

- Download and preparation workflows exist in
  [`01_download_traffic_data.py`](01_download_traffic_data.py) and
  [`02_prepare_traffic_data.ipynb`](02_prepare_traffic_data.ipynb).
- The committed panel contains 801,792 rows, 96 links, and 8,352 five-minute
  timestamps covering January 1-29, 2025.
- Borough metadata was repaired from link-level values where necessary.

### Spatial inputs

- [`03-04_build_geometry_adjacency.ipynb`](03-04_build_geometry_adjacency.ipynb)
  produces link-geometry Gaussian matrices for all five boroughs.
- [`05.2__gaussian_centroid_adjacency.ipynb`](05.2__gaussian_centroid_adjacency.ipynb)
  produces a separate centroid-distance Gaussian graph for the three modeling
  boroughs.
- Both graph families have matching link-order arrays and mapping CSVs.
  Never use a matrix without its matching link-order file.
- The centroid outputs were validated as square, finite, symmetric, and
  aligned:
  Manhattan 14x14, Brooklyn 6x6, and Queens 37x37.

### Modeling

- [`05.1_model_benchmark.ipynb`](05.1_model_benchmark.ipynb)
  contains the corrected classical and XGBoost benchmark, including the
  shared Stage 2 preprocessing.
- Persistence, historical-average, and XGBoost now use the same preprocessing
  and shared target mask. XGBoost is trained separately per link and horizon,
  with chronological validation and early stopping.
- Current benchmark outputs are in
  `data\out\modeling\20250101_20250129\stage5_fair_link_results.csv` and
  `data\out\modeling\20250101_20250129\stage5_fair_model_comparison.csv`.
- [`05.3__gru_forecast.ipynb`](05.3__gru_forecast.ipynb) trains a
  borough-specific GRU for all three selected boroughs and both horizons.
- The GRU ran successfully on CPU and wrote
  `data\out\modeling\20250101_20250129\stage6_gru_results.csv`. Its test MAE for 30/60 minutes
  was Manhattan 6.62/7.09, Brooklyn 7.92/9.18, and Queens 4.59/4.78.
- [`06.2_common_mask_benchmark.ipynb`](06.2_common_mask_benchmark.ipynb)
  recomputes persistence and historical-average metrics on the GRU's exact
  complete-window test targets. The resulting fair comparison is in
  `data\out\modeling\20250101_20250129\stage5_stage6_common_mask_comparison.csv`, which is an
  intermediate input to the final comparison notebook.

## Known limitations

- The spatial-temporal GRU is the first graph-aware baseline; a full STGCN or
  DCRNN architecture has not been implemented.
- The common-mask report is fair for Persistence, HistoricalAverage, and GRU:
  every borough/horizon group has identical observation counts across those
  models. XGBoost remains in the descriptive report because its current
  per-link implementation was not trained under the complete multi-link
  window contract.
- [`05.4__stgcn_forecast.ipynb`](05.4__stgcn_forecast.ipynb) trains a
  spatial-temporal GRU using the centroid graph with explicit link-order
  validation. It produced
  `data\out\modeling\20250101_20250129\stage7_spatiotemporal_gru_results.csv` for all six
  borough/horizon combinations.
- Both neural notebooks now retain timestamp-level predictions:
  `stage6_gru_predictions.csv` and `stage7_spatiotemporal_gru_predictions.csv`.
- The all-model peak/off-peak comparison uses weekdays 07:00-10:00 and
  16:00-19:00 as peak periods.
- [`06.1_classical_predictions.ipynb`](06.1_classical_predictions.ipynb)
  now retains timestamp-level Persistence and HistoricalAverage predictions.
  The all-model peak/off-peak report is
  `data\out\modeling\20250101_20250129\final_peak_offpeak_comparison.csv`.
- [`rolling_origin_baselines.ipynb`](rolling_origin_baselines.ipynb)
  evaluates four forward-chaining test folds for Persistence and
  HistoricalAverage. Outputs are
  `rolling_origin_baseline_results.csv` and
  `rolling_origin_baseline_summary.csv`.
- [`final_model_comparison.ipynb`](final_model_comparison.ipynb)
  consolidates the common-mask baselines and spatial-temporal GRU. Its
  outputs are `data\out\modeling\20250101_20250129\final_model_comparison.csv` and
  `data\out\modeling\20250101_20250129\final_model_winners.csv`.
- Current lowest-MAE winners are Persistence for Manhattan and Brooklyn, and
  SpatialTemporalGRU for Queens, at both horizons.
- [`FINAL_RESULTS.md`](FINAL_RESULTS.md) records the current borough-specific
  recommendations and the peak/off-peak interpretation.
- The five-borough geometry graph uses the links retained by the preparation
  notebook. The modeling pipeline and centroid graph apply an additional 85%
  observed-speed coverage threshold, so their link sets can differ.
- Repeated rolling-origin evaluation and bootstrap uncertainty are complete;
  broader uncertainty methods and final write-up decisions remain optional.
- Rolling-origin evaluation is complete for both deterministic baselines and
  neural models.
- [`rolling_origin_neural.ipynb`](rolling_origin_neural.ipynb)
  now retrains GRU and SpatialTemporalGRU across four forward-chaining folds.
  Results are in `rolling_origin_neural_results.csv` and
  `rolling_origin_neural_summary.csv`; all 48 runs have valid non-empty test
  sets.
- [`uncertainty_analysis.ipynb`](uncertainty_analysis.ipynb)
  now estimates 95% MAE intervals with 1,000 moving block-bootstrap
  replicates and 12 five-minute steps per block. Results are in
  `data\out\modeling\20250101_20250129\model_mae_bootstrap_intervals.csv`.
- Training currently runs on CPU unless a compatible CUDA PyTorch installation
  is selected.

## Next steps

1. Use the recommendations and rolling-origin evidence in
   `FINAL_RESULTS.md` for the final write-up.
2. Implement a full STGCN/DCRNN only if required by the project rubric.
3. Retrain XGBoost under the complete multi-link window contract only if it
   must appear in the final ranking.

## Reproducibility order

Use the ordered workflow in [README.md](README.md#reproduce-the-modeling-workflow).
It includes the five-borough geometry analysis and the separate centroid graph
used by SpatialTemporalGRU. The XGBoost benchmark in `05.1_model_benchmark.ipynb`
is exploratory and is not required for the primary fair ranking.
