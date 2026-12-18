"""
build_docs.py - computes the facts from Cleaned_Sales_Dataset.csv and writes the Power BI support files + all documentation.
No number in the reports is typed by hand: everything is pulled from the data here.
"""
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
d = pd.read_csv(ROOT / "01_Data" / "Cleaned_Sales_Dataset.csv", parse_dates=["Order Date"])
log = json.load(open(ROOT / "01_Data" / "cleaning_log.json"))
d["Y"] = d["Order Date"].dt.year; d["M"] = d["Order Date"].dt.to_period("M"); d["MN"] = d["Order Date"].dt.month
SA, PR = "Sales Amount", "Profit"

m = lambda x: f"₹{x/1e6:,.2f} M"
inr = lambda x: f"-₹{abs(x):,.0f}" if x < 0 else f"₹{x:,.0f}"
pc = lambda x, n=1: f"{x*100:.{n}f}%"

# ------------------------------------------------------------------ facts
S, P = d[SA].sum(), d[PR].sum(); MG = P / S; O = d["Order ID"].nunique(); Q = int(d.Quantity.sum()); AOV = S / O
yr = d.groupby("Y").agg(s=(SA, "sum"), p=(PR, "sum"), o=("Order ID", "nunique"), q=("Quantity", "sum"))
yr["g"] = yr.s.pct_change(); yr["m"] = yr.p / yr.s; yr["aov"] = yr.s / yr.o; yr["og"] = yr.o.pct_change()
def grp(c):
    g = d.groupby(c).agg(s=(SA, "sum"), p=(PR, "sum"), o=("Order ID", "nunique"), disc=("Discount", "mean"))
    g["m"] = g.p / g.s; g["sh"] = g.s / S; g["psh"] = g.p / P
    return g.sort_values("s", ascending=False)
reg, cat, sta, seg = grp("Region"), grp("Product Category"), grp("State"), grp("Segment")
prd = grp("Product Name")
mon = d.groupby("M")[SA].sum(); top_m, low_m = mon.idxmax(), mon.idxmin()
cal = d.groupby("MN")[SA].sum(); MN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
cal_top, cal_low = cal.idxmax(), cal.idxmin(); q4 = cal.loc[[10, 11, 12]].sum() / S
nov_top_each_year = all(d[d.Y == y].groupby("MN")[SA].sum().idxmax() == 11 for y in (2023, 2024, 2025))
dd = d.groupby("Discount").agg(n=(PR, "size"), s=(SA, "sum"), p=(PR, "sum"), loss=(PR, lambda x: (x < 0).mean())); dd["m"] = dd.p / dd.s
hi = d[d.Discount >= .20]; lo = d[d.Discount < .20]
loss = d[d[PR] < 0]; loss_hi_share = (loss.Discount >= .20).mean()
cust = d[d["Customer Name"] != "Unknown Customer"].groupby("Customer Name")[SA].sum().sort_values(ascending=False)
top10c = cust.head(10).sum() / S
top_by_profit = prd.sort_values("p", ascending=False).head(5)
low_margin = prd.sort_values("m").head(3)
top3_states = sta.head(3)
big_ticket = prd.loc[["Business Laptop 15in", "Smartphone Pro", "Conference Table"]]
rc = d.groupby(["Region", "Product Category"])[SA].sum().unstack()

# DAX validation values (what a correct Power BI report must show)
nov, octo = mon[pd.Period("2025-11")], mon[pd.Period("2025-10")]
ytd_nov = d[(d.Y == 2025) & (d.MN <= 11)][SA].sum()
west25 = d[(d.Region == "West") & (d.Y == 2025)][SA].sum()
tech25 = d[(d["Product Category"] == "Technology") & (d.Y == 2025)]
dec25 = mon[pd.Period("2025-12")]; nov_prev = mon[pd.Period("2025-10")]
sg25 = yr.loc[2025, "g"]

def table(headers, rows):
    out = "| " + " | ".join(headers) + " |\n|" + "|".join("---" for _ in headers) + "|\n"
    return out + "\n".join("| " + " | ".join(str(c) for c in r) + " |" for r in rows) + "\n"

