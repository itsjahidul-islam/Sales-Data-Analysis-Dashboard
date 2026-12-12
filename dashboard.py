"""Sales Data Analysis Dashboard - CodeWithJahid (all data is simulated)."""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.ticker import FuncFormatter
MILLIONS = FuncFormatter(lambda v, _: f"{v / 1e6:.1f}M")

# ---------- 1. DATA ----------
def make_data(seed=42, n=1500):
    rng = np.random.default_rng(seed)
    cats = {"Electronics": 9000, "Clothing": 1800, "Grocery": 450, "Home": 2600}
    df = pd.DataFrame({
        "order_id": np.arange(1, n + 1),
        "date": pd.Timestamp("2026-01-01") + pd.to_timedelta(rng.integers(0, 334, n), unit="D"),
        "region": rng.choice(["Dhaka", "Chattogram", "Sylhet", "Rajshahi"], n, p=[0.4, 0.25, 0.2, 0.15]),
        "category": rng.choice(list(cats), n, p=[0.15, 0.3, 0.35, 0.2]),
        "quantity": rng.integers(1, 5, n),
    })
    df["unit_price"] = df["category"].map(cats) * rng.uniform(0.8, 1.2, n)
    df["revenue"] = (df["quantity"] * df["unit_price"]).round(0)
    df.loc[df["date"].dt.month == 11, "revenue"] *= 1.4        # November sale
    df.loc[[10, 77, 300], "revenue"] = np.nan                  # missing values
    return pd.concat([df, df.iloc[[5, 5]]], ignore_index=True) # duplicates

def clean(df):
    n0 = len(df)
    df = df.drop_duplicates().dropna(subset=["revenue"]).copy()
    df["month"] = df["date"].dt.to_period("M").dt.to_timestamp()
    print(f"cleaned: {n0} -> {len(df)} rows")
    return df

# ---------- 2. KPIs ----------
def kpis(df):
    return {
        "Revenue": df["revenue"].sum(),
        "Orders": df["order_id"].nunique(),
        "Avg order": df["revenue"].mean(),
        "Units": int(df["quantity"].sum()),
    }

def monthly(df):
    m = df.groupby("month")["revenue"].sum()
    return pd.DataFrame({"revenue": m, "growth_%": (m.pct_change() * 100).round(1)})

# ---------- 3. CHARTS ----------
INK, BLUE, ORANGE, GREEN = "#e8edf7", "#4f8ef7", "#f98c4a", "#37c9a0"

def style(ax, title):
    ax.set_facecolor("#141c33"); ax.set_title(title, color=INK, loc="left", fontsize=13, fontweight="bold")
    for s in ax.spines.values(): s.set_visible(False)
    ax.tick_params(colors="#9fb0d0"); ax.yaxis.label.set_color("#9fb0d0")

def build_dashboard(df, path="dashboard.png", region=None):
    if region: df = df[df["region"] == region]
    k = kpis(df)
    fig = plt.figure(figsize=(14, 8), facecolor="#0c1220")
    fig.suptitle("Sales Dashboard" + (f" - {region}" if region else " - all regions"), color=INK, fontsize=20, fontweight="bold", x=0.05, ha="left")
    for i, (name, v) in enumerate(k.items()):
        ax = fig.add_axes([0.05 + i * 0.235, 0.80, 0.21, 0.11]); ax.axis("off")
        ax.add_patch(plt.Rectangle((0, 0), 1, 1, color="#1b2646", transform=ax.transAxes))
        ax.text(0.06, 0.62, name, color="#9fb0d0", fontsize=11, transform=ax.transAxes)
        ax.text(0.06, 0.12, f"{v:,.0f}", color=INK, fontsize=20, fontweight="bold", transform=ax.transAxes)
    m = monthly(df)["revenue"]
    ax = fig.add_axes([0.05, 0.43, 0.55, 0.29]); style(ax, "Monthly revenue")
    ax.plot(m.index, m.values, color=BLUE, lw=3, marker="o"); ax.fill_between(m.index, m.values, color=BLUE, alpha=0.15)
    ax.yaxis.set_major_formatter(MILLIONS); ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    ax.annotate("Nov sale", (m.idxmax(), m.max()), color=ORANGE, xytext=(-60, -4), textcoords="offset points", fontweight="bold")
    c = df.groupby("category")["revenue"].sum().sort_values()
    ax = fig.add_axes([0.68, 0.43, 0.27, 0.29]); style(ax, "Revenue by category")
    ax.barh(c.index, c.values, color=ORANGE); ax.xaxis.set_major_formatter(MILLIONS)
    r = df.groupby("region")["revenue"].sum().sort_values(ascending=False)
    ax = fig.add_axes([0.05, 0.07, 0.40, 0.25]); style(ax, "Revenue by region")
    ax.bar(r.index, r.values, color=GREEN); ax.yaxis.set_major_formatter(MILLIONS)
    pt = df.pivot_table(index="category", columns="region", values="revenue", aggfunc="sum")
    ax = fig.add_axes([0.55, 0.07, 0.40, 0.25]); style(ax, "Category x region")
    ax.imshow(pt.values, cmap="Blues", aspect="auto"); ax.set_xticks(range(len(pt.columns)), pt.columns); ax.set_yticks(range(len(pt.index)), pt.index)
    fig.savefig(path, dpi=110, facecolor=fig.get_facecolor()); plt.close(fig)
    return path

if __name__ == "__main__":
    df = clean(make_data())
    print(kpis(df))
    build_dashboard(df)
