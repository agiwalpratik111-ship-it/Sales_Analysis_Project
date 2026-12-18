"""
build_workbook.py - builds 02_Excel/Sales_Analysis_Workbook.xlsx
All summary numbers are live Excel formulas (SUMIFS / COUNTIFS / INDEX-MATCH / VLOOKUP ...) pointing at the Data sheet.
"""
import json
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, DoughnutChart, LineChart, Reference, ScatterChart, Series
from openpyxl.chart.axis import DateAxis
from openpyxl.chart.series import DataPoint
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "01_Data"
clean = pd.read_csv(D / "Cleaned_Sales_Dataset.csv", parse_dates=["Order Date"])
raw = pd.read_csv(D / "Original_Sales_Dataset.csv", dtype=str, keep_default_na=False)
pm = pd.read_csv(D / "Product_Master.csv")
log = json.load(open(D / "cleaning_log.json"))
N = len(clean); LAST = N + 1            # Data rows 2..LAST
RN = len(raw); RLAST = RN + 1

# ---------------------------------------------------------------- styles
NAVY, BLUE, LIGHT, GREY = "1F4E79", "2E75B6", "DDEBF7", "F2F2F2"
F = lambda **k: Font(name="Arial", size=k.pop("size", 10), **k)
HDR_FILL = PatternFill("solid", fgColor=NAVY)
LIGHT_FILL = PatternFill("solid", fgColor=LIGHT)
GREY_FILL = PatternFill("solid", fgColor=GREY)
thin = Side(style="thin", color="BFBFBF")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
INR, PCT, INT, MON = '"₹"#,##0', "0.0%", "#,##0", "mmm-yyyy"

def header(ws, row, labels, col=1):
    for i, t in enumerate(labels):
        c = ws.cell(row=row, column=col + i, value=t)
        c.font = F(bold=True, color="FFFFFF"); c.fill = HDR_FILL; c.border = BOX
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[row].height = 30

def title(ws, text, sub=None):
    ws["A1"] = text; ws["A1"].font = F(size=16, bold=True, color=NAVY)
    if sub:
        ws["A2"] = sub; ws["A2"].font = F(italic=True, color="595959")
    ws.sheet_view.showGridLines = False

def body(ws, r1, r2, c1, c2, fmts=None):
    for r in range(r1, r2 + 1):
        for c in range(c1, c2 + 1):
            cell = ws.cell(row=r, column=c)
            cell.font = F(); cell.border = BOX
            if fmts and fmts.get(c): cell.number_format = fmts[c]
            if (r - r1) % 2 == 1: cell.fill = GREY_FILL

def total_row(ws, r, c1, c2):
    for c in range(c1, c2 + 1):
        cell = ws.cell(row=r, column=c); cell.font = F(bold=True); cell.fill = LIGHT_FILL; cell.border = BOX

def widths(ws, w):
    for i, x in enumerate(w, start=1): ws.column_dimensions[L(i)].width = x

def style_chart(ch, t, xt=None, yt=None, w=18, h=9):
    ch.title = t; ch.title.overlay = False
    ch.roundedCorners = False; ch.width, ch.height = w, h
    if ch.legend is not None: ch.legend.overlay = False
    if hasattr(ch, "x_axis") and not isinstance(ch, DoughnutChart):
        ch.x_axis.delete = False; ch.y_axis.delete = False
        if xt: ch.x_axis.title = xt; ch.x_axis.title.overlay = False
        if yt: ch.y_axis.title = yt; ch.y_axis.title.overlay = False

def color_series(s, hexcolor):
    s.graphicalProperties.solidFill = hexcolor; s.graphicalProperties.line.solidFill = hexcolor

wb = Workbook()
DS = f"Data!$L$2:$L${LAST}"      # Sales
DP = f"Data!$M$2:$M${LAST}"      # Profit
DQ = f"Data!$I$2:$I${LAST}"      # Quantity
DA = f"Data!$A$2:$A${LAST}"      # Order ID
DY = f"Data!$P$2:$P${LAST}"      # Year
DM = f"Data!$Q$2:$Q${LAST}"      # Month start
DMN = f"Data!$V$2:$V${LAST}"     # Month number
DR = f"Data!$E$2:$E${LAST}"; DC = f"Data!$D$2:$D${LAST}"; DPR = f"Data!$C$2:$C${LAST}"
DST = f"Data!$F$2:$F${LAST}"; DSUB = f"Data!$O$2:$O${LAST}"; DDI = f"Data!$K$2:$K${LAST}"

# ================================================================ Summary (filled last, created first for tab order)
ws_sum = wb.active; ws_sum.title = "Summary"
ws_raw = wb.create_sheet("Raw_Data"); ws_log = wb.create_sheet("Cleaning_Log"); ws_d = wb.create_sheet("Data")
ws_lk = wb.create_sheet("Lookups"); ws_m = wb.create_sheet("Monthly"); ws_s = wb.create_sheet("Seasonality")
ws_r = wb.create_sheet("Region"); ws_c = wb.create_sheet("Category"); ws_p = wb.create_sheet("Products"); ws_st = wb.create_sheet("State")

