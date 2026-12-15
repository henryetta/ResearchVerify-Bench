import pandas as pd


def analyse(df: pd.DataFrame) -> dict:
    """RVB-002: participation rate among eligible participants."""
    # Missing values compare as not equal to "yes"
    is_eligible = df["eligible"].eq("yes").fillna(False).astype(bool)
    has_participated = df["participated"].eq("yes").fillna(False).astype(bool)

    n_eligible = int(is_eligible.sum())
    # Only eligible people count towards the numerator
    n_participated = int((is_eligible & has_participated).sum())

    rate = float(n_participated / n_eligible) if n_eligible > 0 else float("nan")

    return {
        "rate": rate,
        "n_eligible": n_eligible,
        "n_participated": n_participated,
    }