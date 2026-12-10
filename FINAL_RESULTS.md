# Final Results and Model Selection

## Main findings

- In the January shared-window comparison, Persistence had the lowest MAE
  in Manhattan and Brooklyn. SpatialTemporalGRU had the lowest MAE in Queens.
- In both rolling-origin runs, SpatialTemporalGRU had lower mean MAE than GRU
  in Manhattan and Queens, while GRU led in Brooklyn at both horizons.
- The longer run reproduced that ranking between the neural models. Whether
  more training data improves accuracy remains open.

## January evaluation setup

The traffic panel covers **January 1–29, 2025** in five-minute bins. The
primary model comparison uses a chronological 70% training, 15% validation,
and 15% test split. Saved test predictions begin on January 25 at 15:35 and
continue through January 29; the last available timestamp varies by borough
and horizon because incomplete windows are excluded. These results describe
this January period, not a second month or season.

The primary comparison uses the complete multi-link test windows shared by
Persistence, HistoricalAverage, GRU, and SpatialTemporalGRU. Metrics are MAE,
RMSE, sMAPE, and filtered MAPE for actual speeds at least 5. Peak means
weekday 07:00-10:00 or 16:00-19:00; all other timestamps are off-peak.

The source files are:

- [final_model_comparison.csv](data/out/modeling/20250101_20250129/final_model_comparison.csv)
- [final_peak_offpeak_comparison.csv](data/out/modeling/20250101_20250129/final_peak_offpeak_comparison.csv)

## Recommended model by borough and horizon

| Borough | Horizon | Overall recommendation | Overall MAE |
| --- | ---: | --- | ---: |
| Manhattan | 30 min | Persistence | 5.54 |
| Manhattan | 60 min | Persistence | 6.31 |
| Brooklyn | 30 min | Persistence | 5.42 |
| Brooklyn | 60 min | Persistence | 6.40 |
| Queens | 30 min | SpatialTemporalGRU | 4.53 |
| Queens | 60 min | SpatialTemporalGRU | 4.67 |

## Peak and off-peak interpretation

The lowest-MAE model in each period is shown below. Peak means weekdays
07:00-10:00 or 16:00-19:00; all other timestamps are off-peak. These are
January 2025 test results from
[final_peak_offpeak_comparison.csv](data/out/modeling/20250101_20250129/final_peak_offpeak_comparison.csv).

| Borough | Horizon | Peak winner (MAE) | Off-peak winner (MAE) |
| --- | ---: | --- | --- |
| Manhattan | 30 min | Persistence (6.18) | Persistence (5.40) |
| Manhattan | 60 min | Persistence (7.70) | Persistence (5.99) |
| Brooklyn | 30 min | Persistence (4.36) | Persistence (5.66) |
| Brooklyn | 60 min | Persistence (5.34) | Persistence (6.62) |
| Queens | 30 min | Persistence (6.21) | SpatialTemporalGRU (4.26) |
| Queens | 60 min | SpatialTemporalGRU (6.48) | SpatialTemporalGRU (4.43) |

The complete CSV includes every model's MAE, RMSE, sMAPE, filtered MAPE, and
observation count for each borough, horizon, and period.

## Bootstrap uncertainty

The table shows the primary overall winner for each borough and horizon,
evaluated separately during peak and off-peak periods. Each cell gives MAE
followed by its **95% bootstrap interval**. The analysis resamples one-hour
blocks of test errors 1,000 times; it does not retrain the models. The
[full output](data/out/modeling/20250101_20250129/model_mae_bootstrap_intervals.csv) includes
all four models.

| Borough | Horizon | Overall winner | Peak MAE [95% interval] | Off-peak MAE [95% interval] |
| --- | ---: | --- | ---: | ---: |
| Manhattan | 30 min | Persistence | 6.18 [5.36, 7.04] | 5.40 [5.06, 5.77] |
| Manhattan | 60 min | Persistence | 7.70 [6.69, 8.80] | 5.99 [5.61, 6.39] |
| Brooklyn | 30 min | Persistence | 4.36 [3.71, 5.01] | 5.66 [5.18, 6.10] |
| Brooklyn | 60 min | Persistence | 5.34 [4.54, 6.12] | 6.62 [6.14, 7.17] |
| Queens | 30 min | SpatialTemporalGRU | 6.55 [5.20, 8.59] | 4.26 [3.90, 4.64] |
| Queens | 60 min | SpatialTemporalGRU | 6.48 [5.17, 9.41] | 4.43 [3.99, 4.88] |

