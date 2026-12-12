# Queens data checks · 2026-12-11

Read-only exploration of [2024 sales](https://home4.nyc.gov/assets/finance/downloads/pdf/rolling_sales/annualized-sales/2024/2024_queens.xlsx), [2025 sales](https://home4.nyc.gov/assets/finance/downloads/pdf/rolling_sales/annualized-sales/2025/2025_queens.xlsx) and [PLUTO 24v2](https://s-media.nyc.gov/agencies/dcp/assets/files/zip/data-tools/bytes/pluto/nyc_pluto_24v2_csv.zip). Workbook headers are on row 7. Archive includes pluto_24v2.csv, May 2024 dictionary and release notes.

## Recheck the counts

- Filter sales to borough 4, category prefixes 01–03 and SALE PRICE >= $10,000. Match block and lot to QN records with five numeric ZIP digits. Use PLUTO zipcode.
- Count each qualifying transaction. For each 2025 sale, take the same ZIP's eligible prices from the date one year earlier up to but excluding the sale date. Include 2024 history.
- Skip fewer than 20 prices. Count a positive only when SALE PRICE exceeds the median. Aggregate by sale month. No training table or predictions saved.

| Check | Observed | [Bipin's A4 targets](https://github.com/bipin-a/aidi-1100-2026/blob/main/Assignments/Assignment4.md) |
|---|---:|---:|
| Eligible 2025 joined | 7,908 | 7,908 |
| Labelled after skipping 14 | 7,894 | 7,894 |
| January–June positive | 2,030 / 3,750 (54.1%) | 3,750 rows, 54.1% |
| July–December positive | 2,200 / 4,144 (53.1%) | 4,144 rows, 53.1% |

July–December figures are descriptive only. Reserve model evaluation for A4 after selection.

## Candidate fields

Checked exact CSV headers and counted January–June labelled transactions with a nonblank value other than literal 0. This screen measures availability only. Investigate missing or zero values before choosing treatment.

| PLUTO field | Dictionary page | Available / 3,750 | Example |
|---|---:|---:|---|
| zipcode | 10 | 3,750 | 11370 |
| bldgclass | 18 | 3,750 | A5 |
| lotarea | 21 | 3,750 | 1,800 sq ft |
| bldgarea | 22 | 3,733 | 1,224 sq ft |
| unitsres | 29 | 3,733 | 1 |
| yearbuilt | 35 | 3,733 | 1945 |

Example from PLUTO address **19-48 81 STREET**, Queens, NY 11370. Exactly one QN record matched that address and ZIP. A proposed date of 2025-05-15 gives a year-based building age of 80. See A3.md for the approved candidates and illustrative response.
## Repeat sales · development period

Grouped the 3,750 labelled January–June transactions by Queens block and lot. Found 3,678 lots, including 51 with sales on multiple dates. Four rows shared a lot and date with an earlier row in the count. A shared lot and date alone cannot establish duplication.

### Same-day review

Compared all 21 workbook columns for the four matching lot/date pairs in the labelled development period. In the 2025 workbook the row pairs were 3453/3459, 3467/3491, 3476/3518 and 3481/3498. Each differed only in ADDRESS (I) and SALE PRICE (T). No exact duplicates among these pairs. The workbook alone does not establish whether each represents a distinct transfer. Retained all for descriptive counts.

### Lot area · January–June labelled rows

Across 3,750 rows, PLUTO lotarea ranged from 699 to 12,253,428 sq ft. Median 2,837 and inclusive 99th percentile about 12,178. Rechecked the maximum in PLUTO 24v2, Queens block 16350 lot 400. The record shows 1,887 residential units. This is a lot-level measure. Investigate whether it represents the property being sold before deciding on treatment.

### Outlier review · development data only

- Of 3,750 labelled sales, 19 matched the same 12,253,428 sq ft lot above. PLUTO describes a whole parcel, so the area may describe many homes together.
- 17 rows had yearbuilt = 0. All 17 also showed zero bldgarea and unitsres. The PLUTO 24v2 dictionary (p. 35) identifies zero or null construction years as unknown. The other fields require separate interpretation.
- Highest price seen in an eligible comparison window was $14 million. For ZIP 11101 on January 16, 2025, the preceding 12 months included 22 comparisons and their median was $1,495,000. This verifies the recorded amount, not the nature of the transfer.

### Development months

Grouped labelled sales by sale date month using the same eligibility and prior-window rules above. Counts include repeat transactions.

| 2025 | Labelled | Above median |
|---|---:|---:|
| January | 641 | 340 |
| February | 592 | 302 |
| March | 587 | 326 |
| April | 629 | 347 |
| May | 662 | 364 |
| June | 639 | 351 |
| Total | 3,750 | 2,030 |

### Engineered feature feasibility

- PLUTO 24v2 dictionary pp. 22, 29 and 35. Building area covers the lot. Total units include non-residential uses. Construction year can be approximate.
- On 3,750 labelled development rows, 3,733 had positive bldgarea and unitstotal. Of these, 1,570 had multiple units. The other 17 of 3,750 had zero total units, so no ratio can be calculated.
- In 107 development rows unitstotal differed from unitsres. Gross area per total unit is a lot-level average, not a measured dwelling size.

### Numeric overlap · exploratory only

January–June labelled sales with positive building area, positive total units and construction year between 1 and the sale year inclusive. 3,733 rows before imputation. Repeat sales retained. Pearson measures linear association on raw values. Spearman compares ranks with ties averaged.

| Pair | Pearson | Spearman |
|---|---:|---:|
| Residential units and total units | 1.000 | 0.981 |
| Lot area and building area | 0.999 | 0.145 |
| Building area and area per total unit | −0.061 | 0.278 |
| Building age and area per total unit | −0.120 | −0.108 |

Rounded to three decimals. The two unit fields can differ even with a rounded correlation of 1.000. Large parcels can strongly affect raw linear correlations. These descriptive checks do not establish predictive value. Repeat any learned selection inside training folds only.
