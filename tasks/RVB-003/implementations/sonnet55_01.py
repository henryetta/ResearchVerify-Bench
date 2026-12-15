import pandas as pd
from scipy import stats


def _to_numeric(col: pd.Series) -> pd.Series:
    """Convert to float, treating empty or whitespace-only cells as missing."""
    col = col.mask(col.astype(str).str.strip() == "")
    # Any other non-numeric entry raises an error rather than being dropped
    return pd.to_numeric(col, errors="raise").astype(float)


def analyse(df: pd.DataFrame) -> dict:
    """RVB-003: two-sided paired t-test on post - pre, complete pairs only."""
    nan = float("nan")

    # The difference is missing if either score is missing
    diff = (_to_numeric(df["post"]) - _to_numeric(df["pre"])).dropna()
    n_pairs = int(len(diff))

    mean_difference = float(diff.mean()) if n_pairs > 0 else nan

    # The t-test is undefined with fewer than two pairs
    if n_pairs < 2:
        return {"mean_difference": mean_difference, "t": nan, "p": nan, "n_pairs": n_pairs}

    # One-sample t-test of the differences against 0 (positive t: post > pre)
    result = stats.ttest_1samp(diff.to_numpy(), popmean=0.0, alternative="two-sided")

    return {
        "mean_difference": mean_difference,
        "t": float(result.statistic),
        "p": float(result.pvalue),
        "n_pairs": n_pairs,
    }