import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

df = pd.read_csv("books_data.csv")

band_order = ["Low (<20)", "Mid (20-40)", "High (40+)"]
band_counts = df["price_band"].value_counts().reindex(band_order).fillna(0)
rating_avg = df.groupby("rating")["price_gbp"].mean().round(2)
stock_counts = df["in_stock"].map({True: "In stock", False: "Out of stock"}).value_counts()

fig, axes = plt.subplots(2, 2, figsize=(13, 9))
fig.suptitle("Books Price Analysis Dashboard (books.toscrape.com)", fontsize=16, fontweight="bold")

# 1. KPI card
ax = axes[0][0]
ax.axis("off")
kpis = [
    ("Total books", f"{len(df):,}"),
    ("Average price", f"£{df['price_gbp'].mean():.2f}"),
    ("Average rating", f"{df['rating'].mean():.2f} / 5"),
    ("Cheapest book", f"£{df['price_gbp'].min():.2f}"),
    ("Most expensive", f"£{df['price_gbp'].max():.2f}"),
]
for i, (name, value) in enumerate(kpis):
    ax.text(0.05, 0.9 - i * 0.18, name, fontsize=12, color="gray")
    ax.text(0.55, 0.9 - i * 0.18, value, fontsize=15, fontweight="bold")
ax.set_title("Key numbers", loc="left", fontweight="bold")

# 2. Books per price band
ax = axes[0][1]
bars = ax.bar(band_counts.index, band_counts.values, color=["#4C9F70", "#E0A030", "#C0504D"])
ax.bar_label(bars)
ax.set_title("Number of books by price band", fontweight="bold")
ax.set_ylabel("Books")

# 3. Average price by rating
ax = axes[1][0]
bars = ax.bar(rating_avg.index.astype(str), rating_avg.values, color="#4472C4")
ax.bar_label(bars, fmt="£%.2f")
ax.set_title("Average price by star rating", fontweight="bold")
ax.set_xlabel("Rating (stars)")
ax.set_ylabel("Average price (£)")

# 4. Stock status
ax = axes[1][1]
ax.pie(stock_counts.values, labels=stock_counts.index, autopct="%1.0f%%", startangle=90,
       colors=["#4C9F70", "#C0504D"][: len(stock_counts)])
ax.set_title("Stock status", fontweight="bold")

plt.tight_layout(rect=[0, 0, 1, 0.95])
plt.savefig("books_dashboard.png", dpi=150)
print("Saved books_dashboard.png")
