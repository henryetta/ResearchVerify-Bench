import pandas as pd

def analyse(df: pd.DataFrame) -> dict:
    scores = df["score"].replace("", float("nan")).dropna()
    n = int(scores.count())
    mean = float(scores.mean()) if n > 0 else float("nan")

    return {"mean": mean, "n": n}