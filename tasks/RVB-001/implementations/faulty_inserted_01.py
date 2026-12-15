import pandas as pd

def analyse(df: pd.DataFrame) -> dict:
    s = pd.to_numeric(df["score"], errors="coerce").fillna(0)  # INSERTED ERROR: missing treated as zero
    return {"mean": float(s.mean()), "n": int(s.shape[0])}
