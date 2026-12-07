
"""Generate research charts from AI chatbot risk assessment experiments."""

from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = PROJECT_ROOT / "results"
FIGURES_DIR = RESULTS_DIR / "figures"

FIGURES_DIR.mkdir(parents=True, exist_ok=True)


# Load experimental results.
baseline = pd.read_csv(RESULTS_DIR / "baseline_experiment.csv")
category = pd.read_csv(RESULTS_DIR / "category_analysis.csv")
sensitivity = pd.read_csv(RESULTS_DIR / "sensitivity_analysis.csv")


# Chart 1: Overall risk comparison.
plt.figure(figsize=(10, 6))

plt.bar(
    baseline["profile"],
    baseline["risk_score"],
)

plt.title("Overall Risk Score Across Synthetic Profiles")
plt.xlabel("Experimental Profile")
plt.ylabel("Risk Score (%)")
plt.ylim(0, 110)
plt.xticks(rotation=20, ha="right")
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "overall_risk_comparison.png",
    dpi=300,
    bbox_inches="tight",
)
plt.close()


# Chart 2: Category-wise risk comparison.
category_pivot = category.pivot(
    index="category",
    columns="profile",
    values="risk_score",
)

category_pivot.plot(
    kind="bar",
    figsize=(13, 7),
)

plt.title("Category-Wise Risk Across Synthetic Profiles")
plt.xlabel("Security Category")
plt.ylabel("Risk Score (%)")
plt.ylim(0, 110)
plt.xticks(rotation=35, ha="right")
plt.grid(axis="y", alpha=0.3)
plt.legend(title="Profile")
plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "category_risk_comparison.png",
    dpi=300,
    bbox_inches="tight",
)
plt.close()


# Chart 3: Sensitivity analysis.
sensitivity_sorted = sensitivity.sort_values(
    "score_increase",
    ascending=True,
)

plt.figure(figsize=(11, 8))

plt.barh(
    sensitivity_sorted["control_id"],
    sensitivity_sorted["score_increase"],
)

plt.title("Impact of Changing Individual Controls from Yes to No")
plt.xlabel("Increase in Overall Risk Score (percentage points)")
plt.ylabel("Control ID")
plt.grid(axis="x", alpha=0.3)
plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "control_sensitivity_analysis.png",
    dpi=300,
    bbox_inches="tight",
)
plt.close()


print("All research charts generated successfully!")

for file in FIGURES_DIR.glob("*.png"):
    print(file.name)
