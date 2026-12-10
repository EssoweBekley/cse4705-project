# Traffic analysis outputs

This folder contains cleaned traffic panels produced by
[`02_prepare_traffic_data.ipynb`](../../../02_prepare_traffic_data.ipynb).

## Files

`traffic_panel_5min_YYYYMMDD_YYYYMMDD.parquet` contains the selected traffic
links crossed with the shared five-minute time grid. Speed and travel-time
values remain null when no observation exists, and the observation indicator
columns identify measured values.

The current panel is
`traffic_panel_5min_20250101_20250129.parquet`.

Coverage tables, intermediate cleaned observations, and quality checks are
created in memory by the preparation notebook and are not saved here.
