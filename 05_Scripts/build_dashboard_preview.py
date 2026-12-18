"""Reference render (matplotlib) of the intended Power BI dashboard layout, using the real cleaned data.
This is NOT a Power BI file or screenshot - it is a design target for the build guide."""
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
d = pd.read_csv(ROOT / "01_Data" / "Cleaned_Sales_Dataset.csv", parse_dates=["Order Date"])
SA, PR = "Sales Amount", "Profit"
NAVY, BLUE, LB, GREY, BG = "#1F4E79", "#2E75B6", "#9DC3E6", "#7F7F7F", "#F2F2F2"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8})
M = lambda x, p=1: f"₹{x/1e6:.{p}f}M"

S, P = d[SA].sum(), d[PR].sum(); O = d["Order ID"].nunique(); Q = d.Quantity.sum()
y = d.groupby(d["Order Date"].dt.year)[SA].sum(); g = y.iloc[-1] / y.iloc[-2] - 1
fig = plt.figure(figsize=(16, 9), dpi=110, facecolor=BG)
fig.text(0.02, 0.95, "Sales Performance Dashboard", fontsize=18, fontweight="bold", color=NAVY)
fig.text(0.02, 0.925, "Reference render of intended Power BI layout (matplotlib, real cleaned data) - not a Power BI screenshot", fontsize=8, color=GREY)
for i, t in enumerate(["Date: 01-Jan-2023 → 31-Dec-2025", "Region: All", "Category: All", "Product: All", "Year: 2025 (for growth KPI)"]):
    fig.patches.append(FancyBboxPatch((0.50 + i * 0.1, 0.935), 0.095, 0.03, boxstyle="round,pad=0.002", transform=fig.transFigure, fc="white", ec="#BFBFBF"))
    fig.text(0.5475 + i * 0.1, 0.95, t, ha="center", va="center", fontsize=6.5, color="#404040")
cards = [("Total Sales", M(S, 2)), ("Total Profit", M(P, 2)), ("Total Orders", f"{O:,}"), ("Total Quantity", f"{Q:,}"),
         ("Profit Margin %", f"{P/S*100:.1f}%"), ("Sales Growth % (2025)", f"{g*100:.1f}%")]
for i, (a, b) in enumerate(cards):
    x0 = 0.02 + i * 0.1635
    fig.patches.append(FancyBboxPatch((x0, 0.82), 0.155, 0.085, boxstyle="round,pad=0.002", transform=fig.transFigure, fc="white", ec="#D9D9D9"))
    fig.text(x0 + 0.0775, 0.885, a, ha="center", fontsize=9, color=GREY)
    fig.text(x0 + 0.0775, 0.842, b, ha="center", fontsize=19, fontweight="bold", color=NAVY)

def ax_(rect, t):
    a = fig.add_axes(rect, facecolor="white")
    a.set_title(t, loc="left", fontsize=10, fontweight="bold", color=NAVY, pad=6)
    for s in ("top", "right"): a.spines[s].set_visible(False)
    for s in ("left", "bottom"): a.spines[s].set_color("#BFBFBF")
    a.tick_params(colors="#404040", labelsize=7)
    return a
mo = d.groupby(d["Order Date"].dt.to_period("M"))[SA].sum()
a = ax_([0.04, 0.50, 0.44, 0.27], "Monthly Sales Trend")
a.plot(range(len(mo)), mo.values / 1e6, color=BLUE, lw=2); a.fill_between(range(len(mo)), mo.values / 1e6, color=LB, alpha=.3)
a.set_xticks(range(0, len(mo), 3)); a.set_xticklabels([str(p.strftime("%b-%y")) for p in mo.index[::3]], rotation=0); a.set_ylabel("₹ M"); a.grid(axis="y", color="#E7E6E6")
r = d.groupby("Region")[SA].sum().sort_values()
a = ax_([0.55, 0.50, 0.20, 0.27], "Sales by Region"); a.barh(r.index, r.values / 1e6, color=BLUE)
for i, v in enumerate(r.values): a.text(v / 1e6, i, f" {M(v)}", va="center", fontsize=7)
a.set_xlim(0, r.max() / 1e6 * 1.25)
c = d.groupby("Product Category")[SA].sum().sort_values(ascending=False)
a = fig.add_axes([0.78, 0.50, 0.20, 0.27], facecolor="white"); a.set_title("Category Contribution", loc="left", fontsize=10, fontweight="bold", color=NAVY, pad=6)
a.pie(c.values, labels=c.index, colors=[NAVY, BLUE, LB], autopct="%1.1f%%", pctdistance=.78, wedgeprops=dict(width=.42, edgecolor="white"), textprops={"fontsize": 7}, startangle=90)
for t in a.texts: 
    if "%" in t.get_text(): t.set_color("white")
p = d.groupby("Product Name").agg(s=(SA, "sum"), p=(PR, "sum"))
t10 = p.s.sort_values(ascending=False).head(10)[::-1]
a = ax_([0.10, 0.06, 0.25, 0.36], "Top 10 Products by Sales"); a.barh(t10.index, t10.values / 1e6, color=NAVY)
for i, v in enumerate(t10.values): a.text(v / 1e6, i, f" {M(v,2)}", va="center", fontsize=7)
a.set_xlim(0, t10.max() / 1e6 * 1.22)
a = ax_([0.42, 0.06, 0.25, 0.36], "Profit vs Sales by Product")
cm = d.drop_duplicates("Product Name").set_index("Product Name")["Product Category"]
for k, col in (("Technology", NAVY), ("Furniture", BLUE), ("Office Supplies", "#A5A5A5")):
    q = p[cm.reindex(p.index) == k]; a.scatter(q.s / 1e6, q.p / 1e6, s=28, color=col, label=k, alpha=.9)
a.set_xlabel("Total Sales (₹ M)"); a.set_ylabel("Total Profit (₹ M)"); a.legend(fontsize=7, frameon=False); a.grid(color="#E7E6E6")
st = d.groupby("State")[SA].sum().sort_values().tail(10)
a = ax_([0.76, 0.06, 0.22, 0.36], "Sales by State (Power BI: filled map)"); a.barh(st.index, st.values / 1e6, color=BLUE)
for i, v in enumerate(st.values): a.text(v / 1e6, i, f" {M(v)}", va="center", fontsize=7)
a.set_xlim(0, st.max() / 1e6 * 1.25)
fig.savefig(ROOT / "images" / "dashboard_reference.png", facecolor=BG); print("ok")
