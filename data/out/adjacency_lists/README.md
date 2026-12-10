# Spatial adjacency outputs

Each adjacency notebook has an editable Parquet input path near the top. It
uses the panel filename to write graphs under
`data/out/adjacency_lists/<period>/`. Every matrix must be paired with its
matching link-ID array so its rows and columns align with that period's traffic
panel.

## Five-borough link-geometry matrices

[`03-04_build_geometry_adjacency.ipynb`](../../../03-04_build_geometry_adjacency.ipynb)
uses the selected panel's road-link polylines. Its outputs are in the period's
`geometry/` subfolder. It projects the polylines to UTM zone 18N, measures the
minimum distance between each pair within a borough, and
uses a 500 m Gaussian bandwidth with a 1,500 m cutoff. For each borough it
writes:

- `spatial_adjacency_geo_<borough>.npy` — adjacency matrix;
- `spatial_adjacency_geo_<borough>_link_ids.npy` — row and column order;
- `spatial_adjacency_geo_<borough>_mapping.csv` — link IDs and borough.

These outputs need no separate road-network download.

## Model centroid matrices

[`05.2__gaussian_centroid_adjacency.ipynb`](../../../05.2__gaussian_centroid_adjacency.ipynb)
selects links with at least 85% observed speed coverage in Manhattan,
Brooklyn, and Queens. It calculates projected link centroids, measures
haversine distances between them, and uses a 500 m Gaussian bandwidth with a
3,000 m cutoff. It writes matching `gaussian_centroid_adjacency_<borough>`
matrix, link-ID, and mapping files. `05.4__stgcn_forecast.ipynb` reads this
family for the SpatialTemporalGRU model. The graph is rebuilt from the selected
panel so its link order matches the model input.
