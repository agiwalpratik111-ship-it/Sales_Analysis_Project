"""
clean_dataset.py - cleans Original_Sales_Dataset.csv -> Cleaned_Sales_Dataset.csv and writes cleaning_log.json
Every step records how many rows it touched, so the cleaning is auditable.
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).resolve().parent.parent / "01_Data"
raw = pd.read_csv(D / "Original_Sales_Dataset.csv", dtype=str, keep_default_na=False, na_values=[""])
pm = pd.read_csv(D / "Product_Master.csv")
log = {"raw_rows": len(raw)}
df = raw.copy()

# 1. trim whitespace everywhere
text_cols = ["Order ID", "Order Date", "Product Name", "Product Category", "Region", "State", "Customer Name", "Segment"]
before = df[text_cols].copy()
for c in text_cols:
    df[c] = df[c].str.strip()
log["rows_with_extra_spaces_trimmed"] = int((before.fillna("") != df[text_cols].fillna("")).any(axis=1).sum())

# 2. remove exact duplicate records (all columns identical)
dups = df.duplicated(keep="first")
log["exact_duplicate_rows_removed"] = int(dups.sum())
df = df[~dups].copy()
log["duplicate_order_ids_after_dedup"] = int(df["Order ID"].duplicated().sum())

# 3. numeric types
for c in ["Quantity", "Unit Price", "Discount", "Sales Amount", "Profit"]:
    df[c] = pd.to_numeric(df[c], errors="coerce")

# 4. dates: two formats present (yyyy-mm-dd and dd-Mon-yyyy)
d1 = pd.to_datetime(df["Order Date"], format="%Y-%m-%d", errors="coerce")
d2 = pd.to_datetime(df["Order Date"], format="%d-%b-%Y", errors="coerce")
log["dates_in_non_standard_format_converted"] = int(d1.isna().sum())
df["Order Date"] = d1.fillna(d2)
log["unparseable_dates"] = int(df["Order Date"].isna().sum())

# 5. standardise text values
cat_before = df["Product Category"].copy(); reg_before = df["Region"].copy(); st_before = df["State"].copy()
df["Product Category"] = df["Product Category"].str.title()
df["Region"] = df["Region"].str.title()
df["Customer Name"] = df["Customer Name"].str.title()
df["State"] = df["State"].str.title().replace({"Tamilnadu": "Tamil Nadu", "New Delhi": "Delhi"})
log["category_values_standardised"] = int((cat_before != df["Product Category"]).sum())
log["region_values_standardised"] = int((reg_before.dropna() != df["Region"].dropna()).sum())
log["state_values_standardised"] = int((st_before != df["State"]).sum())
log["customer_names_case_fixed"] = int((raw.loc[df.index, "Customer Name"].dropna().str.strip() != df["Customer Name"].dropna()).sum())

# 6. missing Region -> derived from State (State->Region learned from the data itself)
state_region = df.dropna(subset=["Region"]).groupby("State")["Region"].agg(lambda s: s.mode()[0])
log["state_maps_to_more_than_one_region"] = int((df.dropna(subset=["Region"]).groupby("State")["Region"].nunique() > 1).sum())
miss = df["Region"].isna()
df.loc[miss, "Region"] = df.loc[miss, "State"].map(state_region)
log["missing_region_filled_from_state"] = int(miss.sum())

# 7. missing Customer Name -> "Unknown Customer" (cannot be recovered)
miss = df["Customer Name"].isna()
df.loc[miss, "Customer Name"] = "Unknown Customer"
log["missing_customer_name_set_to_unknown"] = int(miss.sum())

# 8. missing Discount -> implied by price maths: 1 - Sales / (Qty x Unit Price)
miss = df["Discount"].isna() & df["Sales Amount"].notna()
df.loc[miss, "Discount"] = (1 - df.loc[miss, "Sales Amount"] / (df.loc[miss, "Quantity"] * df.loc[miss, "Unit Price"])).round(2)
log["missing_discount_derived"] = int(miss.sum())

# 9. missing Sales -> Qty x Unit Price x (1 - Discount)
miss = df["Sales Amount"].isna()
df.loc[miss, "Sales Amount"] = (df.loc[miss, "Quantity"] * df.loc[miss, "Unit Price"] * (1 - df.loc[miss, "Discount"])).round(2)
log["missing_sales_recalculated"] = int(miss.sum())

# 10. missing Profit -> category average margin x Sales (flagged so analysts can exclude if they prefer)
df["Profit Imputed"] = df["Profit"].isna().map({True: "Yes", False: "No"})
margin = (df.groupby("Product Category")["Profit"].sum() / df.groupby("Product Category")["Sales Amount"].apply(lambda s: s[df.loc[s.index, "Profit"].notna()].sum()))
miss = df["Profit"].isna()
df.loc[miss, "Profit"] = (df.loc[miss, "Sales Amount"] * df.loc[miss, "Product Category"].map(margin)).round(2)
log["missing_profit_imputed"] = int(miss.sum())

# 11. validation checks
calc = (df["Quantity"] * df["Unit Price"] * (1 - df["Discount"])).round(2)
log["sales_formula_mismatches_gt_1_rupee"] = int(((calc - df["Sales Amount"]).abs() > 1).sum())
log["product_names_not_in_master"] = int((~df["Product Name"].isin(pm["Product Name"])).sum())
log["remaining_nulls"] = int(df.drop(columns=[]).isna().sum().sum())
log["negative_or_zero_quantity"] = int((df["Quantity"] <= 0).sum())
log["loss_making_orders_kept"] = int((df["Profit"] < 0).sum())   # real business signal, not an error

# 12. enrich + save
df = df.merge(pm[["Product Name", "Sub-Category"]], on="Product Name", how="left")
cols = ["Order ID", "Order Date", "Product Name", "Product Category", "Sub-Category", "Region", "State",
        "Customer Name", "Segment", "Quantity", "Unit Price", "Discount", "Sales Amount", "Profit", "Profit Imputed"]
df = df[cols].sort_values(["Order Date", "Order ID"]).reset_index(drop=True)
df["Order Date"] = df["Order Date"].dt.strftime("%Y-%m-%d")
df.to_csv(D / "Cleaned_Sales_Dataset.csv", index=False, encoding="utf-8-sig")
log["clean_rows"] = len(df)
json.dump(log, open(D / "cleaning_log.json", "w"), indent=2)
print(json.dumps(log, indent=2))
