import pandas as pd

def analyse(df: pd.DataFrame) -> dict:
    eligible = df.loc[df["eligible"] == "yes"]
    n_eligible = int(len(eligible))
    n_participated = int((eligible["participated"] == "yes").sum())
    rate = n_participated / n_eligible if n_eligible > 0 else float("nan")

    return {
        "rate": rate,
        "n_eligible": n_eligible,
        "n_participated": n_participated
    }