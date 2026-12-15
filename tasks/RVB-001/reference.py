import math
import pandas as pd

def analyse(df: pd.DataFrame) -> dict:
    s = pd.to_numeric(df["score"], errors="coerce").dropna()
    n = int(s.shape[0])
    return {"mean": float(s.mean()) if n else math.nan, "n": n}
