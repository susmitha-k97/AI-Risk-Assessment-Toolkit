
"""
Transparent checklist-based risk scoring for AI chatbot applications.

This is a lightweight screening aid, not a formal OWASP/NIST certification.
"""

from __future__ import annotations

from typing import Iterable
import pathlib

import pandas as pd


# Retained for compatibility with existing project code.
# The CSV file is the authoritative source used by checklist_frame().
CONTROLS = [
    ("GOV-01", "Governance", "Is an owner accountable for the chatbot's security and risk decisions?", "NIST AI RMF: GOVERN"),
    ("GOV-02", "Governance", "Is there a documented process to review and approve changes to the chatbot?", "NIST AI RMF: GOVERN"),
    ("MAP-01", "Context", "Are the chatbot's intended users, purpose, and limitations documented?", "NIST AI RMF: MAP"),
    ("MAP-02", "Context", "Have likely misuse cases and high-impact failure scenarios been identified?", "NIST AI RMF: MAP"),
    ("DATA-01", "Data Privacy", "Is personal or sensitive information minimized before it is sent to the model?", "Privacy / data governance"),
    ("DATA-02", "Data Privacy", "Are retention, deletion, and access rules defined for prompts and conversation logs?", "Privacy / data governance"),
    ("DATA-03", "Data Privacy", "Are secrets, credentials, and personal data prevented from appearing in logs?", "Privacy / data governance"),
    ("AUTH-01", "Access Control", "Are administrative and privileged functions protected by authentication?", "Application security"),
    ("AUTH-02", "Access Control", "Does the system enforce least-privilege access to tools, files, and connected services?", "LLM application security"),
    ("AUTH-03", "Access Control", "Are user sessions and sensitive actions protected against unauthorized access?", "Application security"),
    ("INP-01", "Input & Prompt Safety", "Are user inputs validated and constrained to the expected format?", "LLM application security"),
    ("INP-02", "Input & Prompt Safety", "Are prompt-injection risks considered when processing user text or retrieved documents?", "OWASP LLM application security"),
    ("INP-03", "Input & Prompt Safety", "Are untrusted instructions in retrieved content treated as data rather than trusted commands?", "OWASP LLM application security"),
    ("OUT-01", "Output Safety", "Are model outputs checked before being shown to users or passed to another system?", "LLM application security"),
    ("OUT-02", "Output Safety", "Are high-impact answers subject to human review or a safe fallback?", "NIST AI RMF: MANAGE"),
    ("TOOL-01", "Tool Security", "Are tool calls restricted to an allowlist of approved actions?", "LLM agent security"),
    ("TOOL-02", "Tool Security", "Do tools require confirmation before performing consequential or irreversible actions?", "LLM agent security"),
    ("MON-01", "Monitoring", "Are security-relevant events recorded without unnecessarily storing sensitive content?", "NIST AI RMF: MEASURE"),
    ("MON-02", "Monitoring", "Is there a process to review suspicious activity, incidents, and user reports?", "NIST AI RMF: MANAGE"),
    ("TEST-01", "Testing & Resilience", "Are security tests performed before release and after significant changes?", "Secure development lifecycle"),
    ("TEST-02", "Testing & Resilience", "Are backups, recovery steps, and incident response responsibilities documented?", "NIST AI RMF: MANAGE"),
]


OPTIONS = ["Yes", "Partially", "No", "Not applicable"]

WEIGHTS = {
    "Yes": 0,
    "Partially": 1,
    "No": 2,
}


def checklist_frame() -> pd.DataFrame:
    """Load and validate the checklist from the project CSV file."""

    project_root = pathlib.Path(__file__).resolve().parents[1]
    checklist_path = project_root / "data" / "control_checklist.csv"

    if not checklist_path.exists():
        raise FileNotFoundError(
            f"Checklist file not found: {checklist_path}"
        )

    df = pd.read_csv(checklist_path)

    required_columns = [
        "control_id",
        "category",
        "question",
        "framework_mapping",
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Checklist is missing required columns: {missing_columns}"
        )

    df = df[required_columns].copy()

    if df.empty:
        raise ValueError("The checklist CSV contains no controls.")

    # Remove accidental spaces around text values.
    for column in required_columns:
        df[column] = df[column].astype("string").str.strip()

    # Check for missing or blank values.
    invalid_values = df[required_columns].isna() | (
        df[required_columns].apply(
            lambda column: column == ""
        )
    )

    if invalid_values.any().any():
        problem_columns = invalid_values.any()
        columns = problem_columns[problem_columns].index.tolist()

        raise ValueError(
            f"Checklist contains blank values in: {columns}"
        )

    # Each control must have a unique identifier.
    duplicate_ids = df.loc[
        df["control_id"].duplicated(),
        "control_id"
    ].tolist()

    if duplicate_ids:
        raise ValueError(
            f"Duplicate control IDs found: {duplicate_ids}"
        )

    return df.reset_index(drop=True)