# ================================================================ Raw_Data
raw_cols = list(raw.columns)
header(ws_raw, 1, raw_cols + ["Dup Check (formula)"])
numc = {"Quantity", "Unit Price", "Discount", "Sales Amount", "Profit"}
for r, row in enumerate(raw.itertuples(index=False), start=2):
    for c, (name, v) in enumerate(zip(raw_cols, row), start=1):
        if v == "": continue
        ws_raw.cell(row=r, column=c, value=float(v) if name in numc else v).font = F()
    ws_raw.cell(row=r, column=14, value=f'=IF(COUNTIF($A$2:A{r},A{r})>1,"Duplicate","Unique")').font = F()
widths(ws_raw, [16, 13, 24, 17, 10, 16, 20, 13, 9, 10, 9, 13, 11, 16]); ws_raw.freeze_panes = "A2"
ws_raw.auto_filter.ref = f"A1:N{RLAST}"

# ================================================================ Lookups
title(ws_lk, "Lookup Tables", "Blue text = reference inputs (from Product_Master.csv; State→Region learned from the dataset)")
header(ws_lk, 3, ["Product Name", "Product Category", "Sub-Category", "List Price (₹)"])
for i, r in enumerate(pm.itertuples(index=False), start=4):
    for c, v in enumerate(r, start=1):
        cell = ws_lk.cell(row=i, column=c, value=v); cell.font = F(color="0000FF"); cell.border = BOX
    ws_lk.cell(row=i, column=4).number_format = INR
PM_LAST = 3 + len(pm)
sr = clean.groupby("State")["Region"].first().sort_index()
header(ws_lk, 3, ["State", "Region"], col=6)
for i, (s, rg) in enumerate(sr.items(), start=4):
    for c, v in enumerate((s, rg), start=6):
        cell = ws_lk.cell(row=i, column=c, value=v); cell.font = F(color="0000FF"); cell.border = BOX
SR_LAST = 3 + len(sr)
widths(ws_lk, [26, 18, 16, 14, 3, 18, 12])

# ================================================================ Data (cleaned + formula columns)
dcols = ["Order ID", "Order Date", "Product Name", "Product Category", "Region", "State", "Customer Name", "Segment",
         "Quantity", "Unit Price", "Discount", "Sales Amount", "Profit", "Profit Imputed"]
header(ws_d, 1, dcols + ["Sub-Category (VLOOKUP)", "Year", "Month Start", "Calc Sales", "Sales Check",
                          "Profit Margin %", "Region Check (INDEX/MATCH)", "Month No", "Result"])
src = clean[dcols]
for r, row in enumerate(src.itertuples(index=False), start=2):
    for c, v in enumerate(row, start=1):
        if c == 2: v = v.to_pydatetime()
        ws_d.cell(row=r, column=c, value=v)
    ws_d.cell(row=r, column=15, value=f"=VLOOKUP(C{r},Lookups!$A$4:$D${PM_LAST},3,FALSE)")
    ws_d.cell(row=r, column=16, value=f"=YEAR(B{r})")
    ws_d.cell(row=r, column=17, value=f"=DATE(YEAR(B{r}),MONTH(B{r}),1)")
    ws_d.cell(row=r, column=18, value=f"=ROUND(I{r}*J{r}*(1-K{r}),2)")
    ws_d.cell(row=r, column=19, value=f'=IF(ABS(R{r}-L{r})<=1,"OK","Check")')
    ws_d.cell(row=r, column=20, value=f"=IF(L{r}=0,0,M{r}/L{r})")
    ws_d.cell(row=r, column=21, value=f'=IF(INDEX(Lookups!$G$4:$G${SR_LAST},MATCH(F{r},Lookups!$F$4:$F${SR_LAST},0))=E{r},"OK","Mismatch")')
    ws_d.cell(row=r, column=22, value=f"=MONTH(B{r})")
    ws_d.cell(row=r, column=23, value=f'=IF(M{r}<0,"Loss","Profit")')
    for c, fm in ((2, "dd-mmm-yyyy"), (10, INR), (11, "0%"), (12, INR), (13, INR), (17, MON), (18, INR), (20, PCT)):
        ws_d.cell(row=r, column=c).number_format = fm
for r in range(2, LAST + 1):
    for c in range(1, 25): ws_d.cell(row=r, column=c).font = F()
widths(ws_d, [16, 12, 24, 17, 10, 16, 20, 13, 9, 11, 9, 13, 12, 10, 16, 7, 12, 12, 11, 10, 14, 9, 9])
ws_d.freeze_panes = "C2"; ws_d.auto_filter.ref = f"A1:W{LAST}"

