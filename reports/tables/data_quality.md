# Data quality summary

## Log

```json
{
  "rows_in": 2307192,
  "dup_collision_id": 0,
  "dup_rows": 0,
  "dropped_na_person_counts": 37,
  "coords_outside_nyc_or_zero": 8693,
  "borough_knn_holdout_acc": 0.999086009644174,
  "borough_imputed_rows": 471251,
  "factor1_unknown_pct": 35.676926777784765,
  "veh1_other_pct": 1.191684130455041,
  "veh1_unknown_pct": 1.639421712021949,
  "time_placeholder_pct": 2.0992521091994254,
  "midnight_exact_pct": 1.0913007578597884,
  "weather_missing_pct": 0.0,
  "rows_out": 2307155,
  "cols_out": 75
}
```

## Missing values (%) before / after

| column | before | after |
|---|---|---|
| borough | 29.3 | 8.8 |
| zip_code | 30.4 | 30.4 |
| latitude | 10.4 | 10.8 |
| longitude | 10.4 | 10.8 |
| on_street | 22.2 | 22.2 |
| cross_street | 81.8 | 81.8 |
| off_street | 38.5 | 38.5 |
| factor_1_n | nan | 35.7 |
| factor_2_n | nan | 84.8 |
| factor_3_n | nan | 99.4 |
| factor_4_n | nan | 99.9 |
| factor_5_n | nan | 100.0 |