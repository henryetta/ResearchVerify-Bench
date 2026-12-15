# Demonstration suite for the harness. Written by the task author (not blind); not experimental data.
import math
import pandas as pd
from impl import analyse

def df(scores):
    return pd.DataFrame({"participant_id": [f"P{i}" for i in range(len(scores))], "score": scores})

def test_missing_excluded_from_mean():
    assert analyse(df([4, None, 6]))["mean"] == 5.0

def test_n_counts_non_missing_only():
    assert analyse(df([1, None, None, 3]))["n"] == 2

def test_no_missing():
    r = analyse(df([2, 4, 6])); assert r["mean"] == 4.0 and r["n"] == 3

def test_all_missing_gives_nan_and_zero():
    r = analyse(df([None, None])); assert math.isnan(r["mean"]) and r["n"] == 0