# ================================================================ Cleaning_Log
title(ws_log, "Data Cleaning Log", "Section A/B are live formulas on Raw_Data and Data. Section C is the Python audit trail (clean_dataset.py).")
header(ws_log, 4, ["A. Issues found in RAW file (formulas)", "Count", "How it was handled"])
rawr = lambda col: f"Raw_Data!${col}$2:${col}${RLAST}"
A = [
    ("Total raw rows", f"=COUNTA({rawr('A')})", "Starting point"),
    ("Duplicate rows (same Order ID repeated)", f'=COUNTIF({rawr("N")},"Duplicate")', "Removed - kept first occurrence"),
    ("Blank Region", f"=COUNTBLANK({rawr('E')})", "Filled from State (State→Region table)"),
    ("Blank Customer Name", f"=COUNTBLANK({rawr('G')})", 'Set to "Unknown Customer"'),
    ("Blank Discount", f"=COUNTBLANK({rawr('K')})", "Derived: 1 - Sales / (Qty × Unit Price)"),
    ("Blank Sales Amount", f"=COUNTBLANK({rawr('L')})", "Recalculated: Qty × Unit Price × (1 - Discount)"),
    ("Blank Profit", f"=COUNTBLANK({rawr('M')})", "Imputed with category average margin × Sales; flagged in 'Profit Imputed'"),
    ("Product names with stray spaces", f"=SUMPRODUCT(--(LEN({rawr('C')})<>LEN(TRIM({rawr('C')}))))", "TRIM"),
    ("Dates not in yyyy-mm-dd (text such as 15-Mar-2024)", f'=SUMPRODUCT(--(MID({rawr("B")},5,1)<>"-"))', "Converted to true Excel dates"),
]
for i, (a, b, c) in enumerate(A, start=5):
    ws_log.cell(row=i, column=1, value=a); ws_log.cell(row=i, column=2, value=b); ws_log.cell(row=i, column=3, value=c)
body(ws_log, 5, 4 + len(A), 1, 3, {2: INT})
r0 = 6 + len(A)
header(ws_log, r0, ["B. Validation of CLEANED data (formulas)", "Result", "Expected"])
B = [
    ("Clean rows", f"=COUNTA({DA})", "Raw rows - duplicates"),
    ("Raw rows - duplicates removed (cross-check)", "=B5-B6", "Must equal clean rows"),
    ("Duplicate Order IDs remaining", f"=SUMPRODUCT(--(COUNTIF({DA},{DA})>1))", "0"),
    ("Rows where Sales ≠ Qty × Price × (1-Disc)", f'=COUNTIF(Data!$S$2:$S${LAST},"Check")', "0"),
    ("Rows where Region ≠ Region implied by State", f'=COUNTIF(Data!$U$2:$U${LAST},"Mismatch")', "0"),
    ("Blank cells in Region/Customer/Discount/Sales/Profit",
     f"=COUNTBLANK(Data!$E$2:$E${LAST})+COUNTBLANK(Data!$G$2:$G${LAST})+COUNTBLANK(Data!$K$2:$M${LAST})", "0"),
    ("Rows with imputed Profit", f'=COUNTIF(Data!$N$2:$N${LAST},"Yes")', "Flagged, not hidden"),
]
for i, (a, b, c) in enumerate(B, start=r0 + 1):
    ws_log.cell(row=i, column=1, value=a); ws_log.cell(row=i, column=2, value=b); ws_log.cell(row=i, column=3, value=c)
body(ws_log, r0 + 1, r0 + len(B), 1, 3, {2: INT})
r1 = r0 + len(B) + 2
header(ws_log, r1, ["C. Python audit trail (after de-duplication)", "Rows", "Note"])
C = [("Rows trimmed of extra spaces (all text columns)", log["rows_with_extra_spaces_trimmed"], ""),
     ("Category values standardised (case/spaces)", log["category_values_standardised"], "e.g. 'technology ' → 'Technology'"),
     ("Region values standardised", log["region_values_standardised"], "e.g. 'west' → 'West'"),
     ("State values standardised", log["state_values_standardised"], "e.g. 'Tamilnadu' → 'Tamil Nadu', 'New Delhi' → 'Delhi'"),
     ("Customer names case-fixed", log["customer_names_case_fixed"], "e.g. 'AARAV SHARMA' → 'Aarav Sharma'"),
     ("Loss-making orders KEPT", log["loss_making_orders_kept"], "Real business signal (heavy discounts), not an error")]
for i, (a, b, c) in enumerate(C, start=r1 + 1):
    ws_log.cell(row=i, column=1, value=a); ws_log.cell(row=i, column=2, value=b); ws_log.cell(row=i, column=3, value=c)
body(ws_log, r1 + 1, r1 + len(C), 1, 3, {2: INT})
widths(ws_log, [58, 12, 70])