# ================================================================== Power BI support files
PB = ROOT / "03_PowerBI"
(PB / "Power_Query_M.txt").write_text('''// Power BI > Home > Transform data > New Source > Blank Query > Advanced Editor > paste this. Name the query: Sales
// Change the file path to where YOU saved Cleaned_Sales_Dataset.csv
let
    Source   = Csv.Document(File.Contents("C:\\\\SalesProject\\\\01_Data\\\\Cleaned_Sales_Dataset.csv"),
                 [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed    = Table.TransformColumnTypes(Promoted, {
                 {"Order ID", type text}, {"Order Date", type date}, {"Product Name", type text},
                 {"Product Category", type text}, {"Sub-Category", type text}, {"Region", type text},
                 {"State", type text}, {"Customer Name", type text}, {"Segment", type text},
                 {"Quantity", Int64.Type}, {"Unit Price", Currency.Type}, {"Discount", type number},
                 {"Sales Amount", Currency.Type}, {"Profit", Currency.Type}, {"Profit Imputed", type text}}, "en-US"),
    // helps the Map visual place Indian states correctly
    AddCountry = Table.AddColumn(Typed, "Country", each "India", type text),
    // Profit Status is handy for colouring Profit vs Sales visuals
    AddStatus  = Table.AddColumn(AddCountry, "Profit Status", each if [Profit] < 0 then "Loss" else "Profit", type text)
in
    AddStatus
''', encoding="utf-8")

(PB / "Dashboard_Theme.json").write_text(json.dumps({
    "name": "Corporate Blue", "dataColors": ["#1F4E79", "#2E75B6", "#9DC3E6", "#7F7F7F", "#BFBFBF", "#5B9BD5", "#ED7D31", "#A5A5A5"],
    "background": "#FFFFFF", "foreground": "#262626", "tableAccent": "#1F4E79",
    "good": "#2E75B6", "neutral": "#7F7F7F", "bad": "#C00000",
    "textClasses": {"title": {"fontFace": "Segoe UI Semibold", "fontSize": 12, "color": "#1F4E79"},
                    "label": {"fontFace": "Segoe UI", "fontSize": 10, "color": "#404040"},
                    "callout": {"fontFace": "Segoe UI Semibold", "fontSize": 24, "color": "#1F4E79"},
                    "header": {"fontFace": "Segoe UI Semibold", "fontSize": 11, "color": "#1F4E79"}},
    "visualStyles": {"*": {"*": {"background": [{"color": {"solid": {"color": "#FFFFFF"}}, "transparency": 0}],
                                 "border": [{"color": {"solid": {"color": "#D9D9D9"}}, "show": True}]}},
                     "page": {"*": {"background": [{"color": {"solid": {"color": "#F2F2F2"}}, "transparency": 0}]}}}}, indent=2), encoding="utf-8")

DAX = '''// =====================  DATE TABLE (Modeling > New table)  =====================
Date =
ADDCOLUMNS (
    CALENDAR ( DATE ( YEAR ( MIN ( Sales[Order Date] ) ), 1, 1 ), DATE ( YEAR ( MAX ( Sales[Order Date] ) ), 12, 31 ) ),
    "Year", YEAR ( [Date] ),
    "Quarter", "Q" & ROUNDUP ( MONTH ( [Date] ) / 3, 0 ),
    "Month No", MONTH ( [Date] ),
    "Month", FORMAT ( [Date], "mmm" ),
    "Month Year", FORMAT ( [Date], "mmm yyyy" ),
    "Month Start", DATE ( YEAR ( [Date] ), MONTH ( [Date] ), 1 )
)
// Then: Table tools > Mark as date table (column Date); Sort Month by Month No; Sort Month Year by Month Start.
// Relationship: Date[Date] (1) --> Sales[Order Date] (*), single direction.

// =====================  CORE MEASURES  =====================
Total Sales = SUM ( Sales[Sales Amount] )

Total Profit = SUM ( Sales[Profit] )

Total Orders = DISTINCTCOUNT ( Sales[Order ID] )

Total Quantity = SUM ( Sales[Quantity] )

Profit Margin % = DIVIDE ( [Total Profit], [Total Sales] )

Avg Order Value = DIVIDE ( [Total Sales], [Total Orders] )

// =====================  TIME INTELLIGENCE  =====================
Previous Month Sales =
CALCULATE ( [Total Sales], DATEADD ( 'Date'[Date], -1, MONTH ) )

MoM Growth % =
DIVIDE ( [Total Sales] - [Previous Month Sales], [Previous Month Sales] )

YTD Sales =
TOTALYTD ( [Total Sales], 'Date'[Date] )

Sales Previous Year =
CALCULATE ( [Total Sales], SAMEPERIODLASTYEAR ( 'Date'[Date] ) )

// KPI card "Sales Growth %": year-over-year; returns BLANK when the selection spans more than ~1 year,
// because comparing a 3-year selection with "last year" would be misleading.
Sales Growth % =
VAR DaysSelected = DATEDIFF ( MIN ( 'Date'[Date] ), MAX ( 'Date'[Date] ), DAY )
RETURN
    IF (
        DaysSelected > 366,
        BLANK (),
        DIVIDE ( [Total Sales] - [Sales Previous Year], [Sales Previous Year] )
    )

// =====================  EXTRA MEASURES (used for insights / tooltips)  =====================
Loss Making Orders =
CALCULATE ( [Total Orders], Sales[Profit] < 0 )

Avg Discount % = AVERAGE ( Sales[Discount] )

Sales % of Total =
DIVIDE ( [Total Sales], CALCULATE ( [Total Sales], ALLSELECTED () ) )
'''
(PB / "DAX_Measures.dax").write_text(DAX, encoding="utf-8")

