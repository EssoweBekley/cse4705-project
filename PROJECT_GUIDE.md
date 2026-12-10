# NYC Traffic-Speed Forecasting: Beginner's Project Guide

This guide explains the project from beginning to end. It is written for
someone who understands basic Python but is new to traffic forecasting,
time-series models, and graph neural networks.

## 1. What this project does

The project predicts traffic speed for NYC road links:

- 30 minutes into the future
- 60 minutes into the future

The current modeling area includes:

- Manhattan
- Brooklyn
- Queens

The project compares simple methods with machine-learning and graph-aware
methods. The goal is not only to find the lowest error, but also to test
whether a more complicated model is consistently better than a simple
baseline.

## 2. Important words

### Road link

A road link is one traffic-monitoring segment. The dataset has a `link_id` for
each segment.

### Time step

The data is recorded every five minutes. Therefore:

```text
6 steps  = 30 minutes
12 steps = 60 minutes
```

### Horizon

The horizon is how far ahead the model predicts. A six-step horizon is the
30-minute forecast; a twelve-step horizon is the 60-minute forecast.

### Feature

A feature is an input used by a model. This project uses:

- Previous speed
- Sine and cosine of the time of day
- Sine and cosine of the day of the week

### Target

The target is the speed value the model is trying to predict.

### MAE

Mean Absolute Error is the average absolute difference between prediction and
actual speed:

```text
MAE = average(abs(predicted_speed - actual_speed))
```

Lower is better. If MAE is 5, predictions are off by about 5 speed units on
average.

### RMSE

Root Mean Squared Error penalizes large mistakes more heavily than MAE. Lower
is better.

### sMAPE and filtered MAPE

sMAPE is a percentage error that is safer than ordinary MAPE when speeds are
near zero. Filtered MAPE is calculated only where actual speed is at least 5.

## 3. Repository layout

Important files and folders:

| Location | Purpose |
| --- | --- |
| `01_download_traffic_data.py` | Downloads a bounded raw NYC traffic extract |
| `02_prepare_traffic_data.ipynb` | Cleans raw data and creates the five-minute panel |
| `03-04_build_geometry_adjacency.ipynb` | Builds five-borough link-geometry adjacency matrices |
| `05.1_model_benchmark.ipynb` | Runs corrected classical and XGBoost baselines |
| `05.2__gaussian_centroid_adjacency.ipynb` | Builds centroid-distance graph matrices for the model |
| `05.3__gru_forecast.ipynb` | Trains the temporal GRU |
| `05.4__stgcn_forecast.ipynb` | Trains the graph-aware GRU |
| `06.1_classical_predictions.ipynb` | Saves timestamp-level classical predictions |
| `06.2_common_mask_benchmark.ipynb` | Aligns classical baselines with GRU test windows |
| `final_model_comparison.ipynb` | Builds the overall model comparison |
| `uncertainty_analysis.ipynb` | Calculates bootstrap uncertainty intervals |
| `rolling_origin_baselines.ipynb` | Tests baseline stability across time folds |
| `rolling_origin_neural.ipynb` | Tests neural-model stability across time folds |
| `tests/test_project_validation.py` | Checks final decisions and required artifacts |
| `FINAL_RESULTS.md` | Current conclusions and recommendations |
| `PROJECT_STATUS.md` | Detailed project history and remaining work |

## 4. Set up the environment

From the repository root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

The environment includes Polars, pandas, NumPy, GeoPandas, XGBoost,
PyTorch, Jupyter, and pytest.

If PowerShell prevents activation, run the notebooks using the interpreter
directly:

```powershell
.\.venv\Scripts\python.exe -m jupyter notebook
```

The project currently runs neural models on CPU unless a compatible CUDA
PyTorch installation is available.

## 5. Prepare the traffic data

The prepared panel is already available at:

```text
data\out\traffic_analysis\traffic_panel_5min_20250101_20250129.parquet
```

It contains approximately:

- 801,792 rows
- 96 links
- 8,352 five-minute timestamps
- January 1-29, 2025

