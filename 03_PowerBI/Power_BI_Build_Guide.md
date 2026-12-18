# Power BI Dashboard Build Guide (≈ 45 minutes)

> **Status: the `.pbix` file is NOT included.** Power BI Desktop is a Windows application and cannot run in the environment where this project was prepared, so a genuine, working `.pbix` could not be produced here. Rather than ship an untested file, this folder gives you everything needed to build it yourself quickly: a Power Query script, all DAX, a colour theme, and the exact layout and field wells below. Building it yourself is also what makes it *your* portfolio piece. A matplotlib reference picture of the target design is in `images/dashboard_reference.png`.

## Step 0 - Prepare
1. Install **Power BI Desktop** (free, Microsoft Store). 2. Copy the project to e.g. `C:\SalesProject\`.

## Step 1 - Load data
Home → **Transform data** → New Source → Blank Query → Advanced Editor → paste `Power_Query_M.txt` (edit the file path) → name the query **Sales** → Close & Apply.
*What it does:* reads the CSV, sets data types (dates as Date, money as Currency), adds `Country = "India"` (helps the map) and `Profit Status`.

## Step 2 - Date table + relationship
Modeling → New table → paste the `Date = ...` formula from `DAX_Measures.dax`. Table tools → **Mark as date table** → column `Date`. Select `Month` → Column tools → Sort by `Month No`; select `Month Year` → sort by `Month Start`.
Model view: drag `Date[Date]` onto `Sales[Order Date]` (1-to-many, single direction).

## Step 3 - Measures
Create each measure from `DAX_Measures.dax` (right-click `Sales` → New measure). Put them in a display folder called *Measures*. Check them against the validation table in `DAX_Measures_Documentation.md`.

## Step 4 - Theme
View → Themes → Browse for themes → `Dashboard_Theme.json` (blue / white / grey, Segoe UI).

## Step 5 - Page layout (16:9, 1280 × 720)
```
+---------------------------------------------------------------------------------+
| Sales Performance Dashboard                                  [Date between slicer] |
| [Region ▼] [Category ▼] [Product ▼] [Year ▼]                                       |
+---------------------------------------------------------------------------------+
| [Total Sales][Total Profit][Total Orders][Total Qty][Profit Margin %][Sales Growth %] |
+------------------------------------------+--------------------------------------+
| Monthly Sales Trend (line)               | Sales by Region (bar)                |
+--------------------+---------------------+--------------------------------------+
| Category donut     | Top 10 Products(bar)| Profit vs Sales (scatter)            |
+--------------------+---------------------+--------------------------------------+
|                         Sales by State (filled map)                              |
+---------------------------------------------------------------------------------+
```
(If it feels crowded, put the map and scatter on a second page named *Geography & Profitability* and sync the slicers.)

## Step 6 - Visuals and field wells
| Visual | Fields | Format tips |
|---|---|---|
| **KPI cards ×6** (Card / New card) | `Total Sales`, `Total Profit`, `Total Orders`, `Total Quantity`, `Profit Margin %`, `Sales Growth %` | Callout 24 pt, label 10 pt, same size/height; display units Millions for ₹ cards; Sales Growth % shows blank unless ≤1 year is selected - set the Year slicer to 2025 |
| **Monthly Sales Trend** - Line chart | X: `Date[Month Year]` (sorted by Month Start); Y: `Total Sales` (optional 2nd line: `Previous Month Sales`) | Title on, gridlines light grey, markers off |
| **Region Sales** - Clustered bar | Y: `Region`; X: `Total Sales` | Sort descending; data labels on |
| **Category Contribution** - Donut | Legend: `Product Category`; Values: `Total Sales` | Detail labels = Percent of total; no legend clutter |
| **Top 10 Products** - Clustered bar | Y: `Product Name`; X: `Total Sales` | Filter pane → `Product Name` → Filter type **Top N** → Top 10 by `Total Sales` |
| **Profit vs Sales** - Scatter | Values: `Product Name`; X: `Total Sales`; Y: `Total Profit`; Legend (optional): `Product Category`; Size: `Total Quantity` | Shows which high-sales products earn little profit |
| **Sales by State** - Filled map | Location: `Country` > `State` (hierarchy, or `State` with Data category = State or Province); Color saturation: `Total Sales` | Use a light-to-dark blue gradient. If the map does not load (tenant setting), use a bar chart by `State` instead |

## Step 7 - Slicers (interactivity)
| Slicer | Field | Style |
|---|---|---|
| Date | `Date[Date]` | **Between** (slider) |
| Region | `Sales[Region]` | Dropdown |
| Product Category | `Sales[Product Category]` | Tile / list |
| Product Name | `Sales[Product Name]` | Dropdown, search enabled |
| Year (optional, recommended) | `Date[Year]` | Tile, default 2025 |

All visuals respond automatically because the slicers filter the `Sales`/`Date` tables that every visual uses. Use Format → **Edit interactions** if you want a visual to ignore a slicer. Use View → **Sync slicers** to carry slicers across pages.

## Step 8 - Polish checklist
- Page background light grey `#F2F2F2`, visuals white with thin grey border, consistent font Segoe UI.
- Every visual has a clear title and axis titles only where needed; remove unused gridlines.
- Align and distribute visuals (Format → Align). Same card height everywhere.
- Add a small text box: *"Source: Cleaned_Sales_Dataset.csv | Jan 2023 - Dec 2025 | synthetic data"*.
- Save as `Sales_Dashboard.pbix`; export a PDF/screenshot for your portfolio.

## Step 9 - Test like an analyst
Apply the filters in the validation table (`DAX_Measures_Documentation.md`, section 3) and confirm every card matches. Then test: select *West* → all visuals change; select *Technology* in the donut → the map and bars cross-filter.
