# Business Insights Report

**Scope:** 1,800 cleaned orders, Jan 2023 - Dec 2025 | Total sales ₹29.48 M | Profit ₹4.00 M (13.6%) | 1,800 orders | 11,600 units

> ⚠️ **Data note:** the dataset is **synthetic** (generated with a fixed random seed to look like an Indian office-products retailer). The insights below are genuinely derived from *this* dataset by calculation, but they describe this dataset - not a real company. Say this clearly in interviews; it is a strength, because it shows you know what you analysed.

## Headline KPIs
| KPI | Value |
|---|---|
| Total Sales | ₹29,476,119 |
| Total Profit | ₹4,003,684 |
| Profit Margin | 13.58% |
| Total Orders | 1,800 |
| Total Quantity | 11,600 |
| Avg Order Value | ₹16,376 |
| Sales growth 2025 vs 2024 | 25.4% |
| Loss-making orders | 107 |

## Yearly performance
| Year | Sales | Profit | Margin | Orders | Avg Order Value | Sales growth |
|---|---|---|---|---|---|---|
| 2023 | ₹7,453,611 | ₹1,004,433 | 13.5% | 480 | ₹15,528 | - |
| 2024 | ₹9,771,067 | ₹1,311,689 | 13.4% | 600 | ₹16,285 | 31.1% |
| 2025 | ₹12,251,441 | ₹1,687,562 | 13.8% | 720 | ₹17,016 | 25.4% |

## Key insights
### 1. South and West generate most of the revenue
South is the top region with ₹9.94 M (33.7% of sales), followed by West (₹8.54 M, 29.0%). Together they deliver 62.7% of revenue. Central is the smallest at 4.4%.

*Evidence: Region sheet / Region bar chart*

### 2. Technology brings the most sales but Office Supplies brings the most profit per rupee
Technology is 51.1% of sales but its margin is only 10.0%. Office Supplies is just 16.8% of sales yet earns 40.4% of total profit (margin 32.7%). Furniture: 32.1% of sales, margin 9.4%.

*Evidence: Category sheet / Donut chart*

### 3. The biggest-selling products are among the least profitable
Business Laptop 15in is the #1 product by sales (₹3.29 M) but earns only 1.4% margin (₹45,259 profit). Conference Table (₹1.99 M sales) has a 0.63% margin. The top profit earners are Desk Organizer (₹225,187), Whiteboard 4x3 (₹222,893), Wireless Mouse (₹194,448), Notebook Pack (10) (₹189,930), Storage Rack (₹183,699) - mostly low-priced items.

*Evidence: Products sheet / Profit vs Sales scatter*

### 4. Discounts of 20% or more destroy profit
Margin by discount level: 0% → 21.1%; 5% → 17.3%; 10% → 12.6%; 15% → 6.3%; 20% → -1.5%; 30% → -14.5%. Orders with ≥20% discount (261 orders, 14.5% of all orders) have a combined profit of -₹242,021, while orders with <20% discount earn a 16.8% margin. There are 107 loss-making orders totalling -₹451,455 of losses; 77% of them carried a ≥20% discount.

*Evidence: Data sheet (Result column) / discount analysis*

### 5. Sales are seasonal, with a strong year-end peak
Nov is the strongest calendar month (₹3.90 M, 13.2% of 3-year sales) and Jun the weakest (₹1.72 M). October-December contribute 30.6% of sales. November is the best month in each of the three years individually. Highest single month: Nov 2025 (₹1.77 M); lowest: Apr 2023 (₹0.29 M).

*Evidence: Seasonality sheet / Monthly trend*

### 6. The business is growing, and not by sacrificing margin
Sales grew 31.1% in 2024 and 25.4% in 2025 (to ₹12.25 M). Orders grew 25.0% and 20.0%, and average order value rose from ₹15,528 to ₹17,016. Profit margin stayed between 13.4% and 13.8%. Note: growth is slowing (31.1% → 25.4%).

*Evidence: Monthly sheet (yearly block)*

### 7. Smaller regions are the most profitable - a growth opportunity
Central (15.9%) and East (15.3%) have the best margins vs the company average of 13.6%, but together make only 14.3% of sales. East gives the highest average discount (10.3% vs 7.5% for other regions), so its margin is held up by product mix (Office Supplies = 26.5% of East sales vs 15.7% in South). Caution: these regions have few orders (East 229, Central 83), so margins are less stable.

*Evidence: Region sheet / cross-tab*

### 8. Maharashtra is the single biggest state; sales are not dependent on a few customers
Top 3 states: Maharashtra (₹6.05 M), Karnataka (₹3.52 M), Delhi (₹2.56 M) = 41.1% of sales. Lowest margins by state: Odisha (7.8%), Karnataka (11.2%). The top 10 customers account for only 11.5% of sales across 220 named customers, so customer concentration risk is low.

*Evidence: State sheet / Customer analysis*

## Region / category snapshot
| Region | Sales | Share | Profit | Margin | Avg Discount |
|---|---|---|---|---|---|
| South | ₹9,935,821 | 33.7% | ₹1,297,941 | 13.1% | 7.5% |
| West | ₹8,541,992 | 29.0% | ₹1,219,733 | 14.3% | 7.0% |
| North | ₹6,783,951 | 23.0% | ₹835,105 | 12.3% | 7.7% |
| East | ₹2,922,394 | 9.9% | ₹445,988 | 15.3% | 10.3% |
| Central | ₹1,291,960 | 4.4% | ₹204,916 | 15.9% | 7.8% |

| Category | Sales | Share | Profit | Margin |
|---|---|---|---|---|
| Technology | ₹15,050,863 | 51.1% | ₹1,498,242 | 10.0% |
| Furniture | ₹9,469,405 | 32.1% | ₹886,721 | 9.4% |
| Office Supplies | ₹4,955,851 | 16.8% | ₹1,618,722 | 32.7% |

## Recommendations (judgement calls based on the findings above)
These are *recommendations*, not findings - they are suggestions a business analyst would put forward for discussion.
1. **Put a discount guard-rail on Technology and Furniture.** Orders at ≥20% discount lose money overall; consider requiring approval above 15% for high-ticket items (laptops, smartphones, conference tables).
2. **Protect margin on the best-selling products.** Review pricing/costs for Business Laptop 15in and Conference Table - high revenue, almost no profit.
3. **Cross-sell Office Supplies.** It has the highest margin (32.7%); bundling with Technology/Furniture orders could lift overall margin.
4. **Grow East and Central.** Good margins on a small base; test targeted campaigns, then re-check margin as volume grows.
5. **Plan stock and campaigns around the Oct-Dec peak**, and use promotions to lift weaker months (Jun).
6. **Watch the growth slowdown** (31.1% → 25.4%) and monitor whether order growth or order value is driving it.

## Limitations
* Synthetic data; no cost, returns, or marketing-spend columns, so profit is as given.
* 6 missing profit values were imputed using category-average margin (flagged in `Profit Imputed`).
* One product per order line (Order ID is unique per row), so "Total Orders" equals row count.
* Only 3 years of data, so seasonality conclusions are indicative.
