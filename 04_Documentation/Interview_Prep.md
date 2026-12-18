# Interview Preparation - Sales Analysis Project

## A. The project in 60 seconds (memorise this)
"I analysed three years of sales data for an office-products retailer - 1,800 orders, about ₹29.48 M in sales. In **Excel** I removed 40 duplicate rows, fixed missing and inconsistent values, and built formula-based summaries with SUMIFS, COUNTIFS, INDEX/MATCH and VLOOKUP plus charts. In **Power BI** I designed a dashboard with six KPI cards, trend, region, category, product, profit-vs-sales and state visuals, slicers, and DAX measures for sales, profit margin, month-over-month growth and year-to-date. The key findings: sales grew 25% in 2025, South is the top region, Technology has 51% of sales but only a 10% margin, and discounts of 20% or more turn orders loss-making."

## B. Workflow in simple words
1. **Get data** - generated a realistic dataset (so I controlled data-quality problems) and kept the untouched original.
2. **Clean** - remove duplicates → fix missing values → standardise text/dates → validate with checks.
3. **Analyse in Excel** - summary tables (pivot-style), formulas, charts, reconciliation to prove totals match.
4. **Model in Power BI** - Sales fact table + Date table, one relationship, DAX measures.
5. **Visualise** - KPI cards, trends, comparisons, slicers.
6. **Insights** - each insight is a calculated fact plus a recommendation.

## C. Questions and answers
**1. How did you handle duplicates?** I defined a duplicate as the same Order ID with identical values in every column. A COUNTIF running count flagged 40 repeats; I kept the first and removed the rest, then verified zero repeated Order IDs remained.

**2. How did you handle missing values - did you just delete rows?** No - deleting would lose real sales. Region was filled from State; missing Discount was derived from price maths (1 − Sales/(Qty×Price)); missing Sales was recalculated from Qty × Price × (1−Discount); unknown customer names became "Unknown Customer"; 6 missing Profit values were imputed using the category margin and *flagged* so they can be excluded. I chose the method per column based on whether the value could be derived.

**3. Which Excel functions did you use and why?** SUMIFS/COUNTIFS/AVERAGEIFS for conditional totals; IF for flags (Loss/Profit); VLOOKUP to bring Sub-Category from a product master; INDEX/MATCH to validate Region against State; RANK for product ranking; DATE/YEAR/MONTH to build month keys; SUMPRODUCT for cleaning-log counts.

**4. VLOOKUP vs INDEX/MATCH vs XLOOKUP?** VLOOKUP looks only to the right and breaks if columns are inserted; INDEX/MATCH looks in any direction and is more robust; XLOOKUP is the modern replacement (any direction, exact match by default, built-in not-found handling) but needs Excel 2021/365. I used VLOOKUP and INDEX/MATCH because they work in every version.

**5. What is a PivotTable and how is it different from your formula tables?** A PivotTable summarises data by dragging fields into Rows/Columns/Values. My summary sheets do the same job with SUMIFS so they are transparent and auditable; the README explains how to insert a native PivotTable on the same data in a minute. (Be upfront that the workbook uses formula-driven pivot-style tables.)

**21. How did you validate your numbers?** Every summary sheet (Monthly, Region, Category, Products, State, Seasonality) is reconciled to the Data total on the Summary sheet - all differences are 0. I also recomputed the totals independently in Python/pandas and they matched to the paisa.

**6. What is your Sales Growth % KPI?** Year-over-year: this year's sales vs the same period last year; for 2025 it is 25.4%. I guarded the measure so it is blank when more than a year is selected, because comparing three years with "last year" would be misleading.

**7. Explain Previous Month Sales and MoM Growth.** `CALCULATE([Total Sales], DATEADD('Date'[Date],-1,MONTH))` re-evaluates sales with the dates shifted one month back; MoM = (current − previous) / previous using DIVIDE. For Nov-2025 it is 110.7% versus Oct-2025.

**8. Why do you need a Date table in Power BI?** Time-intelligence functions need a continuous, gap-free calendar marked as a date table; otherwise YTD and previous-period calculations break or give wrong answers.

**9. Measure vs calculated column?** A column is computed per row when data refreshes and stored; a measure is computed at query time in the current filter context. KPIs should be measures.

**10. What is filter context?** The set of filters (slicers, visual rows, page filters) active when a measure is evaluated. It is why the same `Total Sales` formula returns a different number for each region bar.

**11. Why DISTINCTCOUNT for orders?** It counts each Order ID once, so it stays correct if an order ever has several product lines.

**12. How do the slicers filter every visual?** All visuals use the same data model; a slicer filters the table, and relationships pass the filter to the Date table and measures. *Edit interactions* can exclude a visual.

**13. Which region generates the most revenue?** South with ₹9.94 M (33.7%).

**14. What is your most important insight?** Discounting: margin falls from 21.1% at no discount to -1.5% at 20% and -14.5% at 30%; 107 orders lost money in total. A guard-rail on high-ticket discounts is the clearest improvement.

**15. Why is Technology the biggest category yet not the most profitable?** It is 51.1% of sales but margin is 10.0%; Office Supplies has 32.7% margin and delivers 40.4% of profit from 16.8% of sales.

**16. Is the data real?** No - it is synthetic, generated with a fixed seed so that the results are reproducible. The cleaning, formulas, DAX and analysis are the real skills; I state this openly in the README. (Honesty is better than being caught.)

**17. What are the limitations of your analysis?** No cost/returns/marketing data, only three years (so seasonality is indicative), one product per order, small sample for East/Central, imputed profit on 6 rows.

**18. What would you do next?** Add a forecast (e.g., Excel Forecast Sheet or Power BI forecasting), customer segmentation/RFM, a discount-vs-volume elasticity test, and refresh the dashboard from a database.

**19. How did you decide visual types?** Line for trends over time, bar for ranking categories, donut for a few parts of a whole, scatter for relationships (profit vs sales), map for geography, cards for headline numbers.

**20. A stakeholder says "sales are up, so we are fine". What do you say?** Sales are up 25% but growth is slowing (31% → 25%), margins are flat around 14%, and the biggest products earn thin margins - so revenue growth alone is not the full picture.

## D. Things not to claim
* Do not say the data is real company data.
* Do not say you built native PivotTables unless you follow the README step and add them yourself.
* Do not say you built the `.pbix` unless you complete the Build Guide - then you can say it truthfully and show it.