# ================================================================ Monthly
title(ws_m, "Monthly Sales Performance (pivot-style, formula driven)", "Equivalent of a PivotTable: Month × Sales/Profit/Orders/Quantity. Prev-month, MoM % and YTD mirror the DAX measures.")
header(ws_m, 4, ["Month", "Sales", "Profit", "Orders", "Quantity", "Prev Month Sales", "MoM Growth %", "YTD Sales", "Margin %"])
months = pd.date_range("2023-01-01", "2025-12-01", freq="MS")
M1, M2 = 5, 4 + len(months)
for i, m in enumerate(months, start=5):
    ws_m.cell(row=i, column=1, value=m.to_pydatetime())
    ws_m.cell(row=i, column=2, value=f"=SUMIFS({DS},{DM},$A{i})")
    ws_m.cell(row=i, column=3, value=f"=SUMIFS({DP},{DM},$A{i})")
    ws_m.cell(row=i, column=4, value=f"=COUNTIFS({DM},$A{i})")
    ws_m.cell(row=i, column=5, value=f"=SUMIFS({DQ},{DM},$A{i})")
    ws_m.cell(row=i, column=6, value="n/a" if i == 5 else f"=B{i-1}")
    ws_m.cell(row=i, column=7, value="n/a" if i == 5 else f'=IF(F{i}=0,"n/a",B{i}/F{i}-1)')
    ws_m.cell(row=i, column=8, value=f'=SUMIFS({DS},{DY},YEAR($A{i}),{DM},"<="&$A{i})')
    ws_m.cell(row=i, column=9, value=f"=IF(B{i}=0,0,C{i}/B{i})")
body(ws_m, M1, M2, 1, 9, {1: MON, 2: INR, 3: INR, 4: INT, 5: INT, 6: INR, 7: PCT, 8: INR, 9: PCT})
for i in range(M1, M2 + 1):
    for c in (6, 7): ws_m.cell(row=i, column=c).alignment = Alignment(horizontal="right")
TR = M2 + 1
ws_m.cell(row=TR, column=1, value="Total")
for c, col in ((2, "B"), (3, "C"), (4, "D"), (5, "E")): ws_m.cell(row=TR, column=c, value=f"=SUM({col}{M1}:{col}{M2})")
ws_m.cell(row=TR, column=9, value=f"=IF(B{TR}=0,0,C{TR}/B{TR})")
total_row(ws_m, TR, 1, 9)
for c, fm in ((2, INR), (3, INR), (4, INT), (5, INT), (9, PCT)): ws_m.cell(row=TR, column=c).number_format = fm
# yearly block
header(ws_m, 4, ["Year", "Sales", "Profit", "Orders", "Margin %", "YoY Sales Growth %"], col=11)
for i, y in enumerate((2023, 2024, 2025), start=5):
    ws_m.cell(row=i, column=11, value=y)
    ws_m.cell(row=i, column=12, value=f"=SUMIFS({DS},{DY},K{i})")
    ws_m.cell(row=i, column=13, value=f"=SUMIFS({DP},{DY},K{i})")
    ws_m.cell(row=i, column=14, value=f"=COUNTIFS({DY},K{i})")
    ws_m.cell(row=i, column=15, value=f"=IF(L{i}=0,0,M{i}/L{i})")
    ws_m.cell(row=i, column=16, value="n/a" if i == 5 else f"=L{i}/L{i-1}-1")
body(ws_m, 5, 7, 11, 16, {11: "0", 12: INR, 13: INR, 14: INT, 15: PCT, 16: PCT})
ws_m["P5"].alignment = Alignment(horizontal="right")
header(ws_m, 9, ["Highlights", "Value"], col=11)
hl = [("Highest sales month", f"=INDEX($A${M1}:$A${M2},MATCH(MAX($B${M1}:$B${M2}),$B${M1}:$B${M2},0))", MON),
      ("Highest month sales", f"=MAX($B${M1}:$B${M2})", INR),
      ("Lowest sales month", f"=INDEX($A${M1}:$A${M2},MATCH(MIN($B${M1}:$B${M2}),$B${M1}:$B${M2},0))", MON),
      ("Lowest month sales", f"=MIN($B${M1}:$B${M2})", INR),
      ("Average monthly sales", f"=AVERAGE($B${M1}:$B${M2})", INR)]
for i, (a, b, fm) in enumerate(hl, start=10):
    ws_m.cell(row=i, column=11, value=a); ws_m.cell(row=i, column=12, value=b)
body(ws_m, 10, 14, 11, 12)
for i, (_, _, fm) in enumerate(hl, start=10): ws_m.cell(row=i, column=12).number_format = fm
widths(ws_m, [12, 14, 13, 9, 10, 16, 13, 14, 10, 3, 24, 16, 14, 9, 10, 18])
ch = LineChart(); ch.add_data(Reference(ws_m, min_col=2, min_row=4, max_row=M2), titles_from_data=True)
ch.set_categories(Reference(ws_m, min_col=1, min_row=M1, max_row=M2))
ch.x_axis = DateAxis(crossAx=100); ch.x_axis.number_format = "mmm-yy"; ch.x_axis.majorTimeUnit = "months"; ch.y_axis.crossAx = 500
ch.y_axis.number_format = '"₹"#,##0,,"M"'; 
color_series(ch.series[0], BLUE); ch.series[0].smooth = False; ch.legend = None
style_chart(ch, "Monthly Sales Trend (₹, millions)", w=22, h=9)
ws_m.add_chart(ch, "K17")

