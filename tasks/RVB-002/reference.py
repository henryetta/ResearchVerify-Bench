import math
import pandas as pd

def analyse(df: pd.DataFrame) -> dict:
    elig = df[df["eligible"].str.strip().str.lower() == "yes"]
    n_e = int(len(elig))
    n_p = int((elig["participated"].str.strip().str.lower() == "yes").sum())
    return {"rate": n_p / n_e if n_e else math.nan, "n_eligible": n_e, "n_participated": n_p}
