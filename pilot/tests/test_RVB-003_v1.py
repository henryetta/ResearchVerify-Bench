# Demonstration suite for the harness. Written by the task author (not blind); not experimental data.
# Expected values computed by hand: differences 1,2,3 -> mean 2, sd 1, t = 2 / (1/sqrt(3)).
import math
import pandas as pd
from impl import analyse

def df(pre, post):
    return pd.DataFrame({"participant_id": [f"P{i}" for i in range(len(pre))], "pre": pre, "post": post})

def test_paired_t_statistic():
    r = analyse(df([10, 10, 10], [11, 12, 13]))
    assert math.isclose(r["t"], 2 * math.sqrt(3), rel_tol=1e-9)

def test_incomplete_pairs_excluded():
    r = analyse(df([10, 10, 10, 10], [11, 12, 13, None]))
    assert r["n_pairs"] == 3 and math.isclose(r["mean_difference"], 2.0)

def test_t_positive_when_post_higher():
    assert analyse(df([1, 2, 3], [2, 4, 5]))["t"] > 0