# ================================================================ Seasonality
title(ws_s, "Seasonality: Sales by Calendar Month (all 3 years combined)")
header(ws_s, 4, ["Month No", "Month", "Sales (2023-25)", "Share of Total", "Orders"])
mn = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
for i in range(12):
    r = 5 + i
    ws_s.cell(row=r, column=1, value=i + 1); ws_s.cell(row=r, column=2, value=mn[i])
    ws_s.cell(row=r, column=3, value=f"=SUMIFS({DS},{DMN},A{r})")
    ws_s.cell(row=r, column=4, value=f"=C{r}/SUM($C$5:$C$16)")
    ws_s.cell(row=r, column=5, value=f"=COUNTIFS({DMN},A{r})")
body(ws_s, 5, 16, 1, 5, {3: INR, 4: PCT, 5: INT}); widths(ws_s, [10, 10, 16, 14, 10])
ch = BarChart(); ch.type = "col"; ch.add_data(Reference(ws_s, min_col=3, min_row=4, max_row=16), titles_from_data=True)
ch.set_categories(Reference(ws_s, min_col=2, min_row=5, max_row=16)); ch.legend = None
color_series(ch.series[0], BLUE); ch.y_axis.number_format = '"₹"#,##0,,"M"'
style_chart(ch, "Sales by Calendar Month (₹, millions)", w=18, h=8.5); ws_s.add_chart(ch, "G4")

# ================================================================ Region
reg = clean.groupby("Region")["Sales Amount"].sum().sort_values(ascending=False).index.tolist()
title(ws_r, "Region-wise Sales Performance")
header(ws_r, 4, ["Region", "Sales", "Profit", "Orders", "Quantity", "Margin %", "Share of Sales", "Avg Discount"])
R1, R2 = 5, 4 + len(reg)
for i, g in enumerate(reg, start=5):
    ws_r.cell(row=i, column=1, value=g)
    ws_r.cell(row=i, column=2, value=f"=SUMIFS({DS},{DR},$A{i})"); ws_r.cell(row=i, column=3, value=f"=SUMIFS({DP},{DR},$A{i})")
    ws_r.cell(row=i, column=4, value=f"=COUNTIFS({DR},$A{i})"); ws_r.cell(row=i, column=5, value=f"=SUMIFS({DQ},{DR},$A{i})")
    ws_r.cell(row=i, column=6, value=f"=IF(B{i}=0,0,C{i}/B{i})"); ws_r.cell(row=i, column=7, value=f"=B{i}/$B${R2+1}")
    ws_r.cell(row=i, column=8, value=f"=AVERAGEIFS({DDI},{DR},$A{i})")
body(ws_r, R1, R2, 1, 8, {2: INR, 3: INR, 4: INT, 5: INT, 6: PCT, 7: PCT, 8: PCT})
t = R2 + 1; ws_r.cell(row=t, column=1, value="Total")
for c, col in ((2, "B"), (3, "C"), (4, "D"), (5, "E")): ws_r.cell(row=t, column=c, value=f"=SUM({col}{R1}:{col}{R2})")
ws_r.cell(row=t, column=6, value=f"=C{t}/B{t}"); ws_r.cell(row=t, column=7, value=f"=SUM(G{R1}:G{R2})")
ws_r.cell(row=t, column=8, value=f"=AVERAGE({DDI})"); total_row(ws_r, t, 1, 8)
for c, fm in ((2, INR), (3, INR), (4, INT), (5, INT), (6, PCT), (7, PCT), (8, PCT)): ws_r.cell(row=t, column=c).number_format = fm
cats = clean.groupby("Product Category")["Sales Amount"].sum().sort_values(ascending=False).index.tolist()
r = t + 3
ws_r.cell(row=r - 1, column=1, value="Region × Category Sales (cross-tab)").font = F(bold=True, size=12, color=NAVY)
header(ws_r, r, ["Region"] + cats + ["Total"])
for i, g in enumerate(reg, start=r + 1):
    ws_r.cell(row=i, column=1, value=g)
    for j in range(len(cats)):
        col = L(2 + j)
        ws_r.cell(row=i, column=2 + j, value=f"=SUMIFS({DS},{DR},$A{i},{DC},{col}${r})")
    ws_r.cell(row=i, column=2 + len(cats), value=f"=SUM(B{i}:{L(1+len(cats))}{i})")
rr2 = r + len(reg); rt = rr2 + 1
ws_r.cell(row=rt, column=1, value="Total")
for j in range(len(cats) + 1): ws_r.cell(row=rt, column=2 + j, value=f"=SUM({L(2+j)}{r+1}:{L(2+j)}{rr2})")
body(ws_r, r + 1, rr2, 1, 2 + len(cats), {c: INR for c in range(2, 3 + len(cats))}); total_row(ws_r, rt, 1, 2 + len(cats))
for c in range(2, 3 + len(cats)): ws_r.cell(row=rt, column=c).number_format = INR
widths(ws_r, [16, 15, 15, 10, 11, 10, 14, 13])
ch = BarChart(); ch.type = "bar"; ch.add_data(Reference(ws_r, min_col=2, min_row=4, max_row=R2), titles_from_data=True)
ch.set_categories(Reference(ws_r, min_col=1, min_row=R1, max_row=R2)); ch.legend = None
ch.x_axis.scaling.orientation = "maxMin"; ch.y_axis.number_format = '"₹"#,##0,,"M"'; color_series(ch.series[0], BLUE)
style_chart(ch, "Sales by Region (₹, millions)", w=16, h=8); ws_r.add_chart(ch, "J4")