def _validated_responses(responses: Iterable[dict]) -> list[dict]:
    """Convert responses to a list and validate their answer values."""

    rows = list(responses)

    for index, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            raise TypeError(
                f"Response at position {index} must be a dictionary."
            )

        if "response" not in row:
            raise ValueError(
                f"Response at position {index} is missing the 'response' field."
            )

        if row["response"] not in OPTIONS:
            raise ValueError(
                f"Invalid response at position {index}: "
                f"{row['response']!r}. Allowed values: {OPTIONS}"
            )

    return rows


def assess(responses: Iterable[dict]) -> dict:
    """Calculate the overall checklist risk score and risk level."""

    rows = _validated_responses(responses)

    applicable = [
        row for row in rows
        if row["response"] in WEIGHTS
    ]

    if not applicable:
        raise ValueError(
            "Provide at least one applicable response "
            "(Yes, Partially, or No)."
        )

    risk_points = sum(
        WEIGHTS[row["response"]]
        for row in applicable
    )

    maximum_risk_points = 2 * len(applicable)

    risk_score = round(
        (risk_points / maximum_risk_points) * 100,
        1
    )

    if risk_score <= 33.3:
        risk_level = "Low"
    elif risk_score <= 66.7:
        risk_level = "Medium"
    else:
        risk_level = "High"

    return {
        "risk_score": risk_score,
        "risk_level": risk_level,
        "applicable_controls": len(applicable),
        "not_applicable_controls": len(rows) - len(applicable),
        "risk_points": risk_points,
        "maximum_risk_points": maximum_risk_points,
    }


def category_summary(responses: Iterable[dict]) -> pd.DataFrame:
    """Calculate risk scores separately for each checklist category."""

    rows = _validated_responses(responses)

    output_columns = [
        "category",
        "risk_score",
        "controls_assessed",
    ]

    if not rows:
        return pd.DataFrame(columns=output_columns)

    for index, row in enumerate(rows, start=1):
        if "category" not in row or not row["category"]:
            raise ValueError(
                f"Response at position {index} is missing its category."
            )

    df = pd.DataFrame(rows)

    df = df[df["response"].isin(WEIGHTS)].copy()

    if df.empty:
        return pd.DataFrame(columns=output_columns)

    df["risk_points"] = df["response"].map(WEIGHTS)

    summary = (
        df.groupby("category")
        .agg(
            risk_points=("risk_points", "sum"),
            controls_assessed=("response", "count"),
        )
        .reset_index()
    )

    summary["risk_score"] = (
        summary["risk_points"]
        / (2 * summary["controls_assessed"])
        * 100
    ).round(1)

    return (
        summary[output_columns]
        .sort_values("risk_score", ascending=False)
        .reset_index(drop=True)
    )


def recommendations(responses: Iterable[dict]) -> list[str]:
    """Generate improvement recommendations from checklist responses."""

    rows = _validated_responses(responses)
    recs = []

    for row in rows:
        response = row["response"]

        if response not in ("No", "Partially"):
            continue

        control_id = row.get("control_id", "Unknown control")
        category = row.get("category", "Uncategorized")
        question = row.get("question", "Review this security control.")

        if response == "No":
            recs.append(
                f"{control_id} ({category}): address this control first — "
                f"{question}"
            )

        elif response == "Partially":
            recs.append(
                f"{control_id} ({category}): document the gap and complete "
                f"the partial control — {question}"
            )

    if not recs:
        return [
            "No gaps were recorded in the applicable checklist. "
            "Validate responses independently and repeat the assessment periodically."
        ]

    return recs
