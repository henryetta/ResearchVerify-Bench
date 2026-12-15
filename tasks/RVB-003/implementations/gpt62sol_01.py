import pandas as pd
from scipy.stats import ttest_1samp

def analyse(df: pd.DataFrame) -> dict:
    pairs = df[["pre", "post"]].replace("", float("nan")).dropna()
    differences = pairs["post"].astype(float) - pairs["pre"].astype(float)
    n_pairs = int(len(differences))

    mean_difference = float(differences.mean()) if n_pairs > 0 else float("nan")

    if n_pairs >= 2:
        result = ttest_1samp(differences, popmean=0, alternative="two-sided")
        t = float(result.statistic)
        p = float(result.pvalue)
    else:
        t = float("nan")
        p = float("nan")

    return {
        "mean_difference": mean_difference,
        "t": t,
        "p": p,
        "n_pairs": n_pairs
    }