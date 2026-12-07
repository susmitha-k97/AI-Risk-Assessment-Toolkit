
"""Reproducible synthetic experiments for AI chatbot risk assessment."""

import sys
from pathlib import Path

import pandas as pd

# Make the project root importable.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.risk_engine import (
    checklist_frame,
    assess,
    category_summary,
)


def build_profiles(controls):
    """Create deterministic synthetic response profiles."""

    count = len(controls)

    mixed = [
        "Yes" if i % 3 == 0
        else "Partially" if i % 3 == 1
        else "No"
        for i in range(count)
    ]

    mixed_with_na = mixed.copy()

    for i in range(4, count, 5):
        mixed_with_na[i] = "Not applicable"

    return {
        "strong_controls": ["Yes"] * count,
        "mixed_controls": mixed,
        "weak_controls": ["No"] * count,
        "partial_controls": ["Partially"] * count,
        "mixed_with_na": mixed_with_na,
    }


def main():
    # Load the authoritative checklist.
    controls = checklist_frame().to_dict(orient="records")

    if not controls:
        raise ValueError("No checklist controls were loaded.")

    profiles = build_profiles(controls)

    baseline_rows = []
    category_rows = []

    # Evaluate each synthetic profile.
    for profile_name, values in profiles.items():

        responses = [
            {**control, "response": value}
            for control, value in zip(controls, values)
        ]

        result = assess(responses)

        baseline_rows.append({
            "profile": profile_name,
            **result,
        })

        # Evaluate risk separately for each category.
        category_results = category_summary(responses)

        for record in category_results.to_dict(orient="records"):
            category_rows.append({
                "profile": profile_name,
                **record,
            })

    baseline_df = pd.DataFrame(baseline_rows)
    category_df = pd.DataFrame(category_rows)

    # Sensitivity analysis:
    # Start with all controls marked Yes, then change one control
    # at a time to No and observe the score difference.
    all_yes = [
        {**control, "response": "Yes"}
        for control in controls
    ]

    baseline_score = assess(all_yes)["risk_score"]

    sensitivity_rows = []

    for index, control in enumerate(controls):

        modified_responses = all_yes.copy()

        modified_responses[index] = {
            **control,
            "response": "No",
        }

        modified_score = assess(modified_responses)["risk_score"]

        sensitivity_rows.append({
            "control_id": control["control_id"],
            "category": control["category"],
            "baseline_score": baseline_score,
            "modified_score": modified_score,
            "score_increase": round(
                modified_score - baseline_score, 1
            ),
        })

    sensitivity_df = pd.DataFrame(sensitivity_rows)

    # Save all experimental outputs in the project results folder.
    results_dir = PROJECT_ROOT / "results"
    results_dir.mkdir(exist_ok=True)

    baseline_df.to_csv(
        results_dir / "baseline_experiment.csv",
        index=False,
    )

    category_df.to_csv(
        results_dir / "category_analysis.csv",
        index=False,
    )

    sensitivity_df.to_csv(
        results_dir / "sensitivity_analysis.csv",
        index=False,
    )

    print("\n=== BASELINE AND PROFILE EXPERIMENT ===")
    print(baseline_df.to_string(index=False))

    print("\n=== CATEGORY-WISE RISK ANALYSIS ===")
    print(category_df.to_string(index=False))

    print("\n=== SENSITIVITY ANALYSIS ===")
    print(sensitivity_df.to_string(index=False))

    print("\nExperiment completed successfully.")
    print(f"Results saved in: {results_dir}")


if __name__ == "__main__":
    main()
