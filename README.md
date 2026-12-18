# Sales Data Analysis & Interactive Dashboard (Excel + Power BI)

An end-to-end, portfolio-grade analysis of a sales dataset: data generation → cleaning → Excel analysis → Power BI design (DAX, theme, build guide) → business insights → interview prep.

> **Please read - what is and isn't in this package**
> | Item | Status |
> |---|---|
> | Dataset (original + cleaned) | ✅ Created and validated |
> | Excel workbook (formulas, lookups, charts, validation) | ✅ Created, recalculated, **0 formula errors**, totals reconciled |
> | Native Excel **PivotTables** | ⚠️ Not embedded - the file-creation library cannot create them. Equivalent **formula-driven pivot-style tables** (SUMIFS/COUNTIFS) are included; a 1-minute how-to for adding real PivotTables is below |
> | Power BI **.pbix** | ❌ **Not included** - Power BI Desktop (Windows-only) isn't available where this was built, so I won't claim a file I could not create or open. Included instead: Power Query script, full DAX, theme JSON, and a step-by-step build guide |
> | DAX | ⚠️ Not executed in Power BI; logic cross-checked in pandas and expected values listed for your validation |
> | Data | ⚠️ **Synthetic** (seeded random generator) - realistic, but not a real company |

## Headline results
Total sales **₹29,476,119** · Profit **₹4,003,684** (13.58% margin) · **1,800** orders · **11,600** units · Growth 2025 vs 2024 **25.4%**. See `04_Documentation/Business_Insights_Report.md`.

## Folder structure
```
Sales_Analysis_Project/
├── README.md
├── 01_Data/
│   ├── Original_Sales_Dataset.csv      raw, messy: 1,840 rows
│   ├── Cleaned_Sales_Dataset.csv       cleaned: 1,800 rows
│   ├── Product_Master.csv              product → category/sub-category lookup
│   └── cleaning_log.json               machine-readable audit trail
├── 02_Excel/
│   └── Sales_Analysis_Workbook.xlsx    Summary, Raw_Data, Cleaning_Log, Data, Lookups, Monthly, Seasonality, Region, Category, Products, State
├── 03_PowerBI/
│   ├── Power_BI_Build_Guide.md         step-by-step build (≈45 min)
│   ├── Power_Query_M.txt               data-load script
│   ├── DAX_Measures.dax                all measures + Date table
│   └── Dashboard_Theme.json            blue/white/grey theme
├── 04_Documentation/
│   ├── DAX_Measures_Documentation.md   each measure explained + expected values
│   ├── Business_Insights_Report.md     8 data-derived insights + recommendations
│   └── Interview_Prep.md               workflow explanation + 20 Q&A
├── 05_Scripts/                         Python used to generate, clean, build and document (re-runnable)
└── images/dashboard_reference.png      reference render of the intended dashboard layout (NOT a Power BI screenshot)
```

## Dataset
Fields: Order ID, Order Date, Product Name, Product Category, (Sub-Category), Region, State, Customer Name, Segment, Quantity, Unit Price, Discount, Sales Amount, Profit. Currency: ₹ (INR). Period: Jan 2023 - Dec 2025. Sales Amount = Quantity × Unit Price × (1 − Discount). Each row is one order (Order ID is unique).

**Intentional problems in the original file** (so the cleaning is real): 40 duplicate rows; blank Region/Customer/Discount/Sales/Profit; mixed text case and stray spaces in Region, State, Category, Product and Customer; 30 dates written as text (`15-Mar-2024`).

## Cleaning rules (1,840 → 1,800 rows)
| Problem | Rule |
|---|---|
| Duplicates | Exact duplicate rows removed, first kept (40) |
| Whitespace / case | Trim; Title Case for Region, State, Category, Customer |
| State aliases | "Tamilnadu" → Tamil Nadu, "New Delhi" → Delhi |
| Dates | Both formats parsed to real dates |
| Missing Region | Derived from State |
| Missing Discount | 1 − Sales/(Qty×Price) |
| Missing Sales | Qty × Price × (1−Discount) |
| Missing Customer | "Unknown Customer" |
| Missing Profit | Category margin × Sales, flagged `Profit Imputed = Yes` (6 rows) |
| Validation | 0 sales mismatches, 0 duplicate IDs, 0 blanks, 0 region/state mismatches |
Loss-making orders (107) are **kept** - they are real business signals, not errors.

## Excel workbook guide
* **Summary** - KPI cards + reconciliation table (all "OK").
* **Raw_Data** - the original file with a `COUNTIF` duplicate-check formula. **Cleaning_Log** - issue counts via formulas, validation checks, Python audit trail.
* **Data** - cleaned data + formula columns: `VLOOKUP` sub-category, `YEAR`, `DATE` month key, calculated sales and `IF` check, margin %, `INDEX/MATCH` region validation.
* **Monthly** - sales, profit, orders, quantity, previous month, **MoM %**, **YTD**, yearly block with **YoY %**, line chart. **Seasonality** - by calendar month.
* **Region** (+ region × category cross-tab) · **Category** (+ sub-category, donut) · **Products** (ranks, top-10 bar, profit-vs-sales scatter) · **State**.
* Colour/format: Arial, navy/blue/grey, ₹ formats, % formats, dates `mmm-yyyy`. (Note: `XLOOKUP` is not used so the file recalculates everywhere; see Interview_Prep Q4.)

### Add a native PivotTable (1 minute)
Open `Sales_Analysis_Workbook.xlsx` → sheet **Data** → click any cell → **Insert → PivotTable** → New Worksheet → drag `Month Start` to Rows (right-click → Group → Months/Years), `Region` to Columns, `Sales Amount` to Values (Sum). Repeat with `Product Category` and `Product Name`. Then Insert → PivotChart.

## Power BI
Follow `03_PowerBI/Power_BI_Build_Guide.md`. Validate every card against `DAX_Measures_Documentation.md` section 3.

## Reproduce everything
```
pip install pandas numpy openpyxl matplotlib
python 05_Scripts/generate_dataset.py     # raw data (seed 42)
python 05_Scripts/clean_dataset.py        # cleaned CSV + log
python 05_Scripts/build_workbook.py       # Excel workbook (then open in Excel and let it calculate)
python 05_Scripts/build_docs.py           # Power BI files + reports
python 05_Scripts/build_dashboard_preview.py
```

## Skills demonstrated
Data cleaning · Excel formulas (SUMIFS, COUNTIFS, AVERAGEIFS, IF, VLOOKUP, INDEX/MATCH, RANK, SUMPRODUCT) · data validation/reconciliation · Excel charting · Power Query · data modelling (star schema, Date table) · DAX (filter context, time intelligence) · dashboard design · business storytelling.

## Resume bullets (edit to match what you personally complete)
* Cleaned and validated a 1,840-row sales dataset (removed 40 duplicates, resolved missing/inconsistent values) and reconciled all summaries to the source total.
* Built an Excel analysis workbook with SUMIFS/COUNTIFS/INDEX-MATCH/VLOOKUP summaries and charts covering monthly, regional, category and product performance.
* Designed Power BI DAX measures (YTD, MoM %, YoY %, profit margin) and a six-KPI interactive dashboard with date, region, category and product slicers.
* Found that orders discounted ≥20% were loss-making overall and that the top-selling products earned the thinnest margins; recommended a discount guard-rail.
