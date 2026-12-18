"""
generate_dataset.py
Creates a realistic, SYNTHETIC Indian office-products sales dataset (seeded -> reproducible)
and then deliberately injects typical data-quality problems so the cleaning step is meaningful.

Output: ../01_Data/Original_Sales_Dataset.csv   (messy "raw" file, 1,840 rows)
"""
import calendar
import random
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)
random.seed(SEED)
OUT = Path(__file__).resolve().parent.parent / "01_Data"

# ------------------------------------------------------------------ master data
# state: (region, sampling weight)
STATES = {
    "Maharashtra": ("West", .14), "Gujarat": ("West", .07), "Goa": ("West", .01),
    "Delhi": ("North", .07), "Uttar Pradesh": ("North", .07), "Punjab": ("North", .03),
    "Haryana": ("North", .03), "Rajasthan": ("North", .03),
    "Karnataka": ("South", .09), "Tamil Nadu": ("South", .08), "Telangana": ("South", .05),
    "Kerala": ("South", .03), "Andhra Pradesh": ("South", .03),
    "West Bengal": ("East", .05), "Odisha": ("East", .02), "Bihar": ("East", .02),
    "Madhya Pradesh": ("Central", .04), "Chhattisgarh": ("Central", .015),
}
# product: (category, sub-category, list price INR, base margin)
PRODUCTS = {
    "Business Laptop 15in": ("Technology", "Computers", 58000, .14),
    "Smartphone Pro": ("Technology", "Phones", 42000, .12),
    "Tablet 10in": ("Technology", "Phones", 24000, .15),
    "27in Monitor": ("Technology", "Computers", 16500, .17),
    "Laser Printer": ("Technology", "Printers", 14500, .18),
    "External SSD 1TB": ("Technology", "Accessories", 7500, .22),
    "Bluetooth Headphones": ("Technology", "Accessories", 4200, .26),
    "Mechanical Keyboard": ("Technology", "Accessories", 3200, .28),
    "Wi-Fi Router": ("Technology", "Networking", 2800, .24),
    "Webcam HD": ("Technology", "Accessories", 2600, .27),
    "Wireless Mouse": ("Technology", "Accessories", 900, .30),
    "Conference Table": ("Furniture", "Tables", 34000, .08),
    "Sofa 3-Seater": ("Furniture", "Seating", 28000, .12),
    "Standing Desk": ("Furniture", "Tables", 21000, .10),
    "Ergonomic Office Chair": ("Furniture", "Seating", 9800, .20),
    "Filing Cabinet": ("Furniture", "Storage", 7800, .22),
    "Bookshelf 5-Tier": ("Furniture", "Storage", 6200, .24),
    "Storage Rack": ("Furniture", "Storage", 4800, .25),
    "Desk Lamp LED": ("Furniture", "Lighting", 1500, .32),
    "Paper Shredder": ("Office Supplies", "Machines", 6500, .30),
    "Label Printer": ("Office Supplies", "Machines", 5200, .32),
    "Whiteboard 4x3": ("Office Supplies", "Presentation", 2400, .36),
    "Printer Ink Cartridge": ("Office Supplies", "Consumables", 1800, .38),
    "Notebook Pack (10)": ("Office Supplies", "Paper", 650, .42),
    "Desk Organizer": ("Office Supplies", "Storage", 700, .40),
    "Stapler Heavy Duty": ("Office Supplies", "Fasteners", 450, .44),
    "A4 Paper Ream (500)": ("Office Supplies", "Paper", 380, .35),
    "Ballpoint Pens Box": ("Office Supplies", "Writing", 220, .46),
    "Sticky Notes Pack": ("Office Supplies", "Paper", 180, .45),
    "Binder Clips Pack": ("Office Supplies", "Fasteners", 150, .48),
}
FIRST = ["Aarav", "Vivaan", "Aditya", "Arjun", "Rohan", "Karan", "Rahul", "Amit", "Sanjay", "Vikram",
         "Priya", "Ananya", "Neha", "Pooja", "Sneha", "Kavya", "Riya", "Isha", "Meera", "Divya",
         "Rajesh", "Suresh", "Manoj", "Deepak", "Nikhil", "Pallavi", "Shruti", "Anjali", "Varun", "Tanvi"]
LAST = ["Sharma", "Patil", "Mehta", "Iyer", "Reddy", "Nair", "Singh", "Gupta", "Verma", "Kulkarni",
        "Joshi", "Desai", "Banerjee", "Das", "Chopra", "Malhotra", "Rao", "Shetty", "Bhatt", "Khan"]

# ------------------------------------------------------------------ customers
names = [f"{f} {l}" for f in FIRST for l in LAST]
cust_names = rng.choice(names, 220, replace=False)
st_names = list(STATES)
st_w = np.array([STATES[s][1] for s in st_names]); st_w /= st_w.sum()
cust_state = rng.choice(st_names, 220, p=st_w)
cust_seg = rng.choice(["Consumer", "Corporate", "Home Office"], 220, p=[.5, .3, .2])

# ------------------------------------------------------------------ orders per month
YEAR_ORDERS = {2023: 480, 2024: 600, 2025: 720}                       # business growing each year
SEASON = np.array([.85, .80, 1.10, .95, .90, .80, .80, .90, 1.00, 1.25, 1.40, 1.25])  # festive Q4 peak
SEASON = SEASON / SEASON.sum()