# ================================================================ Category
title(ws_c, "Category-wise Sales Contribution")
header(ws_c, 4, ["Category", "Sales", "Profit", "Orders", "Quantity", "Margin %", "Share of Sales"])
C1, C2 = 5, 4 + len(cats)
for i, g in enumerate(cats, start=5):
    ws_c.cell(row=i, column=1, value=g)
    ws_c.cell(row=i, column=2, value=f"=SUMIFS({DS},{DC},$A{i})"); ws_c.cell(row=i, column=3, value=f"=SUMIFS({DP},{DC},$A{i})")
    ws_c.cell(row=i, column=4, value=f"=COUNTIFS({DC},$A{i})"); ws_c.cell(row=i, column=5, value=f"=SUMIFS({DQ},{DC},$A{i})")
    ws_c.cell(row=i, column=6, value=f"=IF(B{i}=0,0,C{i}/B{i})"); ws_c.cell(row=i, column=7, value=f"=B{i}/$B${C2+1}")
body(ws_c, C1, C2, 1, 7, {2: INR, 3: INR, 4: INT, 5: INT, 6: PCT, 7: PCT})
t = C2 + 1; ws_c.cell(row=t, column=1, value="Total")
for c, col in ((2, "B"), (3, "C"), (4, "D"), (5, "E")): ws_c.cell(row=t, column=c, value=f"=SUM({col}{C1}:{col}{C2})")
ws_c.cell(row=t, column=6, value=f"=C{t}/B{t}"); ws_c.cell(row=t, column=7, value=f"=SUM(G{C1}:G{C2})"); total_row(ws_c, t, 1, 7)
for c, fm in ((2, INR), (3, INR), (4, INT), (5, INT), (6, PCT), (7, PCT)): ws_c.cell(row=t, column=c).number_format = fm
subs = clean.groupby("Sub-Category")["Sales Amount"].sum().sort_values(ascending=False).index.tolist()
r = t + 3
ws_c.cell(row=r - 1, column=1, value="Sub-Category Detail (uses the VLOOKUP column on Data)").font = F(bold=True, size=12, color=NAVY)
header(ws_c, r, ["Sub-Category", "Sales", "Profit", "Orders", "Quantity", "Margin %", "Share of Sales"])
for i, g in enumerate(subs, start=r + 1):
    ws_c.cell(row=i, column=1, value=g)
    ws_c.cell(row=i, column=2, value=f"=SUMIFS({DS},{DSUB},$A{i})"); ws_c.cell(row=i, column=3, value=f"=SUMIFS({DP},{DSUB},$A{i})")
    ws_c.cell(row=i, column=4, value=f"=COUNTIFS({DSUB},$A{i})"); ws_c.cell(row=i, column=5, value=f"=SUMIFS({DQ},{DSUB},$A{i})")
    ws_c.cell(row=i, column=6, value=f"=IF(B{i}=0,0,C{i}/B{i})"); ws_c.cell(row=i, column=7, value=f"=B{i}/$B${t}")
body(ws_c, r + 1, r + len(subs), 1, 7, {2: INR, 3: INR, 4: INT, 5: INT, 6: PCT, 7: PCT})
widths(ws_c, [18, 15, 15, 10, 11, 10, 14])
ch = DoughnutChart(); ch.holeSize = 55
ch.add_data(Reference(ws_c, min_col=2, min_row=4, max_row=C2), titles_from_data=True)
ch.set_categories(Reference(ws_c, min_col=1, min_row=C1, max_row=C2))
for idx, colr in enumerate([NAVY, BLUE, "9DC3E6"]):
    pt = DataPoint(idx=idx); pt.graphicalProperties.solidFill = colr; ch.series[0].dPt.append(pt)
from openpyxl.chart.label import DataLabelList
ch.dataLabels = DataLabelList(); ch.dataLabels.showPercent = True; ch.dataLabels.showVal = False
ch.dataLabels.showCatName = False; ch.dataLabels.showSerName = False; ch.dataLabels.showLeaderLines = False
style_chart(ch, "Category Contribution to Sales", w=12, h=9); ch.legend.position = "r"; ws_c.add_chart(ch, "I4")

