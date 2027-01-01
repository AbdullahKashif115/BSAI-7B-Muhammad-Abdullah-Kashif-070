| What | How detected | Rule applied | Rows/columns affected |
| district_code whitespace/case repaired; 300 rows | computed audit / explicit defect check | documented deterministic repair | see affected count |
| categorical spelling normalized; sex/smoking/diet/insurance | computed audit / explicit defect check | documented deterministic repair | see affected count |
| mixed dates parsed by explicit format: 8,767 ISO and 533 dd/mm/yyyy | computed audit / explicit defect check | documented deterministic repair | see affected count |
| operator codes converted to missing: 508 cells | computed audit / explicit defect check | documented deterministic repair | see affected count |
| impossible BMI/DBP set missing and age_band recomputed | computed audit / explicit defect check | documented deterministic repair | see affected count |
| repeated patient_id resolved by latest visit_date; 300 rows removed | computed audit / explicit defect check | documented deterministic repair | see affected count |
| machine labels normalized; duplicate B008 removed | computed audit / explicit defect check | documented deterministic repair | see affected count |
| extra D00 register row removed; 24 districts remain | computed audit / explicit defect check | documented deterministic repair | see affected count |