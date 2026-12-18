# DAX Measures Documentation

**Model:** one fact table `Sales` (the cleaned CSV, 1,800 rows) + a `Date` table. Relationship: `Date[Date]` 1 → `Sales[Order Date]` many (single direction). All code is in [`03_PowerBI/DAX_Measures.dax`](../03_PowerBI/DAX_Measures.dax).

> **Honest testing note:** Power BI Desktop is not available in the environment where this project was built, so the DAX was **not executed** there.
> Instead, every measure's logic was reproduced in pandas on the same data and the **expected values are listed below**.
> When you build the report, your cards must match these numbers - that is your validation step.

## 1. Date table
```DAX
Date = ADDCOLUMNS(CALENDAR(DATE(YEAR(MIN(Sales[Order Date])),1,1), DATE(YEAR(MAX(Sales[Order Date])),12,31)),
   "Year",YEAR([Date]), "Quarter","Q"&ROUNDUP(MONTH([Date])/3,0), "Month No",MONTH([Date]),
   "Month",FORMAT([Date],"mmm"), "Month Year",FORMAT([Date],"mmm yyyy"), "Month Start",DATE(YEAR([Date]),MONTH([Date]),1))
```
Why: time-intelligence functions (`DATEADD`, `TOTALYTD`, `SAMEPERIODLASTYEAR`) need a continuous calendar with no gaps. The table spans whole years (Jan-2023 → Dec-2025) so YTD is correct. Mark it as a date table.

## 2. Measures
| Measure | DAX | How it works | Why it matters | Expected value (from data) |
|---|---|---|---|---|
| Total Sales | `SUM(Sales[Sales Amount])` | Adds up the Sales Amount column for whatever rows the current filters leave (region, category, dates...). | Base measure - everything else builds on it. | ₹29.48 M |
| Total Profit | `SUM(Sales[Profit])` | Adds up Profit for the filtered rows. | Shows how much money is left after cost. | ₹4.00 M |
| Total Orders | `DISTINCTCOUNT(Sales[Order ID])` | Counts each Order ID once. Using DISTINCTCOUNT (not COUNT) stays correct even if an order ever has several lines. | Order volume. | 1,800 |
| Total Quantity | `SUM(Sales[Quantity])` | Total units sold. | Volume sold, independent of price. | 11,600 |
| Profit Margin % | `DIVIDE([Total Profit],[Total Sales])` | Ratio of two measures. DIVIDE returns blank instead of an error when sales are 0. | Profitability; always compute as ratio of totals, never average the row margins. | 13.58% |
| Avg Order Value | `DIVIDE([Total Sales],[Total Orders])` | Average rupee value per order. | Shows whether customers buy bigger baskets. | ₹16,376 |
| Previous Month Sales | `CALCULATE([Total Sales], DATEADD('Date'[Date],-1,MONTH))` | CALCULATE re-runs Total Sales after DATEADD shifts the visible dates back one month. | Needs a proper Date table. Meaningful when the visual is at month level. | Nov-2025 shows ₹839,048 (the Oct-2025 sales) |
| MoM Growth % | `DIVIDE([Total Sales]-[Previous Month Sales],[Previous Month Sales])` | (This month - last month) / last month. | Short-term momentum; very noisy in a seasonal business. | Nov-2025 = 110.7% |
| YTD Sales | `TOTALYTD([Total Sales],'Date'[Date])` | Running total from 1-Jan to the current date in context, restarting each year. | Progress within a year; works because the Date table covers whole years. | Nov-2025 = ₹11,047,912 |
| Sales Previous Year | `CALCULATE([Total Sales], SAMEPERIODLASTYEAR('Date'[Date]))` | Same dates, one year earlier. | Helper for the growth KPI. | - |
| Sales Growth % | `IF(days>366, BLANK(), DIVIDE(Sales - SalesPY, SalesPY))` | Year-over-year growth. Guarded so it shows blank when more than one year is selected (the comparison would be meaningless). | Headline growth KPI. Select Year = 2025 in the slicer. | Year 2025 = 25.4% |
| Loss Making Orders | `CALCULATE([Total Orders], Sales[Profit] < 0)` | Counts orders whose profit is negative (a Boolean filter inside CALCULATE). | Highlights discount damage. | 107 |
| Avg Discount % | `AVERAGE(Sales[Discount])` | Mean discount per order line. | Compare across regions. | 7.8% |
| Sales % of Total | `DIVIDE([Total Sales], CALCULATE([Total Sales], ALLSELECTED()))` | Share of what is currently visible/selected. ALLSELECTED ignores the visual's own grouping but keeps slicers. | Contribution %, e.g. donut chart. | e.g. Technology = 51.1% |

## 3. Validation checklist (expected values for the finished report)

| Filter state | Measure | Must show |
|---|---|---|
| No filters | Total Sales | ₹29,476,119 |
| No filters | Total Profit | ₹4,003,684 |
| No filters | Total Orders / Quantity | 1,800 / 11,600 |
| No filters | Profit Margin % | 13.58% |
| Year = 2025 | Total Sales / Sales Growth % | ₹12,251,441 / 25.38% |
| Year = 2024 | Total Sales / Sales Growth % | ₹9,771,067 / 31.09% |
| Region = West, Year = 2025 | Total Sales | ₹3,813,087 |
| Category = Technology, Year = 2025 | Total Sales / Profit | ₹6,260,786 / ₹611,711 |
| Month = Nov 2025 | Total Sales / Previous Month Sales / MoM % | ₹1,767,962 / ₹839,048 / 110.71% |
| Month = Nov 2025 | YTD Sales | ₹11,047,912 |
| Month = Dec 2025 | YTD Sales (= full-year 2025) | ₹12,251,441 |

If a number differs, check (1) the relationship direction, (2) the Date table is marked, (3) the CSV was loaded from `Cleaned_Sales_Dataset.csv`, not the original.

## 4. Common interview traps
* **Measure vs calculated column:** measures recalculate with filters (use for KPIs); columns are computed once per row at refresh.
* **Filter context:** a measure placed in a visual grouped by Region is evaluated once per region, with that region filtered - that is why one `Total Sales` formula works everywhere.
* **Why `DIVIDE` not `/`:** safe divide-by-zero handling.
* **`DATEADD` vs `SAMEPERIODLASTYEAR`:** both shift dates; `SAMEPERIODLASTYEAR` is just the fixed "-1 year" version.