# ================================================================== DAX documentation
meas = [
 ("Total Sales", "`SUM(Sales[Sales Amount])`", "Adds up the Sales Amount column for whatever rows the current filters leave (region, category, dates...).", "Base measure - everything else builds on it.", m(S)),
 ("Total Profit", "`SUM(Sales[Profit])`", "Adds up Profit for the filtered rows.", "Shows how much money is left after cost.", m(P)),
 ("Total Orders", "`DISTINCTCOUNT(Sales[Order ID])`", "Counts each Order ID once. Using DISTINCTCOUNT (not COUNT) stays correct even if an order ever has several lines.", "Order volume.", f"{O:,}"),
 ("Total Quantity", "`SUM(Sales[Quantity])`", "Total units sold.", "Volume sold, independent of price.", f"{Q:,}"),
 ("Profit Margin %", "`DIVIDE([Total Profit],[Total Sales])`", "Ratio of two measures. DIVIDE returns blank instead of an error when sales are 0.", "Profitability; always compute as ratio of totals, never average the row margins.", pc(MG, 2)),
 ("Avg Order Value", "`DIVIDE([Total Sales],[Total Orders])`", "Average rupee value per order.", "Shows whether customers buy bigger baskets.", inr(AOV)),
 ("Previous Month Sales", "`CALCULATE([Total Sales], DATEADD('Date'[Date],-1,MONTH))`", "CALCULATE re-runs Total Sales after DATEADD shifts the visible dates back one month.", "Needs a proper Date table. Meaningful when the visual is at month level.", f"Nov-2025 shows {inr(nov_prev)} (the Oct-2025 sales)"),
 ("MoM Growth %", "`DIVIDE([Total Sales]-[Previous Month Sales],[Previous Month Sales])`", "(This month - last month) / last month.", "Short-term momentum; very noisy in a seasonal business.", f"Nov-2025 = {pc(nov/nov_prev-1)}"),
 ("YTD Sales", "`TOTALYTD([Total Sales],'Date'[Date])`", "Running total from 1-Jan to the current date in context, restarting each year.", "Progress within a year; works because the Date table covers whole years.", f"Nov-2025 = {inr(ytd_nov)}"),
 ("Sales Previous Year", "`CALCULATE([Total Sales], SAMEPERIODLASTYEAR('Date'[Date]))`", "Same dates, one year earlier.", "Helper for the growth KPI.", "-"),
 ("Sales Growth %", "`IF(days>366, BLANK(), DIVIDE(Sales - SalesPY, SalesPY))`", "Year-over-year growth. Guarded so it shows blank when more than one year is selected (the comparison would be meaningless).", "Headline growth KPI. Select Year = 2025 in the slicer.", f"Year 2025 = {pc(sg25)}"),
 ("Loss Making Orders", "`CALCULATE([Total Orders], Sales[Profit] < 0)`", "Counts orders whose profit is negative (a Boolean filter inside CALCULATE).", "Highlights discount damage.", f"{len(loss)}"),
 ("Avg Discount %", "`AVERAGE(Sales[Discount])`", "Mean discount per order line.", "Compare across regions.", pc(d.Discount.mean())),
 ("Sales % of Total", "`DIVIDE([Total Sales], CALCULATE([Total Sales], ALLSELECTED()))`", "Share of what is currently visible/selected. ALLSELECTED ignores the visual's own grouping but keeps slicers.", "Contribution %, e.g. donut chart.", "e.g. Technology = " + pc(cat.loc['Technology', 'sh'])),
]
doc = f"""# DAX Measures Documentation

**Model:** one fact table `Sales` (the cleaned CSV, {len(d):,} rows) + a `Date` table. Relationship: `Date[Date]` 1 → `Sales[Order Date]` many (single direction). All code is in [`03_PowerBI/DAX_Measures.dax`](../03_PowerBI/DAX_Measures.dax).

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
{table(["Measure", "DAX", "How it works", "Why it matters", "Expected value (from data)"], [(a, b, c, e, f) for a, b, c, e, f in meas])}
## 3. Validation checklist (expected values for the finished report)

| Filter state | Measure | Must show |
|---|---|---|
| No filters | Total Sales | {inr(S)} |
| No filters | Total Profit | {inr(P)} |
| No filters | Total Orders / Quantity | {O:,} / {Q:,} |
| No filters | Profit Margin % | {pc(MG, 2)} |
| Year = 2025 | Total Sales / Sales Growth % | {inr(yr.loc[2025, 's'])} / {pc(sg25, 2)} |
| Year = 2024 | Total Sales / Sales Growth % | {inr(yr.loc[2024, 's'])} / {pc(yr.loc[2024, 'g'], 2)} |
| Region = West, Year = 2025 | Total Sales | {inr(west25)} |
| Category = Technology, Year = 2025 | Total Sales / Profit | {inr(tech25[SA].sum())} / {inr(tech25[PR].sum())} |
| Month = Nov 2025 | Total Sales / Previous Month Sales / MoM % | {inr(nov)} / {inr(nov_prev)} / {pc(nov/nov_prev-1, 2)} |
| Month = Nov 2025 | YTD Sales | {inr(ytd_nov)} |
| Month = Dec 2025 | YTD Sales (= full-year 2025) | {inr(yr.loc[2025, 's'])} |

If a number differs, check (1) the relationship direction, (2) the Date table is marked, (3) the CSV was loaded from `Cleaned_Sales_Dataset.csv`, not the original.

## 4. Common interview traps
* **Measure vs calculated column:** measures recalculate with filters (use for KPIs); columns are computed once per row at refresh.
* **Filter context:** a measure placed in a visual grouped by Region is evaluated once per region, with that region filtered - that is why one `Total Sales` formula works everywhere.
* **Why `DIVIDE` not `/`:** safe divide-by-zero handling.
* **`DATEADD` vs `SAMEPERIODLASTYEAR`:** both shift dates; `SAMEPERIODLASTYEAR` is just the fixed "-1 year" version.
"""
(ROOT / "04_Documentation" / "DAX_Measures_Documentation.md").write_text(doc, encoding="utf-8")

