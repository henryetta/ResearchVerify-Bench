# Demonstration suite for the harness, version 2. Written by the task author (not blind); not experimental data.
# Version 1 (test_RVB-003_v1.py) missed the inserted error: with constant pre-scores the paired and
# independent t statistics coincide, so its key test could not discriminate. Version 2 adds correlated data.
import math
import pandas as pd
from impl import analyse

def df(pre, post):
    return pd.DataFrame({"participant_id": [f"P{i}" for i in range(len(pre))], "pre": pre, "post": post})

def test_paired_t_statistic():
    r = analyse(df([10, 10, 10], [11, 12, 13]))
    assert math.isclose(r["t"], 2 * math.sqrt(3), rel_tol=1e-9)

def test_paired_t_with_varying_baseline():
    # differences 1, 2, 1 -> mean 4/3, sd sqrt(1/3), se 1/3, t = 4 exactly
    r = analyse(df([10, 12, 14], [11, 14, 15]))
    assert math.isclose(r["t"], 4.0, rel_tol=1e-9)

def test_incomplete_pairs_excluded():
    r = analyse(df([10, 10, 10, 10], [11, 12, 13, None]))
    assert r["n_pairs"] == 3 and math.isclose(r["mean_difference"], 2.0)

def test_t_positive_when_post_higher():
    assert analyse(df([1, 2, 3], [2, 4, 5]))["t"] > 0