# ================================================================ Products
prod = clean.groupby("Product Name")["Sales Amount"].sum().sort_values(ascending=False).index.tolist()
title(ws_p, "Product-wise Performance (sorted by Sales)")
header(ws_p, 4, ["Sales Rank", "Product", "Category", "Sales", "Profit", "Quantity", "Orders", "Margin %", "Profit Rank"])
P1, P2 = 5, 4 + len(prod)
for i, g in enumerate(prod, start=5):
    ws_p.cell(row=i, column=2, value=g)
    ws_p.cell(row=i, column=3, value=f"=INDEX(Lookups!$B$4:$B${PM_LAST},MATCH(B{i},Lookups!$A$4:$A${PM_LAST},0))")
    ws_p.cell(row=i, column=4, value=f"=SUMIFS({DS},{DPR},$B{i})"); ws_p.cell(row=i, column=5, value=f"=SUMIFS({DP},{DPR},$B{i})")
    ws_p.cell(row=i, column=6, value=f"=SUMIFS({DQ},{DPR},$B{i})"); ws_p.cell(row=i, column=7, value=f"=COUNTIFS({DPR},$B{i})")
    ws_p.cell(row=i, column=8, value=f"=IF(D{i}=0,0,E{i}/D{i})")
    ws_p.cell(row=i, column=1, value=f"=RANK(D{i},$D${P1}:$D${P2})"); ws_p.cell(row=i, column=9, value=f"=RANK(E{i},$E${P1}:$E${P2})")
body(ws_p, P1, P2, 1, 9, {4: INR, 5: INR, 6: INT, 7: INT, 8: PCT})
t = P2 + 1; ws_p.cell(row=t, column=2, value="Total")
for c, col in ((4, "D"), (5, "E"), (6, "F"), (7, "G")): ws_p.cell(row=t, column=c, value=f"=SUM({col}{P1}:{col}{P2})")
ws_p.cell(row=t, column=8, value=f"=E{t}/D{t}"); total_row(ws_p, t, 1, 9)
for c, fm in ((4, INR), (5, INR), (6, INT), (7, INT), (8, PCT)): ws_p.cell(row=t, column=c).number_format = fm
widths(ws_p, [10, 26, 17, 15, 14, 10, 9, 10, 11])
ch = BarChart(); ch.type = "bar"; ch.add_data(Reference(ws_p, min_col=4, min_row=4, max_row=P1 + 9), titles_from_data=True)
ch.set_categories(Reference(ws_p, min_col=2, min_row=P1, max_row=P1 + 9)); ch.legend = None
ch.x_axis.scaling.orientation = "maxMin"; ch.y_axis.number_format = '"₹"#,##0,,"M"'; color_series(ch.series[0], BLUE)
style_chart(ch, "Top 10 Products by Sales (₹, millions)", w=18, h=10); ws_p.add_chart(ch, "K4")
sc = ScatterChart(); sc.style = 13
s = Series(Reference(ws_p, min_col=5, min_row=P1, max_row=P2), Reference(ws_p, min_col=4, min_row=P1, max_row=P2), title="Products")
s.marker.symbol = "circle"; s.marker.size = 8; s.marker.graphicalProperties.solidFill = BLUE; s.marker.graphicalProperties.line.solidFill = NAVY
s.graphicalProperties.line.noFill = True; sc.series.append(s); sc.legend = None
sc.x_axis.number_format = '"₹"#,##0,,"M"'; sc.y_axis.number_format = '"₹"#,##0,,"M"'
style_chart(sc, "Profit vs Sales by Product (each dot = one product)", "Sales (₹ M)", "Profit (₹ M)", w=18, h=10); ws_p.add_chart(sc, "K25")

# ================================================================ State
sts = clean.groupby("State")["Sales Amount"].sum().sort_values(ascending=False).index.tolist()
title(ws_st, "State-wise Sales Performance")
header(ws_st, 4, ["State", "Region", "Sales", "Profit", "Orders", "Margin %", "Share of Sales"])
S1, S2 = 5, 4 + len(sts)
for i, g in enumerate(sts, start=5):
    ws_st.cell(row=i, column=1, value=g)
    ws_st.cell(row=i, column=2, value=f"=INDEX(Lookups!$G$4:$G${SR_LAST},MATCH(A{i},Lookups!$F$4:$F${SR_LAST},0))")
    ws_st.cell(row=i, column=3, value=f"=SUMIFS({DS},{DST},$A{i})"); ws_st.cell(row=i, column=4, value=f"=SUMIFS({DP},{DST},$A{i})")
    ws_st.cell(row=i, column=5, value=f"=COUNTIFS({DST},$A{i})"); ws_st.cell(row=i, column=6, value=f"=IF(C{i}=0,0,D{i}/C{i})")
    ws_st.cell(row=i, column=7, value=f"=C{i}/$C${S2+1}")
body(ws_st, S1, S2, 1, 7, {3: INR, 4: INR, 5: INT, 6: PCT, 7: PCT})
t = S2 + 1; ws_st.cell(row=t, column=1, value="Total")
for c, col in ((3, "C"), (4, "D"), (5, "E")): ws_st.cell(row=t, column=c, value=f"=SUM({col}{S1}:{col}{S2})")
ws_st.cell(row=t, column=6, value=f"=D{t}/C{t}"); ws_st.cell(row=t, column=7, value=f"=SUM(G{S1}:G{S2})"); total_row(ws_st, t, 1, 7)
for c, fm in ((3, INR), (4, INR), (5, INT), (6, PCT), (7, PCT)): ws_st.cell(row=t, column=c).number_format = fm
widths(ws_st, [18, 10, 15, 14, 9, 10, 14])
ch = BarChart(); ch.type = "bar"; ch.add_data(Reference(ws_st, min_col=3, min_row=4, max_row=S2), titles_from_data=True)
ch.set_categories(Reference(ws_st, min_col=1, min_row=S1, max_row=S2)); ch.legend = None
ch.x_axis.scaling.orientation = "maxMin"; ch.y_axis.number_format = '"₹"#,##0,,"M"'; color_series(ch.series[0], BLUE)
style_chart(ch, "Sales by State (₹, millions)", w=16, h=11); ws_st.add_chart(ch, "I4")