# ================================================================== Business insights report
ins = []
ins.append(("South and West generate most of the revenue",
    f"{reg.index[0]} is the top region with {m(reg.s.iloc[0])} ({pc(reg.sh.iloc[0])} of sales), followed by {reg.index[1]} ({m(reg.s.iloc[1])}, {pc(reg.sh.iloc[1])}). "
    f"Together they deliver {pc(reg.sh.iloc[:2].sum())} of revenue. {reg.index[-1]} is the smallest at {pc(reg.sh.iloc[-1])}.",
    "Region sheet / Region bar chart"))
ins.append(("Technology brings the most sales but Office Supplies brings the most profit per rupee",
    f"Technology is {pc(cat.loc['Technology','sh'])} of sales but its margin is only {pc(cat.loc['Technology','m'])}. "
    f"Office Supplies is just {pc(cat.loc['Office Supplies','sh'])} of sales yet earns {pc(cat.loc['Office Supplies','psh'])} of total profit "
    f"(margin {pc(cat.loc['Office Supplies','m'])}). Furniture: {pc(cat.loc['Furniture','sh'])} of sales, margin {pc(cat.loc['Furniture','m'])}.",
    "Category sheet / Donut chart"))
ins.append(("The biggest-selling products are among the least profitable",
    f"Business Laptop 15in is the #1 product by sales ({m(big_ticket.s['Business Laptop 15in'])}) but earns only {pc(big_ticket.m['Business Laptop 15in'])} margin ({inr(big_ticket.p['Business Laptop 15in'])} profit). "
    f"Conference Table ({m(big_ticket.s['Conference Table'])} sales) has a {pc(big_ticket.m['Conference Table'],2)} margin. "
    f"The top profit earners are {', '.join(f'{n} ({inr(v)})' for n, v in top_by_profit.p.items())} - mostly low-priced items.",
    "Products sheet / Profit vs Sales scatter"))
