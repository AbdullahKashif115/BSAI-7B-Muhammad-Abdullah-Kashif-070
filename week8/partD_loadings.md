# Task D: PCA loadings

## Abdullah (roll no. 070)

| component   | top_columns                                                                              |   max_abs_loading |   n_above_0.25 |
|:------------|:-----------------------------------------------------------------------------------------|------------------:|---------------:|
| PC1         | glucose_mgdl -0.41, bmi -0.38, trig_mgdl -0.36, hdl_mgdl +0.35, hba1c_pct -0.35          |            0.4107 |              7 |
| PC2         | vitd_ngml +0.44, hb_gdl +0.43, platelets_k +0.42, ferritin_ngml +0.42, albumin_gdl +0.37 |            0.4354 |              6 |
| PC3         | creatinine_mgdl +0.47, ast_u +0.46, alt_u +0.38, potassium_mmol +0.27, wbc_k +0.27       |            0.4735 |              5 |
| PC4         | dbp_mmhg -0.59, sbp_mmhg -0.56, pulse_bpm -0.40, age_years -0.24, trig_mgdl +0.15        |            0.5863 |              3 |

Five-word component names:
- PC1: metabolic balance, HDL opposite
- PC2: blood and nutrient status
- PC3: liver and kidney stress
- PC4: blood pressure and pulse

The 31-column scale-sensitive run is summarized below:
{'n': 9000, 'p': 31, 'raw': {'pc1_pct': 99.997, 'pc2_pct': 0.003, 'k_for_95pct': 1, 'pc1_top_column': 'income_household_pkr', 'pc1_top_loading': 1.0}, 'standardised': {'pc1_pct': 17.141, 'pc2_pct': 11.426, 'k_for_95pct': 23, 'pc1_top_column': 'glucose_mgdl', 'pc1_top_loading': -0.3811}, 'raw_pc1_column': 'income_household_pkr', 'largest_raw_variance': ('income_household_pkr', 513690864828.0796), 'variance_ratio_max_min': 10922807434856.197, 'note': 'unscaled, PC1 is 100.0% of the variance and it is income_household_pkr; standardised, PC1 is 17.1% and it is glucose_mgdl.'}