"""Runs every SQL file in sql/ against DuckDB, saves each result to results/,
and draws the charts used in the README.

Usage:
    bash scripts/download_data.sh
    python run_analysis.py
"""
from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick

ROOT = Path(__file__).resolve().parent
SQL_DIR, RESULTS, CHARTS = ROOT / "sql", ROOT / "results", ROOT / "charts"

BLUE, RED, INK, MUTED, GRID = "#257de0", "#dc3c3d", "#191919", "#666666", "#e6e6e6"


def run_queries():
    con = duckdb.connect()
    con.execute((SQL_DIR / "00_load.sql").read_text())
    frames = {}
    for path in sorted(SQL_DIR.glob("*.sql")):
        if path.name.startswith("00_"):
            continue
        df = con.execute(path.read_text()).fetchdf()
        df.to_csv(RESULTS / f"{path.stem}.csv", index=False)
        frames[path.stem] = df
        print(f"\n=== {path.name} ({len(df)} rows) ===")
        print(df.head(25).to_string(index=False))
    return frames


def style(ax, title):
    ax.set_title(title, loc="left", fontsize=12, color=INK, pad=12)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=MUTED, length=0, labelsize=9)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def chart_monthly_revenue(df):
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.plot(df["order_month"], df["revenue"] / 1e6, color=BLUE, linewidth=2)
    peak = df.loc[df["revenue"].idxmax()]
    ax.scatter([peak["order_month"]], [peak["revenue"] / 1e6], color=BLUE, s=36, zorder=3)
    ax.annotate(f"{peak['order_month']:%b %Y}: R${peak['revenue'] / 1e6:.2f}M",
                (peak["order_month"], peak["revenue"] / 1e6),
                textcoords="offset points", xytext=(8, 6), fontsize=9, color=INK)
    ax.yaxis.set_major_formatter(mtick.FormatStrFormatter("R$%.1fM"))
    ax.set_ylim(bottom=0)
    style(ax, "Monthly revenue from delivered orders, Jan 2017 - Aug 2018")
    fig.tight_layout()
    fig.savefig(CHARTS / "monthly_revenue.png", dpi=160)
    plt.close(fig)


def chart_delivery_reviews(df):
    labels = [b.split(". ", 1)[1] for b in df["delivery_bucket"]]
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    bars = ax.bar(labels, df["avg_review_score"], color=BLUE, width=0.55)
    for bar, score, share in zip(bars, df["avg_review_score"], df["pct_of_orders"]):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.08,
                f"{score:.2f}\n({share:.1f}% of orders)", ha="center", fontsize=9, color=INK)
    ax.set_ylim(0, 5.6)
    ax.set_ylabel("Average review score (1-5)", color=MUTED, fontsize=9)
    style(ax, "Average review score by delivery outcome against the promised date")
    fig.tight_layout()
    fig.savefig(CHARTS / "delivery_vs_reviews.png", dpi=160)
    plt.close(fig)


def chart_category_pareto(df):
    top = df.head(15).iloc[::-1]
    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    bars = ax.barh(top["category"].str.replace("_", " "), top["revenue"] / 1e6, color=BLUE, height=0.6)
    for bar, cum in zip(bars, top["cumulative_pct"]):
        ax.text(bar.get_width() + 0.01, bar.get_y() + bar.get_height() / 2,
                f"cumulative {cum:.0f}%", va="center", fontsize=8, color=MUTED)
    ax.xaxis.set_major_formatter(mtick.FormatStrFormatter("R$%.1fM"))
    style(ax, "Top 15 categories by item revenue, with cumulative share of total")
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_xlim(right=top["revenue"].max() / 1e6 * 1.22)
    fig.tight_layout()
    fig.savefig(CHARTS / "category_pareto.png", dpi=160)
    plt.close(fig)


def chart_cohort_retention(df):
    later = df[df["months_since_first"] >= 1]
    avg = later.groupby("months_since_first")["retention_pct"].mean()
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    ax.plot(avg.index, avg.values, color=BLUE, linewidth=2, marker="o", markersize=6)
    for x, y in zip(avg.index, avg.values):
        ax.annotate(f"{y:.2f}%", (x, y), textcoords="offset points", xytext=(0, 8),
                    ha="center", fontsize=9, color=INK)
    ax.set_ylim(0, max(avg.values) * 1.6)
    ax.set_xlabel("Months after first purchase", color=MUTED, fontsize=9)
    ax.yaxis.set_major_formatter(mtick.FormatStrFormatter("%.1f%%"))
    style(ax, "Share of a cohort ordering again, by month after first purchase (cohort average)")
    fig.tight_layout()
    fig.savefig(CHARTS / "cohort_retention.png", dpi=160)
    plt.close(fig)


def chart_seller_concentration(df):
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    bars = ax.bar(df["decile"].astype(str), df["pct_of_revenue"], color=BLUE, width=0.6)
    for bar, pct in zip(bars, df["pct_of_revenue"]):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
                f"{pct:.1f}%", ha="center", fontsize=9, color=INK)
    ax.set_xlabel("Seller decile (1 = top 10% of sellers by revenue)", color=MUTED, fontsize=9)
    ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax.set_ylim(0, df["pct_of_revenue"].max() * 1.15)
    style(ax, "Share of item revenue by seller decile")
    fig.tight_layout()
    fig.savefig(CHARTS / "seller_concentration.png", dpi=160)
    plt.close(fig)


def main():
    RESULTS.mkdir(exist_ok=True)
    CHARTS.mkdir(exist_ok=True)
    frames = run_queries()
    chart_monthly_revenue(frames["02_monthly_revenue"])
    chart_cohort_retention(frames["03_cohort_retention"])
    chart_delivery_reviews(frames["06_delivery_vs_reviews"])
    chart_category_pareto(frames["07_category_pareto"])
    chart_seller_concentration(frames["09_seller_concentration"])
    print("\nResults written to results/, charts written to charts/")


if __name__ == "__main__":
    main()