ins.append(("Discounts of 20% or more destroy profit",
    "Margin by discount level: " + "; ".join(f"{int(k*100)}% → {pc(v.m)}" for k, v in dd.iterrows()) + f". "
    f"Orders with ≥20% discount ({len(hi)} orders, {pc(len(hi)/len(d))} of all orders) have a combined profit of {inr(hi[PR].sum())}, while orders with <20% discount earn a {pc(lo[PR].sum()/lo[SA].sum())} margin. "
    f"There are {len(loss)} loss-making orders totalling {inr(loss[PR].sum())} of losses; {pc(loss_hi_share,0)} of them carried a ≥20% discount.",
    "Data sheet (Result column) / discount analysis"))
seas = (f"{MN[cal_top-1]} is the strongest calendar month ({m(cal.max())}, {pc(cal.max()/S)} of 3-year sales) and {MN[cal_low-1]} the weakest ({m(cal.min())}). "
        f"October-December contribute {pc(q4)} of sales. ")
seas += ("November is the best month in each of the three years individually. " if nov_top_each_year else "The single best month overall was " + f"{top_m.strftime('%b %Y')}. ")
seas += (f"Highest single month: {top_m.strftime('%b %Y')} ({m(mon.max())}); lowest: {low_m.strftime('%b %Y')} ({m(mon.min())}).")
ins.append(("Sales are seasonal, with a strong year-end peak", seas, "Seasonality sheet / Monthly trend"))
ins.append(("The business is growing, and not by sacrificing margin",
    f"Sales grew {pc(yr.loc[2024,'g'])} in 2024 and {pc(yr.loc[2025,'g'])} in 2025 (to {m(yr.loc[2025,'s'])}). Orders grew {pc(yr.loc[2024,'og'])} and {pc(yr.loc[2025,'og'])}, "
    f"and average order value rose from {inr(yr.loc[2023,'aov'])} to {inr(yr.loc[2025,'aov'])}. Profit margin stayed between {pc(yr.m.min())} and {pc(yr.m.max())}. "
    f"Note: growth is slowing ({pc(yr.loc[2024,'g'])} → {pc(yr.loc[2025,'g'])}).",
    "Monthly sheet (yearly block)"))
e, c_ = reg.loc["East"], reg.loc["Central"]
ins.append(("Smaller regions are the most profitable - a growth opportunity",
    f"Central ({pc(c_.m)}) and East ({pc(e.m)}) have the best margins vs the company average of {pc(MG)}, but together make only {pc(e.sh+c_.sh)} of sales. "
    f"East gives the highest average discount ({pc(e.disc)} vs {pc(reg.drop('East').disc.mean())} for other regions), so its margin is held up by product mix "
    f"(Office Supplies = {pc(rc.loc['East','Office Supplies']/rc.loc['East'].sum())} of East sales vs {pc(rc.loc['South','Office Supplies']/rc.loc['South'].sum())} in South). "
    f"Caution: these regions have few orders (East {int(e.o)}, Central {int(c_.o)}), so margins are less stable.",
    "Region sheet / cross-tab"))
ins.append(("Maharashtra is the single biggest state; sales are not dependent on a few customers",
    f"Top 3 states: {', '.join(f'{n} ({m(v)})' for n, v in top3_states.s.items())} = {pc(top3_states.sh.sum())} of sales. "
    f"Lowest margins by state: {', '.join(f'{n} ({pc(v)})' for n, v in sta[sta.s > 400000].m.sort_values().head(2).items())}. "
    f"The top 10 customers account for only {pc(top10c)} of sales across {len(cust)} named customers, so customer concentration risk is low.",
    "State sheet / Customer analysis"))

rep = f"""# Business Insights Report

**Scope:** {len(d):,} cleaned orders, Jan 2023 - Dec 2025 | Total sales {m(S)} | Profit {m(P)} ({pc(MG)}) | {O:,} orders | {Q:,} units

> ⚠️ **Data note:** the dataset is **synthetic** (generated with a fixed random seed to look like an Indian office-products retailer). The insights below are genuinely derived from *this* dataset by calculation, but they describe this dataset - not a real company. Say this clearly in interviews; it is a strength, because it shows you know what you analysed.

## Headline KPIs
{table(["KPI", "Value"], [("Total Sales", inr(S)), ("Total Profit", inr(P)), ("Profit Margin", pc(MG, 2)), ("Total Orders", f"{O:,}"), ("Total Quantity", f"{Q:,}"), ("Avg Order Value", inr(AOV)), ("Sales growth 2025 vs 2024", pc(sg25, 1)), ("Loss-making orders", len(loss))])}
## Yearly performance
{table(["Year", "Sales", "Profit", "Margin", "Orders", "Avg Order Value", "Sales growth"], [(y, inr(r.s), inr(r.p), pc(r.m), int(r.o), inr(r.aov), "-" if pd.isna(r.g) else pc(r.g)) for y, r in yr.iterrows()])}
## Key insights
"""
for i, (h, t, where) in enumerate(ins, 1):
    rep += f"### {i}. {h}\n{t}\n\n*Evidence: {where}*\n\n"