prod_names = list(PRODUCTS)
price_arr = np.array([PRODUCTS[p][2] for p in prod_names], dtype=float)
p_w = price_arr ** -0.25; p_w /= p_w.sum()
DISC = [0, .05, .10, .15, .20, .30]
DISC_W = {"default": [.40, .18, .16, .12, .09, .05], "East": [.28, .15, .17, .15, .14, .11]}

rows = []
for year, n in YEAR_ORDERS.items():
    counts = rng.multinomial(n, SEASON)
    for m, c in enumerate(counts, start=1):
        for _ in range(c):
            day = int(rng.integers(1, calendar.monthrange(year, m)[1] + 1))
            ci = int(rng.integers(0, 220))
            prod = prod_names[int(rng.choice(len(prod_names), p=p_w))]
            cat, sub, lp, mg = PRODUCTS[prod]
            price = round(lp * rng.uniform(.97, 1.03))
            if lp > 20000: qty = int(rng.integers(1, 4))
            elif lp > 5000: qty = int(rng.integers(1, 6))
            elif lp > 1000: qty = int(rng.integers(1, 9))
            else: qty = int(rng.integers(1, 21))
            state = cust_state[ci]; region = STATES[state][0]
            disc = float(rng.choice(DISC, p=DISC_W.get(region, DISC_W["default"])))
            unit_cost = lp * (1 - mg) * rng.uniform(.97, 1.03)
            sales = round(qty * price * (1 - disc), 2)
            profit = round(qty * (price * (1 - disc) - unit_cost), 2)
            rows.append(dict(**{"Order Date": pd.Timestamp(year, m, day)},
                             **{"Product Name": prod, "Product Category": cat, "Region": region,
                                "State": state, "Customer Name": cust_names[ci], "Segment": cust_seg[ci],
                                "Quantity": qty, "Unit Price": price, "Discount": disc,
                                "Sales Amount": sales, "Profit": profit}))

df = pd.DataFrame(rows).sort_values("Order Date", kind="stable").reset_index(drop=True)
df.insert(0, "Order ID", [f"ORD-{d.year}-{i+1:05d}" for i, d in enumerate(df["Order Date"])])
n = len(df)
print("clean synthetic rows:", n)

# ------------------------------------------------------------------ inject data-quality problems
raw = df.copy()
raw["Order Date"] = raw["Order Date"].dt.strftime("%Y-%m-%d")
perm = list(rng.permutation(n))
def take(k):
    out, perm[:] = perm[:k], perm[k:]
    return out

i_reg, i_cus, i_dis, i_sal, i_pro = take(25), take(15), take(12), take(10), take(6)
i_regfmt, i_stfmt, i_catfmt, i_pws, i_dt, i_cup = take(30), take(25), take(20), take(10), take(30), take(15)

raw.loc[i_reg, "Region"] = np.nan
raw.loc[i_cus, "Customer Name"] = np.nan
raw.loc[i_dis, "Discount"] = np.nan
raw.loc[i_sal, "Sales Amount"] = np.nan
raw.loc[i_pro, "Profit"] = np.nan
raw.loc[i_regfmt, "Region"] = [random.choice([lambda s: s.lower(), lambda s: s.upper(), lambda s: " " + s + " "])(raw.at[i, "Region"]) for i in i_regfmt]
def state_variant(s):
    alias = {"Tamil Nadu": "Tamilnadu", "Delhi": "New Delhi"}
    return random.choice([s.upper(), s.lower(), s + " ", alias.get(s, s.upper())])
raw.loc[i_stfmt, "State"] = [state_variant(raw.at[i, "State"]) for i in i_stfmt]
raw.loc[i_catfmt, "Product Category"] = [random.choice([lambda s: s.lower(), lambda s: s.upper(), lambda s: s + " "])(raw.at[i, "Product Category"]) for i in i_catfmt]
raw.loc[i_pws, "Product Name"] = [raw.at[i, "Product Name"] + "  " for i in i_pws]
raw.loc[i_dt, "Order Date"] = [pd.Timestamp(raw.at[i, "Order Date"]).strftime("%d-%b-%Y") for i in i_dt]
raw.loc[i_cup, "Customer Name"] = [raw.at[i, "Customer Name"].upper() for i in i_cup]

# 40 exact duplicate rows (double-submitted orders) inserted right after the original
dup_idx = set(rng.choice(n, 40, replace=False).tolist())
out = []
for i, r in raw.iterrows():
    out.append(r)
    if i in dup_idx:
        out.append(r.copy())
raw = pd.DataFrame(out).reset_index(drop=True)

raw.to_csv(OUT / "Original_Sales_Dataset.csv", index=False, encoding="utf-8-sig")
print("raw rows written:", len(raw))

# reference table used for lookups (Excel VLOOKUP / Power BI product dimension)
pm = pd.DataFrame([{"Product Name": p, "Product Category": v[0], "Sub-Category": v[1], "List Price": v[2]}
                   for p, v in PRODUCTS.items()])
pm.to_csv(OUT / "Product_Master.csv", index=False)
