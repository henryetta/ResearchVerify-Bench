import pandas as pd

def analyse(df: pd.DataFrame) -> dict:
    elig = df["eligible"].str.lower() == "yes"
    part = df["participated"].str.lower() == "yes"
    n_p = int((elig & part).sum())
    return {"rate": n_p / len(df),  # INSERTED ERROR: denominator is everyone, not eligible people
            "n_eligible": int(elig.sum()), "n_participated": n_p}
