# Benefits Case

| Field | Value |
|---|---|
| Document ID | MCF-LO-12 |
| Version | 1.0 |
| Status | Reviewed with Finance and sponsor (simulated) |
| Owner | Jayesh, Business Analyst |
| Date | 2026-12-25 |
| Model | [`excel/benefits_model.xlsx`](../excel/benefits_model.xlsx) (live), built from `scripts/05_benefits_model.py` → `data/processed/benefits/` |

> **Summary.** In the base case, Option B adds about **1,230 accepted loans a year**: 1,086 from recovered offer
> returns and 144 from fewer cancellations during document collection. It also saves **1,197 staff hours a year**.
>
> | Base case | Value |
> |---|---|
> | Benefit per year at full adoption | **€716,838** |
> | Benefits / costs over 3 years | €1,934,124 / €1,240,852 |
> | 3-year NPV | **€540,263** |
> | 3-year ROI | **55.9%** |
> | Payback | **Month 20** |
>
> - **Upside and downside.** The optimistic case reaches an NPV of €3.17 million. In the pessimistic case
>   (best-month targets, low margin, high costs) the NPV is −€1.32 million.
> - **The result depends mostly on one number:** how far the offer return rate (KPI-03) rises. Break-even needs
>   +2.81 points (69.41% to 72.22%); the base case assumes +4.56.
> - **Release 1 alone (Option A) pays back in month 8** with a 3-year NPV of €554,001. The extra R2/R3 build
>   roughly breaks even over 3 years (−€13,738) and adds €348,505 over 5 years.
>
> **Recommendation:** fund Release 1 now. Release R2/R3 funding only if Release 1 lifts the offer return rate by at
> least 1.82 points within 8 weeks, which is what the base case expects from Release 1.
>
> ⚠️ **Margin, payout, staff cost, IT cost, ramp and release-share inputs are simulated for portfolio purposes**
> (A-20 to A-32, A-40 to A-45). Volumes, baselines and KPI targets are real, from the 2016 event log, and the
> targets are levels the process already achieves for some cases or months.

---

## 1. How the benefits are calculated

Three levers, each linked to a to-be change and anchored in the data. Benefits that would double-count are left
out (the online-applicant gap is inside L1, because its high target *is* the staff-created return rate).

| Lever | Change | Logic | Key data inputs (real) |
|---|---|---|---|
| **L1 Recovered offer returns** | TB-01, TB-03, TB-05 | (target − baseline offer return rate) × 31,362 applications with an offer sent × 0.7593 accept ratio of late returns × payout rate × €18,909 average accepted amount × contribution % | Baseline 69.41%; accept ratio from offers still out at day 14 (24.6% accepted ÷ 32.4% returned) |
| **L2 Staff hours saved** | TB-02, TB-06 | Share of looped cases avoided × 5,752 extra staff hours a year caused by loops × staff cost | Extra hours = staff minutes in looped cases above the no-loop level (doc 05, H-01) |
| **L3 Document-stage cancellations avoided** | TB-02, TB-06 | Share of looped cases avoided × 876 cancellations while waiting for documents × 0.7914 accepted share of returned applications × payout × amount × contribution % | 876 from the drop-off analysis (doc 05 §4) |

**Targets** (all scenarios use real benchmarks):

| Target | Pessimistic | Base | Optimistic | Basis |
|---|---|---|---|---|
| KPI-03 offer return rate (baseline 69.41%) | 71.13% | 73.97% | 76.81% | Best full month 2016 / midpoint / staff-created applications |
| KPI-05 first-time-complete (baseline 31.40%) | 38.71% | 45.68% | 52.65% | Best full month 2016 / midpoint / limit-raise applications |

**Not monetised (upside):** shorter cycle time, better customer experience, and staff time moved from untargeted
day-4 calls to targeted day-7+ calls.

## 2. Benefits by scenario

Source: `benefits/summary.csv`.

| Annual benefit at full adoption | Pessimistic | Base | Optimistic |
|---|---|---|---|
| Additional offers returned | 539 | 1,430 | 2,321 |
| Additional accepted loans (L1) | 410 | 1,086 | 1,762 |
| L1 revenue benefit | €139,407 | €585,186 | €1,306,176 |
| Document-stage cancellations recovered (L3) | 93 | 182 | 271 |
| L3 revenue benefit | €25,144 | €77,771 | €159,180 |
| Share of looped cases avoided | 10.7% | 20.8% | 31.0% |
| Staff hours saved (L2) | 613 | 1,197 | 1,782 |
| L2 capacity benefit | €21,453 | €53,882 | €98,000 |
| **Total benefit per year** | **€186,004** | **€716,838** | **€1,563,355** |

## 3. Costs

From the option costing (doc 07; `options/option_costs.csv`). The pessimistic benefit scenario is paired with the
high cost scenario, and the optimistic with the low.

| Option B | Pessimistic | Base | Optimistic |
|---|---|---|---|
| One-time cost (build, contingency, training) | €954,940 | €679,560 | €482,080 |
| Annual run cost (from Release 2) | €342,280 | €204,106 | €112,704 |

## 4. Cash flow, ROI and payback

