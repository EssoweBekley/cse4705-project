# NYC Traffic Speed Forecasting

Data download and preprocessing for the CSE 4705 traffic-speed forecasting
project. The data comes from the
[NYC DOT Traffic Speeds dataset](https://data.cityofnewyork.us/Transportation/DOT-Traffic-Speeds/i4gi-tjb9/about_data).

## Quick start

The processed data is already included, so most users can start with the
Parquet file in `data\out\traffic_analysis\`:

```text
data\out\traffic_analysis\traffic_panel_5min_20250101_20250129.parquet
```

To set up the project:

```powershell
py -m venv .venv
.venv\Scripts\Activate
pip install -r requirements.txt
```

The panel contains selected traffic links on a shared 5-minute time grid.
Missing speed and travel-time values are kept as null, with indicator columns
showing whether a value was observed.

## Rebuild the processed data

Raw CSV files are not included in the repository because they are too large for
regular GitHub storage. To download a new extract, run
[01_download_traffic_data.py](01_download_traffic_data.py).

or manualy downlad from [NYC Open Data](https://data.cityofnewyork.us/Transportation/DOT-Traffic-Speeds/i4gi-tjb9/about_data)

 By default, it
saves the file in `data\raw\`.

Name each raw extract with its date range:

```text
data\raw\traffic_YYYYMMDD_YYYYMMDD.csv
```


Then set `BASE` to that date range in
[02_prepare_traffic_data.ipynb](02_prepare_traffic_data.ipynb) and run the cells
from top to bottom. The notebook reads the raw CSV and writes the matching
date-named panel to `data\out\traffic_analysis\`.

## Files

| File | Description |
| --- | --- |
| `01_download_traffic_data.py` | Downloads a bounded NYC traffic extract |
| `02_prepare_traffic_data.ipynb` | Cleans and prepares the traffic data |
| `data\out\traffic_analysis\traffic_panel_5min_YYYYMMDD_YYYYMMDD.parquet` | Prepared modeling panel |
| [`data\out\traffic_analysis\README.md`](data/out/traffic_analysis/README.md) | Traffic analysis output details |
| [`data\out\adjacency_lists\README.md`](data/out/adjacency_lists/README.md) | Spatial adjacency output details |
| [`data\out\README.md`](data/out/README.md) | Output details |
| `documents/` (local only) | Course materials and the source data dictionary; excluded from Git |
| [`PROJECT_STATUS.md`](PROJECT_STATUS.md) | Completed work, limitations, and next steps |

The January 1-29, 2025 extract is the period used for the reported baseline
results. To evaluate another prepared panel, change the Parquet input path near
the top of each modeling notebook. The graph and result folders are derived from
the panel filename, keeping periods separate. Panels should use the project
schema and five-minute time grid.

Intermediate cleaning, aggregation, and coverage tables are used in memory by
the preparation notebook and are not saved as separate Parquet files.

## Build spatial adjacency matrices

[03-04_build_geometry_adjacency.ipynb](03-04_build_geometry_adjacency.ipynb) builds
five borough-level matrices from the road-link polylines in the prepared panel.
It projects the polylines to UTM zone 18N, measures the minimum distance
between each pair, and applies Gaussian weights with a 500 m bandwidth and
1,500 m cutoff. Each matrix has matching link-ID and mapping files named
`spatial_adjacency_geo_<borough>.*` under
`data/out/adjacency_lists/<period>/geometry/`.
This geometry-based workflow needs no separate road-network download.

[05.2__gaussian_centroid_adjacency.ipynb](05.2__gaussian_centroid_adjacency.ipynb) builds the separate
centroid-distance matrices used by SpatialTemporalGRU. It applies the modeling
pipeline's 85% speed-coverage filter in Manhattan, Brooklyn, and Queens.
Run it before `05.4__stgcn_forecast.ipynb`.

## Modeling status

The corrected Stage 5 benchmark and its outputs are documented in
[PROJECT_STATUS.md](PROJECT_STATUS.md). It currently covers persistence,
historical-average, link-aware XGBoost, GRU, and graph-aware GRU models.

## Reproduce the modeling workflow

From the repository root:

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Run the main workflow from the repository root in this order. Set `BASE` in
`02_prepare_traffic_data.ipynb` to match the raw CSV, then set the Parquet input
path in each modeling notebook to the generated panel.

1. `02_prepare_traffic_data.ipynb` — rebuild the processed panel if raw data
   is available. The committed January panel can be used directly.
2. `03-04_build_geometry_adjacency.ipynb` — reproduce and validate the
   five-borough spatial analysis. Its matrices are separate from the model graph.
3. `05.2__gaussian_centroid_adjacency.ipynb` — build the three-borough graph
   used by SpatialTemporalGRU.
4. `05.3__gru_forecast.ipynb` — train the temporal GRU.
5. `05.4__stgcn_forecast.ipynb` — train the graph-aware GRU using step 3's graph.
6. `06.1_classical_predictions.ipynb` — save Persistence and Historical Average
   predictions on the model test windows.
7. `06.2_common_mask_benchmark.ipynb` — align the classical baselines with
   GRU test windows.
8. `final_model_comparison.ipynb` — write overall, winner, and peak/off-peak
   comparisons from the saved predictions.
9. `rolling_origin_baselines.ipynb` and `rolling_origin_neural.ipynb` — check
   stability across time folds.
10. `uncertainty_analysis.ipynb` — calculate bootstrap MAE intervals.

`05.1_model_benchmark.ipynb` is a separate exploratory benchmark that includes
XGBoost. Run it after step 1 if you want those results; the primary fair ranking
uses steps 6–8 instead.

See [FINAL_RESULTS.md](FINAL_RESULTS.md) for recommendations and
[PROJECT_STATUS.md](PROJECT_STATUS.md) for completed work, limitations, and
remaining tasks.

For a beginner-friendly explanation of every stage, model choice, example
command, evaluation rule, and optional next step, see
[PROJECT_GUIDE.md](PROJECT_GUIDE.md).

Run the focused project validation tests with:

```powershell
python -m pytest tests\test_project_validation.py -q
```