# ================================================================ Summary
ws = ws_sum
title(ws, "Sales Data Analysis - Excel Workbook", "Synthetic Indian office-products sales, Jan 2023 - Dec 2025 | all figures below are live formulas")
labels = ["Total Sales", "Total Profit", "Total Orders", "Total Quantity", "Profit Margin %", "Sales Growth % (2025 vs 2024)"]
vals = [f"=SUM({DS})", f"=SUM({DP})", f"=COUNTA({DA})", f"=SUM({DQ})", "=IF(B5=0,0,C5/B5)", "=Monthly!P7"]
fms = [INR, INR, INT, INT, PCT, PCT]
labels2 = ["Avg Order Value", "Loss-making Orders", "Top Region", "Top Category", "Best Month", "Weakest Month"]
vals2 = ["=B5/D5", f'=COUNTIF({DP},"<0")', f"=INDEX(Region!A{R1}:A{R2},MATCH(MAX(Region!B{R1}:B{R2}),Region!B{R1}:B{R2},0))",
         f"=INDEX(Category!A{C1}:A{C2},MATCH(MAX(Category!B{C1}:B{C2}),Category!B{C1}:B{C2},0))", "=Monthly!L10", "=Monthly!L12"]
fms2 = [INR, INT, "@", "@", MON, MON]
for rowl, rowv, lab, val, fm in ((4, 5, labels, vals, fms), (7, 8, labels2, vals2, fms2)):
    for j in range(6):
        c = 2 + j
        a = ws.cell(row=rowl, column=c, value=lab[j]); a.font = F(bold=True, color="FFFFFF", size=10); a.fill = PatternFill("solid", fgColor=BLUE)
        a.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        b = ws.cell(row=rowv, column=c, value=val[j]); b.font = F(bold=True, size=15, color=NAVY); b.fill = LIGHT_FILL
        b.number_format = fm[j]; b.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[rowl].height = 30; ws.row_dimensions[rowv].height = 34
ws["A11"] = "Reconciliation: every summary sheet must add up to the Data sheet"; ws["A11"].font = F(bold=True, size=12, color=NAVY)
header(ws, 12, ["Sheet", "Sales Total", "Difference vs Data", "Status"], col=2)
recs = [("Monthly", f"=Monthly!B{TR}"), ("Region", f"=Region!B{R2+1}"), ("Category", f"=Category!B{C2+1}"),
        ("Products", f"=Products!D{P2+1}"), ("State", f"=State!C{S2+1}"), ("Seasonality", "=SUM(Seasonality!C5:C16)")]
for i, (n, f) in enumerate(recs, start=13):
    ws.cell(row=i, column=2, value=n); ws.cell(row=i, column=3, value=f)
    ws.cell(row=i, column=4, value=f"=ROUND(C{i}-$B$5,2)"); ws.cell(row=i, column=5, value=f'=IF(D{i}=0,"OK","CHECK")')
body(ws, 13, 12 + len(recs), 2, 5, {3: INR, 4: INR})
ws["A21"] = "Sheet guide"; ws["A21"].font = F(bold=True, size=12, color=NAVY)
guide = [("Raw_Data", "Original file as received (1,840 rows) + duplicate-check formula"),
         ("Cleaning_Log", "What was wrong, how it was fixed, validation checks"),
         ("Data", "Cleaned 1,800 rows + formula columns (VLOOKUP, INDEX/MATCH, YEAR, DATE, IF)"),
         ("Lookups", "Product master and State→Region tables used by lookups"),
         ("Monthly / Seasonality", "Monthly trend, MoM %, YTD, YoY - with line and column charts"),
         ("Region / Category / Products / State", "Pivot-style summaries (SUMIFS/COUNTIFS) with charts, cross-tab and ranks")]
for i, (a, b) in enumerate(guide, start=22):
    ws.cell(row=i, column=2, value=a).font = F(bold=True); ws.cell(row=i, column=3, value=b).font = F()
ws["B29"] = ("Note: summary sheets are formula-driven pivot-style tables so they recalculate in any tool. "
             "To add a native PivotTable: select Data!A1:W1801 > Insert > PivotTable (steps in README).")
ws["B29"].font = F(italic=True, color="595959")
widths(ws, [3, 20, 20, 20, 20, 20, 22])

out = ROOT / "02_Excel" / "Sales_Analysis_Workbook.xlsx"
wb.save(out); print("saved", out)
