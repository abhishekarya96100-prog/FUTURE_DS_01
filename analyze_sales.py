"""Future Interns Task 1 — Business Sales Performance Analytics.
Dataset in this package is synthetic practice data, not real client data.
"""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "sales_data_synthetic.csv"
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)

df = pd.read_csv(DATA, parse_dates=["Order_Date"])
print("Original shape:", df.shape)
print("Missing values before cleaning:\n", df.isna().sum())
print("Duplicate rows before cleaning:", df.duplicated().sum())

df = df.drop_duplicates()
df = df.dropna(subset=["Order_ID", "Order_Date", "Revenue", "Profit"]).copy()
df["Month"] = df["Order_Date"].dt.to_period("M").astype(str)

orders = df["Order_ID"].nunique()
revenue = df["Revenue"].sum()
profit = df["Profit"].sum()
kpis = pd.DataFrame([{
    "Total Revenue": revenue,
    "Total Profit": profit,
    "Total Orders": orders,
    "Units Sold": df["Quantity"].sum(),
    "Average Order Value": revenue / orders,
    "Profit Margin": profit / revenue if revenue else 0
}])
kpis.to_csv(OUT / "kpi_summary.csv", index=False)

tables = {
    "monthly_performance": df.groupby("Month", as_index=False).agg(Revenue=("Revenue","sum"), Profit=("Profit","sum")),
    "product_performance": df.groupby("Product", as_index=False).agg(Revenue=("Revenue","sum"), Units=("Quantity","sum"), Profit=("Profit","sum")).sort_values("Revenue", ascending=False),
    "category_performance": df.groupby("Category", as_index=False).agg(Revenue=("Revenue","sum"), Profit=("Profit","sum"), Units=("Quantity","sum")).sort_values("Revenue", ascending=False),
    "regional_performance": df.groupby("Region", as_index=False).agg(Revenue=("Revenue","sum"), Profit=("Profit","sum"), Orders=("Order_ID","nunique")).sort_values("Revenue", ascending=False),
    "channel_performance": df.groupby("Sales_Channel", as_index=False).agg(Revenue=("Revenue","sum"), Profit=("Profit","sum"), Orders=("Order_ID","nunique")).sort_values("Revenue", ascending=False)
}
for name, table in tables.items():
    table.to_csv(OUT / f"{name}.csv", index=False)

with pd.ExcelWriter(OUT / "sales_analysis_tables.xlsx") as writer:
    kpis.to_excel(writer, sheet_name="KPI Summary", index=False)
    for name, table in tables.items():
        table.to_excel(writer, sheet_name=name.replace("_performance","").title()[:31], index=False)

def bar_chart(table, x, y, title, filename):
    fig, ax = plt.subplots(figsize=(9, 5))
    table.sort_values(y).plot(x=x, y=y, kind="barh", legend=False, ax=ax)
    ax.set_title(title); ax.set_xlabel(y); ax.set_ylabel("")
    fig.tight_layout(); fig.savefig(OUT / filename, dpi=180); plt.close(fig)

monthly = tables["monthly_performance"]
fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(monthly["Month"], monthly["Revenue"], marker="o")
ax.set_title("Monthly Revenue Trend"); ax.set_xlabel("Month"); ax.set_ylabel("Revenue")
plt.xticks(rotation=45); fig.tight_layout()
fig.savefig(OUT / "monthly_revenue_trend.png", dpi=180); plt.close(fig)

bar_chart(tables["category_performance"], "Category", "Revenue", "Revenue by Category", "revenue_by_category.png")
bar_chart(tables["regional_performance"], "Region", "Revenue", "Revenue by Region", "revenue_by_region.png")
bar_chart(tables["product_performance"].head(10), "Product", "Revenue", "Top 10 Products by Revenue", "top_10_products.png")

print("\nAnalysis complete. Outputs saved to:", OUT)
print(kpis.to_string(index=False))