rep += f"""## Region / category snapshot
{table(["Region", "Sales", "Share", "Profit", "Margin", "Avg Discount"], [(k, inr(r.s), pc(r.sh), inr(r.p), pc(r.m), pc(r.disc)) for k, r in reg.iterrows()])}
{table(["Category", "Sales", "Share", "Profit", "Margin"], [(k, inr(r.s), pc(r.sh), inr(r.p), pc(r.m)) for k, r in cat.iterrows()])}
## Recommendations (judgement calls based on the findings above)
These are *recommendations*, not findings - they are suggestions a business analyst would put forward for discussion.
1. **Put a discount guard-rail on Technology and Furniture.** Orders at ≥20% discount lose money overall; consider requiring approval above 15% for high-ticket items (laptops, smartphones, conference tables).
2. **Protect margin on the best-selling products.** Review pricing/costs for Business Laptop 15in and Conference Table - high revenue, almost no profit.
3. **Cross-sell Office Supplies.** It has the highest margin ({pc(cat.loc['Office Supplies','m'])}); bundling with Technology/Furniture orders could lift overall margin.
4. **Grow East and Central.** Good margins on a small base; test targeted campaigns, then re-check margin as volume grows.
5. **Plan stock and campaigns around the Oct-Dec peak**, and use promotions to lift weaker months ({MN[cal_low-1]}).
6. **Watch the growth slowdown** ({pc(yr.loc[2024,'g'])} → {pc(yr.loc[2025,'g'])}) and monitor whether order growth or order value is driving it.

## Limitations
* Synthetic data; no cost, returns, or marketing-spend columns, so profit is as given.
* {log['missing_profit_imputed']} missing profit values were imputed using category-average margin (flagged in `Profit Imputed`).
* One product per order line (Order ID is unique per row), so "Total Orders" equals row count.
* Only 3 years of data, so seasonality conclusions are indicative.
"""
(ROOT / "04_Documentation" / "Business_Insights_Report.md").write_text(rep, encoding="utf-8")
# (facts dump removed)
_=({"S": S, "P": P, "MG": MG, "O": O, "Q": Q, "AOV": AOV, "sg25": sg25, "reg_top": reg.index[0], "cat_top": cat.index[0]},
)
print("docs part 1 written;", len(ins), "insights")

# ================================================================== Power BI build guide
guide = f"""# Power BI Dashboard Build Guide (≈ 45 minutes)

> **Status: the `.pbix` file is NOT included.** Power BI Desktop is a Windows application and cannot run in the environment where this project was prepared, so a genuine, working `.pbix` could not be produced here. Rather than ship an untested file, this folder gives you everything needed to build it yourself quickly: a Power Query script, all DAX, a colour theme, and the exact layout and field wells below. Building it yourself is also what makes it *your* portfolio piece. A matplotlib reference picture of the target design is in `images/dashboard_reference.png`.

## Step 0 - Prepare
1. Install **Power BI Desktop** (free, Microsoft Store). 2. Copy the project to e.g. `C:\\SalesProject\\`.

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
"""
(PB / "Power_BI_Build_Guide.md").write_text(guide, encoding="utf-8")

