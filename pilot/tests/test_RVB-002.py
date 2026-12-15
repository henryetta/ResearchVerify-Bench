# Demonstration suite for the harness. Written by the task author (not blind); not experimental data.
import math
import pandas as pd
from impl import analyse

def df(rows):
    return pd.DataFrame(rows, columns=["eligible", "participated"]).assign(participant_id=lambda d: [f"P{i}" for i in range(len(d))])

def test_denominator_is_eligible_only():
    r = analyse(df([("yes", "yes"), ("yes", "no"), ("no", "no"), ("no", "no")]))
    assert r["rate"] == 0.5 and r["n_eligible"] == 2

def test_ineligible_participants_not_counted():
    r = analyse(df([("yes", "yes"), ("no", "yes")]))
    assert r["n_participated"] == 1 and r["rate"] == 1.0

def test_nobody_eligible():
    r = analyse(df([("no", "yes")]))
    assert math.isnan(r["rate"]) and r["n_eligible"] == 0 and r["n_participated"] == 0