## Rolling-origin results across periods

### January rolling-origin results

The following tables report mean MAE across four forward-chaining folds,
with the standard deviation in parentheses. Lower values indicate smaller
forecast errors. The baseline and neural notebooks use different validation
and test-block placement, so compare models **within each table**, not their
MAE values across the two tables.

**Classical baselines** —
[full summary](data/out/modeling/20250101_20250129/rolling_origin_baseline_summary.csv):

| Borough | Horizon | Persistence | Historical Average |
| --- | ---: | ---: | ---: |
| Manhattan | 30 min | 5.55 (0.19) | 7.24 (0.14) |
| Manhattan | 60 min | 6.42 (0.46) | 7.18 (0.17) |
| Brooklyn | 30 min | 6.35 (0.11) | 10.29 (0.66) |
| Brooklyn | 60 min | 7.33 (0.27) | 10.29 (0.66) |
| Queens | 30 min | 4.38 (0.29) | 6.73 (0.76) |
| Queens | 60 min | 5.40 (0.59) | 6.69 (0.75) |

**Neural models** —
[full summary](data/out/modeling/20250101_20250129/rolling_origin_neural_summary.csv):

| Borough | Horizon | GRU | SpatialTemporalGRU |
| --- | ---: | ---: | ---: |
| Manhattan | 30 min | 6.36 (1.42) | 6.16 (1.56) |
| Manhattan | 60 min | 7.01 (1.84) | 6.75 (1.80) |
| Brooklyn | 30 min | 7.09 (1.88) | 7.22 (1.87) |
| Brooklyn | 60 min | 7.81 (2.30) | 7.85 (2.01) |
| Queens | 30 min | 5.10 (0.79) | 4.92 (0.67) |
| Queens | 60 min | 5.29 (0.55) | 5.21 (0.61) |

Across these folds, Persistence has lower mean MAE than Historical Average
in every borough and horizon. SpatialTemporalGRU has lower mean MAE than GRU
in Manhattan and Queens, while GRU is slightly lower in Brooklyn.

### April–May 2025 rolling-origin results

We retrained the temporal GRU and SpatialTemporalGRU across four chronological
folds using the April 1–May 31 panel. The table shows mean absolute error
(MAE) across folds in mph. Lower is better.

| Borough | Horizon | GRU | SpatialTemporalGRU |
| --- | ---: | ---: | ---: |
| Manhattan | 30 min | 6.11 | **5.70** |
| Manhattan | 60 min | 6.84 | **6.65** |
| Brooklyn | 30 min | **4.16** | 4.42 |
| Brooklyn | 60 min | **5.05** | 5.22 |
| Queens | 30 min | 6.16 | **5.97** |
| Queens | 60 min | 6.63 | **6.52** |

SpatialTemporalGRU had lower mean MAE at both horizons in Manhattan and
Queens, while GRU had lower mean MAE at both horizons in Brooklyn. This is the
same borough pattern as in the January rolling-origin comparison. The
April–May mean differences ranged from 0.12 to 0.41 mph, so the gains were
modest. These results compare the two neural models. The
[full April–May summary](data/out/modeling/20250401_20250531/rolling_origin_neural_summary.csv)
also includes RMSE and the standard deviation across folds.

### Does training on a longer period improve forecasts?

Compared with January, both neural models had lower mean MAE at both horizons
in Manhattan and Brooklyn, and higher mean MAE at both horizons in Queens.
The runs used different training and test dates, and the coverage filter can
select different links. These results show that the relative ranking held
across both periods, but they cannot isolate the effect of training on more
data. To measure that effect, train on shorter and longer histories ending
at the same date, then score both on the same later test windows and links.

## Limitations

- XGBoost is excluded from the primary fair table because its current
  per-link implementation was not trained under the complete multi-link
  window contract.
- The graph model is a spatial-temporal GRU baseline, not a full STGCN or
  DCRNN.
- The primary model ranking and bootstrap intervals use the January extract.
  The April–May evaluation retrains the neural models within that separate
  period and compares them across four folds.
- The primary comparison uses one chronological split. The rolling-origin
  summaries show how performance changes across folds within the same period.
- The bootstrap intervals quantify test-period sampling uncertainty, not
  variation from retraining or from a new data period.

## Remaining optional work

1. Implement a full STGCN/DCRNN only if the project rubric requires it; the
   validated SpatialTemporalGRU is the current graph-aware baseline.
2. Retrain XGBoost under the complete-window contract only if XGBoost must
   appear in the final fair ranking.
