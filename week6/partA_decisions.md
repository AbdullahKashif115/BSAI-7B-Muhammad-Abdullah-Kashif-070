# Part A decisions

Prepared by Abdullah | Roll no. 070

| What | How detected | Rule applied | Rows affected |
|---|---|---|---:|
| Duplicate district code D11 | Duplicate `code` key; GeoJSON name matches `Kotla` | Keep the `Kotla` row and drop the conflicting `Kotla City` duplicate | 1 |
| Percent signs in `electrification_pct` | Object dtype; values `88.1%` and `72.9%` | Strip `%` and parse to numeric; retain missing values as missing | 2 |
| Sentinel `-1` in district outage duration | Numeric sentinel check in `outage_minutes` | Convert `-1` to missing, not zero | 2 |
| Implausible D21 household count | 182 households gives 5,939 persons/household, far outside 5.70–7.36 | Repair to 182,000, the missing three digits indicated by the district population and national household total | 1 |
| Mixed daily date formats | ISO parse failed for all slash-form dates | Parse slash dates as DD/MM/YYYY and ISO dates as YYYY-MM-DD | 174 |
| Exact duplicate zone-days | Exact duplicate rows on all fields | Drop exact duplicates, keeping the first copy | 12 |
| Conflicting duplicate zone-days | Multiple rows for the same date and zone with different peak/outage values | Drop the later duplicate because a zone-day has one authoritative report | 3 |
| Missing daily zone-days | Compare all 529 days × 6 zones with observed date-zone keys | Preserve gaps as missing; do not fabricate readings | 128 |
| Sentinel `-1` in `peak_load_mw` | Numeric sentinel check | Convert `-1` to missing, not zero | 46 |
| P4 meter reset | P4 meter reading falls from 21,444,254.8 to 1,180.0, then rises | Add 21,443,074.8 to readings from 2026-02-17 onward to restore a continuous counter | 1 |
| Published generation totals | `All sources/Total` rows sum with the eight parts to 200% | Remove 18 total rows; retain 144 mutually exclusive source parts | 18 |
