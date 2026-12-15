import pandas as pd
from scipy import stats

def analyse(df: pd.DataFrame) -> dict:
    d = df[["pre", "post"]].apply(pd.to_numeric, errors="coerce").dropna()
    res = stats.ttest_rel(d["post"], d["pre"])
    return {"mean_difference": float((d["post"] - d["pre"]).mean()),
            "t": float(res.statistic), "p": float(res.pvalue), "n_pairs": int(len(d))}