To rebuild it:

1. Run `01_download_traffic_data.py`.
2. Make sure the raw CSV is in `data\raw\`.
3. Open `02_prepare_traffic_data.ipynb`.
4. Run its cells from top to bottom.

The preparation process keeps missing values as nulls and adds observation
indicators. Missing values are not automatically treated as real zero-speed
observations.

## 6. Shared modeling preprocessing

The modeling notebooks use the same main preprocessing decisions:

### Borough selection

Only Manhattan, Brooklyn, and Queens are used in the current modeling scope.
The other boroughs remain available in the prepared data and adjacency
outputs.

### Coverage filtering

A link must have at least 85% observed speed coverage:

```python
COVERAGE_THRESHOLD = 0.85
```

This prevents a model from being judged mostly on missing or artificially
filled values.

### Short-gap filling

Consecutive missing speed values are forward-filled only when the gap is at
most six five-minute steps:

```text
6 steps × 5 minutes = 30 minutes
```

Longer gaps remain missing. This is important because filling a multi-hour gap
would invent too much data.

### Time features

Time is cyclical. For example, 23:55 and 00:00 are close in reality even
though their numeric hour values look far apart. Sine and cosine features
represent this wraparound.

## 7. Spatial adjacency matrices

A graph represents which road links are near or connected to other links.
Each matrix row and column represents one road link.

### Link-geometry graph

`03-04_build_geometry_adjacency.ipynb` measures the minimum distance between
road-link polylines in UTM zone 18N. It applies Gaussian distance decay with
a 500 m bandwidth and 1,500 m cutoff across the five boroughs. This graph
answers:

> How close are two road-link geometries?

### Centroid-distance graph

`05.2__gaussian_centroid_adjacency.ipynb` calculates link centroids in a projected
coordinate system, then measures haversine distance between their latitude
and longitude coordinates. It applies:

- Gaussian bandwidth: 500 meters
- Distance cutoff: 3,000 meters
- Coverage threshold: 85%

This graph answers:

> How geographically close are two link centers?

### Matrix alignment

Every matrix must be used with its matching link-ID array:

```text
gaussian_centroid_adjacency_queens.npy
gaussian_centroid_adjacency_queens_link_ids.npy
gaussian_centroid_adjacency_queens_mapping.csv
```

If the link order is different, the model may learn the wrong road
relationships. The graph notebook explicitly checks this alignment.

## 8. Models and when to use them

### Persistence baseline

Persistence predicts that the future speed will equal a recent speed:

```text
future_speed = previous_speed
```

It is simple, fast, and difficult to beat for short-term forecasting. It is
the current recommended model for Manhattan and Brooklyn.

### Historical Average

Historical Average predicts the average speed learned from the training
period. It is useful as a second simple baseline, but it does not react as
quickly to current traffic conditions.

### XGBoost

XGBoost is a tree-based model trained separately by link and horizon in the
Stage 5 notebook. It uses lagged speeds and missing-value indicators.

The existing XGBoost results are useful exploratory results, but XGBoost is
not in the primary final ranking because it was not retrained under the
complete multi-link window contract used by the neural models.

To include XGBoost fairly, retrain it with exactly the same:

- Target timestamps
- Link set
- Test mask
- Missing-value definition
- Metrics

### Temporal GRU

A GRU is a recurrent neural network. It reads a sequence of previous traffic
states and learns temporal patterns.

The project uses:

- 12-step lookback
- Five input features
- 30- and 60-minute horizons
- Training-only normalization
- Chronological train/validation/test splits

Use the temporal GRU when time patterns matter but spatial relationships are
not yet being modeled.

### SpatialTemporalGRU

The graph-aware model first mixes information between neighboring links using
the centroid adjacency matrix. It then uses a GRU to learn temporal patterns.

This is not a full STGCN or DCRNN. It is a simpler graph-aware baseline that
is easier to explain and validate.

It currently performs best overall in Queens, especially off-peak.

## 9. Fair comparison rules

Models must be compared on the same evaluation contract. The fair comparison
uses:

- Same borough
- Same links
- Same target timestamps
- Same horizon
- Same complete-window requirement
- Same target values
- Same error metrics

The common-mask notebook exists because a per-link model can evaluate more
individual targets than a multi-link neural model. Comparing those counts
without correction can make one model appear better simply because it was
tested on easier or more numerous examples.

## 10. Peak and off-peak evaluation

Peak is defined as:

```text
Weekdays 07:00-10:00
Weekdays 16:00-19:00
```

All other timestamps are off-peak. Timestamp-level predictions are saved
before calculating these metrics.

The final all-model report is:

```text
data\out\modeling\20250101_20250129\final_peak_offpeak_comparison.csv
```

## 11. Rolling-origin evaluation

A single train/test split can give a result that depends too much on one time
period. Rolling-origin evaluation repeats the experiment:

```text
Fold 1: train first 50%, validate next 10%, test next 10%
Fold 2: train first 60%, validate next 10%, test next 10%
Fold 3: train first 70%, validate next 10%, test next 10%
Fold 4: train first 80%, validate next 10%, test next 10%
```

The model is retrained for each fold. Mean MAE shows average performance;
standard deviation shows how much performance changes between folds.

The project has completed rolling-origin evaluation for:

- Persistence and HistoricalAverage
- Temporal GRU
- SpatialTemporalGRU

The results are:

```text
data\out\modeling\20250101_20250129\rolling_origin_baseline_summary.csv
data\out\modeling\20250101_20250129\rolling_origin_neural_summary.csv
```

## 12. Bootstrap uncertainty

The uncertainty notebook uses a moving block bootstrap. A block contains 12
five-minute steps, or one hour. Blocks preserve some time dependence while
resampling the test errors.

The output contains:

- Observed MAE
- Lower 95% interval
- Upper 95% interval

This measures test-period sampling uncertainty. It does not replace retraining
on additional datasets or dates.

Output:

```text
data\out\modeling\20250101_20250129\model_mae_bootstrap_intervals.csv
```

## 13. Current conclusions

The current overall recommendations are:

| Borough | Horizon | Recommended model |
| --- | ---: | --- |
| Manhattan | 30 minutes | Persistence |
| Manhattan | 60 minutes | Persistence |
| Brooklyn | 30 minutes | Persistence |
| Brooklyn | 60 minutes | Persistence |
| Queens | 30 minutes | SpatialTemporalGRU |
| Queens | 60 minutes | SpatialTemporalGRU |

The graph model is not automatically better everywhere. Persistence remains
strong in Manhattan and Brooklyn. The graph-aware model is most useful for
Queens, particularly during off-peak periods.

## 14. Run validation tests

Run:

```powershell
python -m pytest tests\test_project_validation.py -q
```

The tests verify:

1. Graph-model decision evidence exists.
2. XGBoost is not incorrectly presented as a fair final result.
3. The final recommendations have supporting result rows.
4. Required artifacts exist and superseded artifacts were removed.

## 15. Complete execution order

Follow the current notebook order in
[README.md](README.md#reproduce-the-modeling-workflow). It includes
`03-04_build_geometry_adjacency.ipynb` for the five-borough spatial analysis
and `05.2__gaussian_centroid_adjacency.ipynb` for the model's graph. The
XGBoost benchmark is a separate exploratory run. Read
[FINAL_RESULTS.md](FINAL_RESULTS.md) for the reported comparisons.

## 16. Optional future work

### Full STGCN or DCRNN

Only implement this if the project rubric specifically requires a named
STGCN or DCRNN architecture. The current SpatialTemporalGRU already provides
a validated graph-aware comparison.

### Fair XGBoost ranking

Only do this if XGBoost must appear in the final ranking. The main work is
aligning its target windows and test mask with the neural models.

### More data

The strongest improvement to confidence would be additional date ranges.
Current results come from one January 2025 extract.

### More robust validation

Additional months, rolling-origin folds, or repeated experiments with
different random seeds would strengthen generalization claims.