# ================================================================== Interview prep
iv = f"""# Interview Preparation - Sales Analysis Project

## A. The project in 60 seconds (memorise this)
"I analysed three years of sales data for an office-products retailer - {len(d):,} orders, about {m(S)} in sales. In **Excel** I removed {log['exact_duplicate_rows_removed']} duplicate rows, fixed missing and inconsistent values, and built formula-based summaries with SUMIFS, COUNTIFS, INDEX/MATCH and VLOOKUP plus charts. In **Power BI** I designed a dashboard with six KPI cards, trend, region, category, product, profit-vs-sales and state visuals, slicers, and DAX measures for sales, profit margin, month-over-month growth and year-to-date. The key findings: sales grew {pc(sg25,0)} in 2025, {reg.index[0]} is the top region, Technology has {pc(cat.loc['Technology','sh'],0)} of sales but only a {pc(cat.loc['Technology','m'],0)} margin, and discounts of 20% or more turn orders loss-making."

## B. Workflow in simple words
1. **Get data** - generated a realistic dataset (so I controlled data-quality problems) and kept the untouched original.
2. **Clean** - remove duplicates → fix missing values → standardise text/dates → validate with checks.
3. **Analyse in Excel** - summary tables (pivot-style), formulas, charts, reconciliation to prove totals match.
4. **Model in Power BI** - Sales fact table + Date table, one relationship, DAX measures.
5. **Visualise** - KPI cards, trends, comparisons, slicers.
6. **Insights** - each insight is a calculated fact plus a recommendation.

## C. Questions and answers
**1. How did you handle duplicates?** I defined a duplicate as the same Order ID with identical values in every column. A COUNTIF running count flagged {log['exact_duplicate_rows_removed']} repeats; I kept the first and removed the rest, then verified zero repeated Order IDs remained.

**2. How did you handle missing values - did you just delete rows?** No - deleting would lose real sales. Region was filled from State; missing Discount was derived from price maths (1 − Sales/(Qty×Price)); missing Sales was recalculated from Qty × Price × (1−Discount); unknown customer names became "Unknown Customer"; {log['missing_profit_imputed']} missing Profit values were imputed using the category margin and *flagged* so they can be excluded. I chose the method per column based on whether the value could be derived.

**3. Which Excel functions did you use and why?** SUMIFS/COUNTIFS/AVERAGEIFS for conditional totals; IF for flags (Loss/Profit); VLOOKUP to bring Sub-Category from a product master; INDEX/MATCH to validate Region against State; RANK for product ranking; DATE/YEAR/MONTH to build month keys; SUMPRODUCT for cleaning-log counts.

**4. VLOOKUP vs INDEX/MATCH vs XLOOKUP?** VLOOKUP looks only to the right and breaks if columns are inserted; INDEX/MATCH looks in any direction and is more robust; XLOOKUP is the modern replacement (any direction, exact match by default, built-in not-found handling) but needs Excel 2021/365. I used VLOOKUP and INDEX/MATCH because they work in every version.

**5. What is a PivotTable and how is it different from your formula tables?** A PivotTable summarises data by dragging fields into Rows/Columns/Values. My summary sheets do the same job with SUMIFS so they are transparent and auditable; the README explains how to insert a native PivotTable on the same data in a minute. (Be upfront that the workbook uses formula-driven pivot-style tables.)

**21. How did you validate your numbers?** Every summary sheet (Monthly, Region, Category, Products, State, Seasonality) is reconciled to the Data total on the Summary sheet - all differences are 0. I also recomputed the totals independently in Python/pandas and they matched to the paisa.

**6. What is your Sales Growth % KPI?** Year-over-year: this year's sales vs the same period last year; for 2025 it is {pc(sg25)}. I guarded the measure so it is blank when more than a year is selected, because comparing three years with "last year" would be misleading.

**7. Explain Previous Month Sales and MoM Growth.** `CALCULATE([Total Sales], DATEADD('Date'[Date],-1,MONTH))` re-evaluates sales with the dates shifted one month back; MoM = (current − previous) / previous using DIVIDE. For Nov-2025 it is {pc(nov/nov_prev-1)} versus Oct-2025.

**8. Why do you need a Date table in Power BI?** Time-intelligence functions need a continuous, gap-free calendar marked as a date table; otherwise YTD and previous-period calculations break or give wrong answers.

**9. Measure vs calculated column?** A column is computed per row when data refreshes and stored; a measure is computed at query time in the current filter context. KPIs should be measures.

**10. What is filter context?** The set of filters (slicers, visual rows, page filters) active when a measure is evaluated. It is why the same `Total Sales` formula returns a different number for each region bar.

**11. Why DISTINCTCOUNT for orders?** It counts each Order ID once, so it stays correct if an order ever has several product lines.

**12. How do the slicers filter every visual?** All visuals use the same data model; a slicer filters the table, and relationships pass the filter to the Date table and measures. *Edit interactions* can exclude a visual.

**13. Which region generates the most revenue?** {reg.index[0]} with {m(reg.s.iloc[0])} ({pc(reg.sh.iloc[0])}).

**14. What is your most important insight?** Discounting: margin falls from {pc(dd.loc[0.0,'m'])} at no discount to {pc(dd.loc[0.2,'m'])} at 20% and {pc(dd.loc[0.3,'m'])} at 30%; {len(loss)} orders lost money in total. A guard-rail on high-ticket discounts is the clearest improvement.

**15. Why is Technology the biggest category yet not the most profitable?** It is {pc(cat.loc['Technology','sh'])} of sales but margin is {pc(cat.loc['Technology','m'])}; Office Supplies has {pc(cat.loc['Office Supplies','m'])} margin and delivers {pc(cat.loc['Office Supplies','psh'])} of profit from {pc(cat.loc['Office Supplies','sh'])} of sales.

**16. Is the data real?** No - it is synthetic, generated with a fixed seed so that the results are reproducible. The cleaning, formulas, DAX and analysis are the real skills; I state this openly in the README. (Honesty is better than being caught.)

**17. What are the limitations of your analysis?** No cost/returns/marketing data, only three years (so seasonality is indicative), one product per order, small sample for East/Central, imputed profit on {log['missing_profit_imputed']} rows.

**18. What would you do next?** Add a forecast (e.g., Excel Forecast Sheet or Power BI forecasting), customer segmentation/RFM, a discount-vs-volume elasticity test, and refresh the dashboard from a database.

**19. How did you decide visual types?** Line for trends over time, bar for ranking categories, donut for a few parts of a whole, scatter for relationships (profit vs sales), map for geography, cards for headline numbers.

**20. A stakeholder says "sales are up, so we are fine". What do you say?** Sales are up {pc(sg25,0)} but growth is slowing ({pc(yr.loc[2024,'g'],0)} → {pc(sg25,0)}), margins are flat around {pc(MG,0)}, and the biggest products earn thin margins - so revenue growth alone is not the full picture.

## D. Things not to claim
* Do not say the data is real company data.
* Do not say you built native PivotTables unless you follow the README step and add them yourself.
* Do not say you built the `.pbix` unless you complete the Build Guide - then you can say it truthfully and show it.
"""
(ROOT / "04_Documentation" / "Interview_Prep.md").write_text(iv, encoding="utf-8")

