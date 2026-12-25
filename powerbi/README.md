# Power BI: As-Is KPI Baseline Dashboard (build guide)

> **Summary.** The data model, measures and page layout are ready. Build the `.pbix` in Power BI Desktop in about
> 60–90 minutes by following this guide, then save it as `powerbi/MCF_LoanOrigination_Baseline.pbix` and take
> screenshots for the README. **Power BI Desktop runs on Windows only.** On a Mac, use a Windows VM (Parallels or
> UTM), a university Windows lab or virtual desktop, or build in the Power BI web service from the CSVs (fewer
> modelling options).
>
> Data: real BPI Challenge 2017 event log (client name *Meridian Consumer Finance* is fictional). Every table comes
> from `scripts/09_powerbi_export.py`; re-run it after any change to scripts 02–04.

## 1. Load the data

Get Data → Text/CSV → load every file in `powerbi/data/`:

| Table | Grain | Key columns |
|---|---|---|
| `fact_case` | One row per application (31,509) | `case_id`, `start_date`, outcome flags, timings, `n_incomplete`, `touches`, `work_minutes` |
| `fact_offer` | One row per offer (42,995) | `offer_id`, `case_id`, `channel`, `is_returned`, `is_accepted`, `days_to_return` |
| `fact_work_item` | One row per case × work item | `case_id`, `work_item`, `sessions`, `work_minutes` |
| `dim_date` | One row per day, 2016-01-01 to 2017-02-01 | `date`, `month`, `week_start` |
| `dim_work_item` | Work item → lane | `work_item`, `lane` |
| `kpi_targets` | One row per KPI | `kpi`, `baseline`, `provisional_target`, `better`, `target_basis` |
| `funnel`, `variants_top25`, `step_times`, `cycle_decomposition`, `dropoff`, `kpi_by_month` | Pre-aggregated | Use as-is for the matching visuals |

In Power Query, set the types: `start_date` = Date; `case_start` and `outcome_time` = Date/Time; flags = True/False
or Whole number as exported; amounts and days = Decimal.

## 2. Relationships (star schema)

| From | To | Cardinality |
|---|---|---|
| `fact_case[start_date]` | `dim_date[date]` | Many-to-one |
| `fact_offer[case_id]` | `fact_case[case_id]` | Many-to-one (single direction, from case to offer) |
| `fact_work_item[case_id]` | `fact_case[case_id]` | Many-to-one |
| `fact_work_item[work_item]` | `dim_work_item[work_item]` | Many-to-one |

Mark `dim_date` as the date table.

## 3. Measures

Create an empty table `_Measures` and paste the measures from [`measures.dax`](measures.dax). Each measure lists
its **expected value** with no filters applied. Check them against `data/processed/kpi/kpi_baseline.csv` before
building visuals. If a value differs, the column types or relationships are wrong.

## 4. Pages and visuals

Theme: navy `#1F3A5F`, teal `#2A7F8E`, highlight orange `#F47230`, grey `#C9C9C9`. Use one accent colour per
visual; grey for context.

### Page 1: Executive baseline
- **KPI cards (row of 6):** KPI-01 Conversion, KPI-02 Cancellation, KPI-03 Offer return, KPI-05 First-time-complete,
  KPI-06 Cycle time median, KPI-09 Work share.
- **Funnel:** table `funnel`, Category = `stage`, Values = `cases`.
- **Clustered bar:** `dropoff`: cancelled applications by `loss_stage`.
- **Slicers (one row, top):** `dim_date[month]`, `fact_case[ApplicationType]`, `fact_case[origin]`, `fact_case[LoanGoal]`.

### Page 2: Time and waiting
- **100% stacked bar:** `cycle_decomposition`: `pct_of_cycle_time` by `segment` (customer vs Meridian).
- **Table:** `step_times`: segment, median, P90.
- **Column chart:** `fact_case[incomplete_loops_band]` vs [Cycle Time Median Accepted (days)].
- **Line chart:** `dim_date[month]` vs [KPI-06 Cycle Time Median (days)].

### Page 3: Offers and follow-up
- **Clustered column:** `fact_offer[channel]` vs [Offer Median Days to Return] and, as a separate visual, [Offer Return Rate].
- **Histogram (column):** `fact_case[days_offer_to_return]` binned by 1 day (create a bin group), to show the return curve.
- **Card:** [Lost: Offer Never Returned].

### Page 4: Rework and variants
- **Line chart:** `kpi_by_month[month]` vs `KPI-05 First-time-complete rate %`.
- **Table:** `variants_top25`: rank, cases, pct_cases, median_cycle_days, outcome (conditional formatting on outcome).
- **Bar:** `fact_work_item` sessions by `dim_work_item[lane]` and `work_item`.

### Page 5: To-be target comparison
- **Table / bullet-style bar:** `kpi_targets`: `kpi`, `baseline`, `provisional_target`, [Gap to Target], `target_basis`.
- Note on page: "Targets for KPI-01, 02, 03, 05 and accepted-loan cycle time come from the benefits case base scenario
  (doc 12); other KPIs show the best full month of 2016 as a benchmark." The `target_status` column says which.

## 5. Screenshots for the portfolio

Export each page (File → Export → PDF, or a screenshot at 1600 px width) into `powerbi/screenshots/` as
`01_executive.png` … `05_targets.png`. The README links them.
