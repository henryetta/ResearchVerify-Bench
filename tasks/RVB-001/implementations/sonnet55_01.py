import pandas as pd


def analyse(df: pd.DataFrame) -> dict:
    """RVB-001: mean wellbeing score, excluding missing values."""
    scores = df["score"]

    # Treat empty or whitespace-only cells as missing (e.g. if read in as text)
    scores = scores.mask(scores.astype(str).str.strip() == "")

    # Drop missing scores; any other non-numeric entry raises an error
    # rather than being silently counted as missing
    valid = pd.to_numeric(scores.dropna(), errors="raise").astype(float)

    n = int(len(valid))
    mean = float(valid.mean()) if n > 0 else float("nan")

    return {"mean": mean, "n": n}