# ================================================================== README
rd = f"""# Sales Data Analysis & Interactive Dashboard (Excel + Power BI)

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
Total sales **{inr(S)}** · Profit **{inr(P)}** ({pc(MG,2)} margin) · **{O:,}** orders · **{Q:,}** units · Growth 2025 vs 2024 **{pc(sg25)}**. See `04_Documentation/Business_Insights_Report.md`.

## Folder structure
```
Sales_Analysis_Project/
├── README.md
├── 01_Data/
│   ├── Original_Sales_Dataset.csv      raw, messy: {log['raw_rows']:,} rows
│   ├── Cleaned_Sales_Dataset.csv       cleaned: {log['clean_rows']:,} rows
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

**Intentional problems in the original file** (so the cleaning is real): {log['exact_duplicate_rows_removed']} duplicate rows; blank Region/Customer/Discount/Sales/Profit; mixed text case and stray spaces in Region, State, Category, Product and Customer; {log['dates_in_non_standard_format_converted']} dates written as text (`15-Mar-2024`).

## Cleaning rules ({log['raw_rows']:,} → {log['clean_rows']:,} rows)
| Problem | Rule |
|---|---|
| Duplicates | Exact duplicate rows removed, first kept ({log['exact_duplicate_rows_removed']}) |
| Whitespace / case | Trim; Title Case for Region, State, Category, Customer |
| State aliases | "Tamilnadu" → Tamil Nadu, "New Delhi" → Delhi |
| Dates | Both formats parsed to real dates |
| Missing Region | Derived from State |
| Missing Discount | 1 − Sales/(Qty×Price) |
| Missing Sales | Qty × Price × (1−Discount) |
| Missing Customer | "Unknown Customer" |
| Missing Profit | Category margin × Sales, flagged `Profit Imputed = Yes` ({log['missing_profit_imputed']} rows) |
| Validation | 0 sales mismatches, 0 duplicate IDs, 0 blanks, 0 region/state mismatches |
Loss-making orders ({log['loss_making_orders_kept']}) are **kept** - they are real business signals, not errors.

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
* Cleaned and validated a {log['raw_rows']:,}-row sales dataset (removed {log['exact_duplicate_rows_removed']} duplicates, resolved missing/inconsistent values) and reconciled all summaries to the source total.
* Built an Excel analysis workbook with SUMIFS/COUNTIFS/INDEX-MATCH/VLOOKUP summaries and charts covering monthly, regional, category and product performance.
* Designed Power BI DAX measures (YTD, MoM %, YoY %, profit margin) and a six-KPI interactive dashboard with date, region, category and product slicers.
* Found that orders discounted ≥20% were loss-making overall and that the top-selling products earned the thinnest margins; recommended a discount guard-rail.
"""
(ROOT / "README.md").write_text(rd, encoding="utf-8")
print("all docs written")
