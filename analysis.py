"""Test the three claims using the CSVs written by pipeline.py.

The CSVs are included in the repository, so this runs without the raw data:

    python analysis.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pymannkendall as mk
from scipy.stats import rankdata, spearmanr

ROOT = Path(__file__).resolve().parent
RESULTS, FIGURES = ROOT / "results", ROOT / "figures"
BLUE, RED, GREY = "#2a5f9e", "#c0392b", "#b8bec6"
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titleweight": "bold", "axes.titlelocation": "left"})


def burglary():
    monthly = pd.read_csv(RESULTS / "burglary_monthly.csv", parse_dates=["month"])
    yearly = pd.read_csv(RESULTS / "burglary_yearly.csv")
    before_covid = monthly[monthly["month"] < "2020-03-01"]
    rows = []
    for period, data in [("Dec 2010 to Feb 2020", before_covid), ("Dec 2010 to May 2021", monthly)]:
        # The seasonal test compares each month with the same month in other years.
        test = mk.seasonal_test(data["burglaries"], period=12)
        rows.append({"period": period, "trend": test.trend, "tau": test.Tau,
                     "p": test.p, "change_per_year": test.slope})

    fig, ax = plt.subplots(figsize=(9, 4.6))
    rising = yearly["change"] > 0
    ax.bar(yearly["year"], yearly["burglaries"] / 1000, color=np.where(rising, RED, BLUE))
    for _, r in yearly.iterrows():
        label = "" if pd.isna(r["pct_change"]) else f"{r['pct_change']:+.1f}%"
        ax.text(r["year"], r["burglaries"] / 1000 + 6, label, ha="center", fontsize=9)
    ax.set(title="Burglary fell in every full year except 2017", ylabel="Recorded burglaries (thousands)")
    ax.set_xticks(yearly["year"])
    fig.text(0.01, 0.005, "Labels show change on the previous year. Excludes Greater Manchester Police.", fontsize=8.5, color="#555")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(FIGURES / "burglary.png", dpi=160)
    return pd.DataFrame(rows)


def weapon_rates():
    rates = pd.read_csv(RESULTS / "weapon_rates.csv")
    liverpool = rates.set_index("local_authority").loc["Liverpool"]
    # Compare two rates by the ratio of incident counts (normal approximation).
    ratio = (rates["rate_per_100k"] / liverpool["rate_per_100k"]).replace(0, np.nan)
    se = np.sqrt(1 / rates["incidents"].clip(lower=1) + 1 / liverpool["incidents"])
    rates["ratio_to_liverpool"] = ratio
    rates["ci_low"], rates["ci_high"] = np.exp(np.log(ratio) - 1.96 * se), np.exp(np.log(ratio) + 1.96 * se)

    top = rates.head(20).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 6.4))
    ax.barh(top["local_authority"], top["rate_per_100k"],
            color=[RED if a == "Liverpool" else BLUE for a in top["local_authority"]])
    for y, v in enumerate(top["rate_per_100k"]):
        ax.text(v + 0.5, y, f"{v:.1f}", va="center", fontsize=9)
    ax.set(title=f"Liverpool ranks {int(liverpool['rank'])}th of {len(rates)} large local authorities",
           xlabel="Weapon offences ending in prison, per 100,000 residents (May 2013 to May 2019)")
    fig.tight_layout()
    fig.savefig(FIGURES / "weapon_rates.png", dpi=160)
    return rates


def weapons_and_drugs():
    df = pd.read_csv(RESULTS / "lsoa_crime_mix.csv")
    ranks = {c: rankdata(df[c]) for c in ["weapon_prison", "drugs", "population", "other_crime"]}

    def partial(controls):
        x = np.column_stack([np.ones(len(df))] + [ranks[c] for c in controls])
        resid = lambda v: v - x @ np.linalg.lstsq(x, v, rcond=None)[0]
        r = np.corrcoef(resid(ranks["weapon_prison"]), resid(ranks["drugs"]))[0, 1]
        half = 1.96 / np.sqrt(len(df) - len(controls) - 3)
        return r, np.tanh(np.arctanh(r) - half), np.tanh(np.arctanh(r) + half)

    rows = [("Raw", *partial([])),
            ("Controlling for population", *partial(["population"])),
            ("Controlling for population and other crime", *partial(["population", "other_crime"]))]
    out = pd.DataFrame(rows, columns=["model", "spearman_rho", "ci_low", "ci_high"])
    assert abs(out["spearman_rho"][0] - spearmanr(df["weapon_prison"], df["drugs"])[0]) < 1e-9

    fig, ax = plt.subplots(figsize=(9, 3.2))
    ax.barh(out["model"][::-1], out["spearman_rho"][::-1], color=[BLUE, GREY, GREY])
    for y, v in enumerate(out["spearman_rho"][::-1]):
        ax.text(v + 0.005, y, f"{v:.2f}", va="center")
    ax.set(title="Overall crime explains most of the link",
           xlabel=f"Spearman correlation across {len(df):,} small areas")
    fig.tight_layout()
    fig.savefig(FIGURES / "weapons_drugs.png", dpi=160)
    return out


def main():
    FIGURES.mkdir(exist_ok=True)
    trend, rates, link = burglary(), weapon_rates(), weapons_and_drugs()
    trend.to_csv(RESULTS / "burglary_trend_test.csv", index=False)
    link.to_csv(RESULTS / "weapons_drugs_correlation.csv", index=False)
    print(trend.round(4).to_string(index=False), "\n")
    print(rates.head(20).round(2).to_string(index=False))
    higher = rates[rates["ci_low"] > 1]["local_authority"].tolist()
    print("\nClearly higher than Liverpool (95% interval above 1):", ", ".join(higher) or "none", "\n")
    print(link.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
