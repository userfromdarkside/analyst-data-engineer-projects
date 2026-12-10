"""Customer churn analysis on the IBM Telco sample dataset.

Answers three questions:
    1. Who churns?            churn rate by segment, with significance tests
    2. What drives churn?     logistic regression, reported as odds ratios
    3. Who should we call?    risk scores and how much churn the top-risk groups capture

Usage:
    bash scripts/download_data.sh
    python churn_analysis.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parent
OUT, CHARTS = ROOT / "outputs", ROOT / "charts"
BLUE, SOFT, INK, MUTED, GRID = "#257de0", "#9dc8f7", "#191919", "#666666", "#e6e6e6"
SEED = 42


# ---------------------------------------------------------------- 1. load and clean
def load() -> pd.DataFrame:
    df = pd.read_csv(ROOT / "data" / "raw" / "Telco-Customer-Churn.csv")
    assert df["customerID"].is_unique, "duplicate customers"

    # TotalCharges is blank for customers in their first month (tenure 0); they have not been billed yet
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
    blanks = df["TotalCharges"].isna()
    assert (df.loc[blanks, "tenure"] == 0).all(), "unexpected blank TotalCharges"
    df["TotalCharges"] = df["TotalCharges"].fillna(0.0)

    df["churned"] = (df["Churn"] == "Yes").astype(int)
    df["SeniorCitizen"] = df["SeniorCitizen"].map({0: "No", 1: "Yes"})
    df["tenure_band"] = pd.cut(df["tenure"], [-1, 12, 24, 48, 72],
                               labels=["0-12 months", "13-24 months", "25-48 months", "49-72 months"])
    print(f"{len(df):,} customers, {blanks.sum()} with blank TotalCharges (all tenure 0), "
          f"overall churn {df['churned'].mean():.1%}")
    return df


# ---------------------------------------------------------------- 2. who churns
SEGMENTS = ["Contract", "tenure_band", "InternetService", "PaymentMethod", "TechSupport",
            "OnlineSecurity", "PaperlessBilling", "SeniorCitizen", "Partner", "gender"]


def churn_by_segment(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for col in SEGMENTS:
        table = pd.crosstab(df[col], df["churned"])
        chi2, p, _, _ = chi2_contingency(table)
        cramers_v = np.sqrt(chi2 / (len(df) * (min(table.shape) - 1)))
        for level, g in df.groupby(col, observed=True):
            rows.append({"feature": col, "segment": level, "customers": len(g),
                         "pct_of_customers": round(100 * len(g) / len(df), 1),
                         "churn_rate_pct": round(100 * g["churned"].mean(), 1),
                         "monthly_revenue_lost": round(g.loc[g["churned"] == 1, "MonthlyCharges"].sum(), 0),
                         "chi2_p_value": p, "cramers_v": round(cramers_v, 3)})
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "churn_by_segment.csv", index=False)
    return out


# ---------------------------------------------------------------- 3. what drives churn
NUMERIC = ["tenure", "MonthlyCharges"]
CATEGORICAL = ["Contract", "InternetService", "PaymentMethod", "PaperlessBilling", "TechSupport",
               "OnlineSecurity", "OnlineBackup", "DeviceProtection", "StreamingTV", "StreamingMovies",
               "MultipleLines", "SeniorCitizen", "Partner", "Dependents", "gender"]
# PhoneService is left out: it is fully determined by MultipleLines ("No phone service").
# TotalCharges is left out: it is close to tenure x MonthlyCharges.


def fit_model(df: pd.DataFrame):
    X, y = df[NUMERIC + CATEGORICAL], df["churned"]
    model = Pipeline([
        ("prep", ColumnTransformer([
            ("num", StandardScaler(), NUMERIC),
            ("cat", OneHotEncoder(drop="first", handle_unknown="ignore"), CATEGORICAL)])),
        ("logit", LogisticRegression(max_iter=2000)),
    ])
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    auc_folds = cross_val_score(model, X, y, cv=cv, scoring="roc_auc")
    # out-of-fold scores: every customer is scored by a model that never saw them
    scores = cross_val_predict(model, X, y, cv=cv, method="predict_proba")[:, 1]
    print(f"5-fold ROC AUC: {auc_folds.mean():.3f} (folds {auc_folds.min():.3f}-{auc_folds.max():.3f}); "
          f"out-of-fold AUC {roc_auc_score(y, scores):.3f}")

    model.fit(X, y)
    names = model.named_steps["prep"].get_feature_names_out()
    coefs = model.named_steps["logit"].coef_[0]
    odds = (pd.DataFrame({"term": names, "coefficient": coefs, "odds_ratio": np.exp(coefs)})
            .assign(term=lambda d: d["term"].str.replace("num__", "").str.replace("cat__", ""))
            .sort_values("odds_ratio", ascending=False).round(3))
    odds.to_csv(OUT / "odds_ratios.csv", index=False)
    return scores, odds, auc_folds


# ---------------------------------------------------------------- 4. who should we call
def gains_table(df: pd.DataFrame, scores: np.ndarray) -> pd.DataFrame:
    d = df.assign(score=scores).sort_values("score", ascending=False).reset_index(drop=True)
    d["decile"] = (np.arange(len(d)) * 10 // len(d)) + 1
    g = d.groupby("decile").agg(customers=("churned", "size"), churners=("churned", "sum"),
                                avg_score=("score", "mean"),
                                monthly_revenue_at_risk=("MonthlyCharges", lambda s: s[d.loc[s.index, "churned"] == 1].sum()))
    g["churn_rate_pct"] = 100 * g["churners"] / g["customers"]
    g["cum_pct_of_churners"] = 100 * g["churners"].cumsum() / g["churners"].sum()
    g["cum_pct_of_revenue_at_risk"] = 100 * g["monthly_revenue_at_risk"].cumsum() / g["monthly_revenue_at_risk"].sum()
    g["lift"] = g["churn_rate_pct"] / (100 * d["churned"].mean())
    g = g.round(2).reset_index()
    g.to_csv(OUT / "gains_by_risk_decile.csv", index=False)
    return g


# ---------------------------------------------------------------- charts
def style(ax, title):
    ax.set_title(title, loc="left", fontsize=12, color=INK, pad=12)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=MUTED, length=0, labelsize=9)
    ax.set_axisbelow(True)


def chart_segments(seg: pd.DataFrame, overall: float):
    picks = seg[seg["feature"].isin(["Contract", "tenure_band", "InternetService", "PaymentMethod"])].copy()
    picks["segment"] = picks["segment"].astype(str).where(picks["feature"] != "InternetService",
                                                          picks["segment"].astype(str).replace({"No": "None"}))
    picks["label"] = picks["segment"].astype(str) + "  (" + picks["feature"].map(
        {"Contract": "contract", "tenure_band": "tenure", "InternetService": "internet", "PaymentMethod": "payment"}) + ")"
    picks = picks.sort_values("churn_rate_pct")
    fig, ax = plt.subplots(figsize=(9, 6))
    bars = ax.barh(picks["label"], picks["churn_rate_pct"], color=BLUE, height=0.6)
    for bar, rate, n in zip(bars, picks["churn_rate_pct"], picks["customers"]):
        ax.text(bar.get_width() + 0.6, bar.get_y() + bar.get_height() / 2, f"{rate:.1f}%  (n={n:,})",
                va="center", fontsize=8.5, color=INK, zorder=4,
                bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
    ax.axvline(overall, color=MUTED, linewidth=1, linestyle="--", zorder=1)
    ax.text(overall + 0.5, -0.9, f"all customers {overall:.1f}%", fontsize=8.5, color=MUTED)
    ax.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax.set_xlim(0, picks["churn_rate_pct"].max() * 1.25)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    style(ax, "Churn rate by customer segment")
    fig.tight_layout()
    fig.savefig(CHARTS / "churn_by_segment.png", dpi=160)
    plt.close(fig)


def chart_gains(g: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(7.5, 4.4))
    x = [0] + (g["decile"] * 10).tolist()
    ax.plot(x, [0] + g["cum_pct_of_churners"].tolist(), color=BLUE, linewidth=2, marker="o", markersize=5,
            label="Customers ranked by risk score")
    ax.plot([0, 100], [0, 100], color=MUTED, linewidth=1, linestyle="--", label="Customers picked at random")
    for d in (2, 3):
        y = g.loc[g["decile"] == d, "cum_pct_of_churners"].iloc[0]
        ax.annotate(f"top {d * 10}% of customers:\n{y:.0f}% of churners", (d * 10, y), textcoords="offset points",
                    xytext=(12, -22), fontsize=8.5, color=INK)
    ax.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax.set_xlabel("Share of customers contacted, highest risk first", color=MUTED, fontsize=9)
    ax.set_ylabel("Share of churners reached", color=MUTED, fontsize=9)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.legend(frameon=False, fontsize=8.5, loc="lower right")
    style(ax, "Share of churners reached by contacting the highest-risk customers first")
    fig.tight_layout()
    fig.savefig(CHARTS / "gains_curve.png", dpi=160)
    plt.close(fig)


def chart_odds(odds: pd.DataFrame):
    # "No internet service" / "No phone service" levels repeat information already in
    # InternetService and are left off the chart (they stay in outputs/odds_ratios.csv)
    shown = odds[~odds["term"].str.contains("No internet service|No phone service")].copy()
    shown["term"] = (shown["term"].str.replace("_", ": ", regex=False)
                     .replace({"tenure": "Tenure (per +1 SD, about 25 months)",
                               "MonthlyCharges": "Monthly charges (per +1 SD)"}))
    top = pd.concat([shown.head(6), shown.tail(6)]).iloc[::-1]
    fig, ax = plt.subplots(figsize=(8.5, 5))
    ax.hlines(top["term"], 1, top["odds_ratio"], color=SOFT, linewidth=2)
    ax.scatter(top["odds_ratio"], top["term"], color=BLUE, s=45, zorder=3)
    for term, ratio in zip(top["term"], top["odds_ratio"]):
        ax.text(ratio * (1.06 if ratio >= 1 else 0.94), term, f"{ratio:.2f}", va="center",
                ha="left" if ratio >= 1 else "right", fontsize=8.5, color=INK)
    ax.axvline(1, color=MUTED, linewidth=1)
    ax.set_xscale("log")
    ax.xaxis.set_major_formatter(mtick.FormatStrFormatter("%.1f"))
    ax.xaxis.set_minor_formatter(mtick.NullFormatter())
    ax.set_xticks([0.25, 0.5, 1, 2, 4])
    ax.set_xlim(0.17, 4)
    ax.set_xlabel("Odds ratio (log scale). Above 1 raises the odds of churn, below 1 lowers them.", color=MUTED, fontsize=9)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    style(ax, "Strongest drivers of churn, holding other factors constant")
    fig.tight_layout()
    fig.savefig(CHARTS / "odds_ratios.png", dpi=160)
    plt.close(fig)


def main():
    OUT.mkdir(exist_ok=True)
    CHARTS.mkdir(exist_ok=True)
    df = load()
    overall = 100 * df["churned"].mean()
    lost = df.loc[df["churned"] == 1, "MonthlyCharges"].sum()
    print(f"monthly revenue from churned customers: ${lost:,.0f} of ${df['MonthlyCharges'].sum():,.0f} "
          f"({lost / df['MonthlyCharges'].sum():.1%})")
    print(f"avg monthly charge: churned ${df.loc[df.churned == 1, 'MonthlyCharges'].mean():.2f}, "
          f"stayed ${df.loc[df.churned == 0, 'MonthlyCharges'].mean():.2f}")

    seg = churn_by_segment(df)
    print(seg.drop(columns="chi2_p_value").to_string(index=False))
    print(seg.groupby("feature")[["chi2_p_value", "cramers_v"]].first().sort_values("cramers_v", ascending=False))

    combo = df[(df["Contract"] == "Month-to-month") & (df["tenure"] <= 12)]
    print(f"month-to-month AND first year: {len(combo):,} customers ({len(combo) / len(df):.1%}), "
          f"churn {combo['churned'].mean():.1%}, {combo['churned'].sum() / df['churned'].sum():.1%} of all churners")

    scores, odds, _ = fit_model(df)
    print(odds.to_string(index=False))
    gains = gains_table(df, scores)
    print(gains.to_string(index=False))

    chart_segments(seg, overall)
    chart_odds(odds)
    chart_gains(gains)


if __name__ == "__main__":
    main()
