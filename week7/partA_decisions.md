# Task A decisions

Abdullah | Roll no. 070

| What | How detected | Rule applied | Rows affected |
|---|---|---|---:|
| Remove D00 | District register has D00 outside the 24-feature D01-D24 GeoJSON join key | A district row without a geography feature and outside the published 24-district population cannot belong to the federation | 1 |
| Repair `d13` and `D 20` district codes | Key uniqueness/join audit showed lower-case and embedded-space variants | Normalize whitespace/case to the canonical D01-D24 key; repair the key, not the district | 2 |
| Repair four concession percentages | Values 0.327, 0.326, 0.361 and 0.426 are fractions, unlike all valid percentage values | Multiply values in [0,1] by 100 because the field is documented as percent | 4 |
| Repair three boardings values | Values 14,551; 14,668; 20,302 are under one boarding per resident and are exactly 1,000 times below their peers | Multiply values below 100,000 by 1,000; the valid row range and source unit identify the factor | 3 |
| Convert two road lengths to missing | `-1` is an operator code and is impossible for a road length | Replace negative lengths with missing; never treat an operator code as zero or a measurement | 2 |
| Canonicalize route modes | `brt` and `Bus Rapid Transit` produced six labels for four real modes | Map variants to `BRT`; preserve Metro, Bus and Ferry | 2 |
| Convert 999 punctuality to missing | 999 is outside the 0-100 percent domain | Replace values outside [0,100] with missing; do not compute a rate from codes | 3 |
| Convert 0 cost recovery to missing | Two rows are a code-like 0, while the field is fare revenue divided by operating cost | Replace exact zero with missing because a zero cost-recovery return is not a measurement in this field | 2 |
| Parse slash-form dates as day/month/year | 385 rows are not in the file's main YYYY-MM-DD format; month-first parsing fails 230 and silently changes 155 | Parse non-main dates explicitly with `%d/%m/%Y`; the control-room text is day-first | 385 |
| Remove seven impossible daily rows | `trips_on_time > trips_operated` is impossible | Drop rows that violate the count hierarchy; they cannot be repaired from the remaining fields | 7 |
| Remove 30 exact resubmissions | Exact duplicate key/value rows occur in one mode and one month | Keep one copy of an exact re-submission; rows are daily control-room returns, not independent events | 30 |
| Keep fare total rows out of parts | The fare file contains 72 `All tickets` rows in addition to 216 product parts | Keep published totals for reconciliation, but exclude `All tickets` from every parts sum; a total plus parts would be 200% | 72 |

The cleaned files are written to `clean/` by `partA_process.py`. The raw files are not modified.