Monthly model, 36 months. One-time cost is spread over the 5 build months. Benefits start the month after each
release (R1 month 2, R2 month 4, R3 month 7) and ramp up over the adoption period.

![Cumulative cash flow](img/cashflow.png)

| 3-year result | Pessimistic | Base | Optimistic |
|---|---|---|---|
| Benefits | €487,465 | €1,934,124 | €4,321,503 |
| Costs | €1,896,210 | €1,240,852 | €792,016 |
| Net | −€1,408,745 | €693,273 | €3,529,487 |
| **NPV** | **−€1,323,200** | **€540,263** | **€3,171,564** |
| **ROI** | −74.3% | **55.9%** | 445.6% |
| ROI, revenue only (no capacity benefit) | −77.1% | 44.8% | 413.2% |
| **Payback month** | Not within 3 years | **20** | 7 |

## 5. Sensitivity

![Tornado](img/tornado.png)

The offer return target alone swings 3-year NPV by €1,754,936. The contribution margin, a simulated input that
Finance must confirm, swings it by €1,054,512. Costs matter less.

**Two-way sensitivity:** 3-year NPV by offer-return uplift and contribution margin (`benefits/grid_npv.csv`).

| Uplift (pts) | 2.0% | 2.5% | **3.0%** | 3.5% | 4.0% |
|---|---|---|---|---|---|
| 1.72 (best month) | −€571,972 | −€454,589 | −€337,205 | −€219,822 | −€102,438 |
| 2.5 | −€411,309 | −€253,760 | −€96,210 | €61,339 | €218,888 |
| 3.0 | −€308,320 | −€125,023 | €58,273 | €241,570 | €424,866 |
| 4.0 | −€102,341 | €132,450 | €367,241 | €602,032 | €836,823 |
| **4.56 (base)** | €13,006 | €276,635 | **€540,263** | €803,891 | €1,067,519 |
| 6.0 | €309,615 | €647,396 | €985,176 | €1,322,956 | €1,660,737 |
| 7.4 (staff-created level) | €597,985 | €1,007,858 | €1,417,731 | €1,827,603 | €2,237,476 |

**Break-even** (base inputs): +2.81 points of offer return rate (72.22%), or 882 more offers returned a year.

## 6. Option A vs Option B: what the data says about the gate

Source: `benefits/horizon.csv`.

| Case (base inputs) | 3-year NPV | 5-year NPV | Payback month |
|---|---|---|---|
| Option A only (Release 1) | €554,001 | €943,832 | 8 |
| Option B (all releases) | €540,263 | €1,292,337 | 20 |
| **Increment: R2 + R3 over A** | **−€13,738** | **€348,505** | — |
| Option A only, pessimistic | −€68,736 | −€19,896 | 55 |
| Option B, pessimistic | −€1,323,200 | −€1,536,152 | — |

**What this means**

1. **Release 1 is the no-regret move.** It costs €113,580 one-time and pays back in month 8 in the base case. Even
   in the pessimistic case it nearly breaks even over 5 years.
2. **R2 and R3 are an investment decision, not a given.** Their value only exceeds their cost over 5 years, and only if
   the offer-return uplift holds. That is why doc 07 put a gate after Release 1.
3. **The gate threshold comes from this model:** Release 1 is expected to deliver 1.82 points of the 4.56-point uplift
   (offer return rate 71.23%). If 6–8 weeks of live data after Release 1 show at least that, fund R2/R3. If not,
   stop after Release 1 and re-plan.

## 7. Benefits realisation plan

| Benefit | KPI | Baseline (2016) | Base target | Measured by | Owner | Review |
|---|---|---|---|---|---|---|
| More offers returned | KPI-03 offer return rate | 69.41% | 73.97% | Dashboard (FR-27) | Head of Consumer Lending | Monthly; gate after R1 |
| Fewer cancellations | KPI-02 cancellation rate | 33.21% | 28.28% | Dashboard | Head of Consumer Lending | Monthly |
| More accepted loans | KPI-01 conversion rate | 54.85% | 58.76% | Dashboard | Head of Consumer Lending | Monthly |
| Complete files first time | KPI-05 first-time-complete | 31.40% | 45.68% | Dashboard; reason codes (DR-04) | Validation lead | Monthly |
| Faster decisions | Cycle time, accepted loans (median days) | 14.82 | 12.12 | Dashboard | Validation lead | Monthly |
| Staff time released | Staff hours on incomplete-file work | 5,752 extra hours/year | −1,197 hours/year | Work sessions in event log | Operations manager | Quarterly |

*KPI-01 and KPI-02 targets are projections from the model (`benefits/kpi_targets.csv`); the others are the base
scenario targets. Finance validates realised benefits at 6 and 12 months after Release 3.*

## 8. Assumptions and how to change them

Every input is on the **Inputs** sheet of the Excel model (blue cells). Change the scenario in cell C4 or overwrite
any input, and the Benefits, Cashflow and Summary sheets recalculate. A check cell on the Summary sheet confirms the
workbook matches the Python model for the unmodified scenarios (verified for all three). The full assumption list
with sensitivity ranges is in [`assumptions.md`](assumptions.md).
