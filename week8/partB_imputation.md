# Task B: statistics, missingness and imputation

## Abdullah (roll no. 070)

The 31-column statistics table is in `partB_stats.csv`; one line per
usable numeric column includes n, mean, median, mode, sd, IQR, range,
skew, kurtosis, CV and the average selected by the skew rule.

## Missingness mechanism
| column         |   missing |   missing_pct | depends_most_on   |      d | mechanism            |
|:---------------|----------:|--------------:|:------------------|-------:|:---------------------|
| hba1c_pct      |      2555 |         28.39 | glucose_mgdl      | -0.884 | not MCAR             |
| activity_score |       430 |          4.78 | crp_mgl           |  0.122 | consistent with MCAR |
| bmi            |       253 |          2.81 | hdl_mgdl          |  0.238 | not MCAR             |
| albumin_gdl    |       150 |          1.67 | creatinine_mgdl   | -0.221 | not MCAR             |
| vitd_ngml      |        95 |          1.06 | potassium_mmol    |  0.245 | not MCAR             |
| ferritin_ngml  |        70 |          0.78 | chol_total_mgdl   |  0.256 | not MCAR             |
| age_years      |        57 |          0.63 | crp_mgl           |  0.306 | not MCAR             |
| dbp_mmhg       |        48 |          0.53 | sbp_mmhg          | -2.64  | not MCAR             |
| sbp_mmhg       |        12 |          0.13 |                   |  0     | consistent with MCAR |

`hba1c_pct` is not MCAR: it depends most strongly on glucose, and HbA1c
is absent far more often in lower-glucose patients. The file's own
complete-case mean is therefore biased upward.

## Imputation priced
| strategy      |   n_used |   mean |     sd |      r |   sd_vs_complete |   r_vs_complete |
|:--------------|---------:|-------:|-------:|-------:|-----------------:|----------------:|
| complete-case |     6445 | 6.6501 | 0.7964 | 0.9085 |           1      |          1      |
| mean          |     9000 | 6.6501 | 0.6739 | 0.7576 |           0.8462 |          0.8339 |
| median        |     9000 | 6.6529 | 0.6739 | 0.7552 |           0.8462 |          0.8313 |
| regression    |     9000 | 6.4854 | 0.7864 | 0.9337 |           0.9874 |          1.0277 |

Regression imputation on `glucose_mgdl` is the defensible fill: it is
the only strategy that uses the observed missingness mechanism and
moves the mean toward the independently audited 6.48% (filled result:
6.485). Mean-imputation does not repair
the bias and cuts the sd by 15%; it also attenuates the glucose
correlation. Regression-imputed points are fitted values, so the
inflated correlation is partly an artefact of the imputation model.
