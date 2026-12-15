import math
import numbers

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from impl import analyse

NAN = float("nan")


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------

def make_df(pre, post, ids=None, index=None):
    if ids is None:
        ids = list(range(1, len(pre) + 1))
    return pd.DataFrame(
        {
            "participant_id": ids,
            "pre": np.asarray(pre, dtype=float),
            "post": np.asarray(post, dtype=float),
        },
        index=index,
    )


def expected(pre, post):
    """Reference result, computed from the definition of the paired t-test."""
    pre = np.asarray(pre, dtype=float)
    post = np.asarray(post, dtype=float)
    keep = ~(np.isnan(pre) | np.isnan(post))
    d = post[keep] - pre[keep]
    n = len(d)
    mean = d.mean()
    t = mean / (d.std(ddof=1) / math.sqrt(n))
    p = 2 * stats.t.sf(abs(t), df=n - 1)
    return {"mean_difference": mean, "t": t, "p": p, "n_pairs": n}


def assert_matches(result, exp):
    assert result["n_pairs"] == exp["n_pairs"]
    assert result["mean_difference"] == pytest.approx(
        exp["mean_difference"], rel=1e-6, abs=1e-9
    )
    assert result["t"] == pytest.approx(exp["t"], rel=1e-6, abs=1e-9)
    assert result["p"] == pytest.approx(exp["p"], rel=1e-6, abs=1e-12)


PRE = [10.0, 14.0, 9.0, 20.0, 16.0, 11.0, 25.0, 18.0]
POST = [13.0, 15.0, 13.0, 22.0, 15.0, 16.0, 28.0, 20.0]


# --------------------------------------------------------------------------
# Interface
# --------------------------------------------------------------------------

def test_returns_dict_with_required_keys():
    result = analyse(make_df(PRE, POST))
    assert isinstance(result, dict)
    assert {"mean_difference", "t", "p", "n_pairs"} <= set(result)


def test_value_types():
    result = analyse(make_df(PRE, POST))
    for key in ("mean_difference", "t", "p"):
        assert isinstance(result[key], (float, np.floating)), key
    assert isinstance(result["n_pairs"], numbers.Integral)
    assert not isinstance(result["n_pairs"], bool)


# --------------------------------------------------------------------------
# Known values
# --------------------------------------------------------------------------

def test_hand_calculated_example():
    # Differences 1, 2, 3: mean 2, sd 1, t = 2 * sqrt(3), df = 2.
    # With df = 2 the two-sided p-value is 1 - |t| / sqrt(2 + t^2).
    result = analyse(make_df([10, 20, 30], [11, 22, 33]))
    t = 2 * math.sqrt(3)
    assert result["n_pairs"] == 3
    assert result["mean_difference"] == pytest.approx(2.0)
    assert result["t"] == pytest.approx(t)
    assert result["p"] == pytest.approx(1 - t / math.sqrt(2 + t**2))


def test_complete_data_matches_reference():
    assert_matches(analyse(make_df(PRE, POST)), expected(PRE, POST))


def test_larger_sample_matches_scipy_paired_test():
    rng = np.random.default_rng(20240501)
    pre = rng.normal(50, 10, 40)
    post = pre + rng.normal(1.5, 5, 40)
    result = analyse(make_df(pre, post))
    ref = stats.ttest_rel(post, pre)
    assert result["n_pairs"] == 40
    assert result["mean_difference"] == pytest.approx(np.mean(post - pre))
    assert result["t"] == pytest.approx(ref.statistic)
    assert result["p"] == pytest.approx(ref.pvalue)


# --------------------------------------------------------------------------
# R1: only complete pairs are used
# --------------------------------------------------------------------------

@pytest.mark.parametrize(
    "extra_pre, extra_post",
    [
        ([NAN], [500.0]),
        ([500.0], [NAN]),
        ([NAN], [NAN]),
        ([NAN, 500.0, NAN], [-300.0, NAN, NAN]),
    ],
    ids=["missing_pre", "missing_post", "missing_both", "mixed"],
)
def test_incomplete_participants_do_not_affect_result(extra_pre, extra_post):
    result = analyse(make_df(PRE + extra_pre, POST + extra_post))
    assert_matches(result, expected(PRE, POST))


def test_equal_missing_counts_do_not_misalign_pairs():
    # Dropping missing values from each column separately would leave two
    # columns of equal length whose rows belong to different participants.
    pre = [NAN, 10.0, 14.0, 9.0, 20.0, 16.0, 11.0]
    post = [99.0, 13.0, 15.0, 13.0, 22.0, 15.0, NAN]
    result = analyse(make_df(pre, post))
    assert result["n_pairs"] == 5
    assert_matches(result, expected(pre, post))


def test_mean_difference_uses_complete_pairs_only():
    # Complete-pair differences are 1, 2, 3. The difference between the
    # column means over all available scores is very different.
    pre = [10.0, 20.0, 30.0, 1000.0, NAN]
    post = [11.0, 22.0, 33.0, NAN, -1000.0]
    result = analyse(make_df(pre, post))
    assert result["n_pairs"] == 3
    assert result["mean_difference"] == pytest.approx(2.0)


def test_zero_scores_are_not_treated_as_missing():
    pre = [0.0, 5.0, 3.0, 0.0, 7.0]
    post = [2.0, 0.0, 6.0, 0.0, 11.0]
    result = analyse(make_df(pre, post))
    assert result["n_pairs"] == 5
    assert_matches(result, expected(pre, post))


def test_participants_with_no_change_are_kept():
    pre = [5.0, 6.0, 7.0, 8.0, 9.0]
    post = [5.0, 6.0, 9.0, 11.0, 10.0]
    result = analyse(make_df(pre, post))
    assert result["n_pairs"] == 5
    assert_matches(result, expected(pre, post))


def test_extreme_complete_pair_is_kept():
    pre = PRE + [12.0]
    post = POST + [150.0]
    result = analyse(make_df(pre, post))
    assert result["n_pairs"] == len(PRE) + 1
    assert_matches(result, expected(pre, post))


# --------------------------------------------------------------------------
# R2: the test is paired
# --------------------------------------------------------------------------

def test_paired_not_independent():
    # Large between-participant spread with small, consistent changes:
    # the paired test is clearly significant, the independent test is not.
    pre = [10.0, 30.0, 50.0, 70.0, 90.0, 110.0]
    post = [12.0, 33.0, 52.0, 73.0, 91.0, 113.0]
    assert stats.ttest_ind(post, pre).pvalue > 0.5

    result = analyse(make_df(pre, post))
    assert result["p"] < 0.01
    assert_matches(result, expected(pre, post))


def test_result_depends_only_on_differences():
    diffs = np.array([1.0, -2.0, 4.0, 3.0, 0.5, 2.0])
    base_a = np.zeros(6)
    base_b = np.array([100.0, 3.0, 57.0, -20.0, 8.0, 41.0])
    a = analyse(make_df(base_a, base_a + diffs))
    b = analyse(make_df(base_b, base_b + diffs))
    assert_matches(a, b)


# --------------------------------------------------------------------------
# R3 and R4: direction, and the two-sided p-value
# --------------------------------------------------------------------------

def test_positive_when_post_is_higher():
    result = analyse(make_df(PRE, POST))
    assert np.mean(POST) > np.mean(PRE)
    assert result["mean_difference"] > 0
    assert result["t"] > 0


def test_negative_when_post_is_lower():
    result = analyse(make_df(POST, PRE))
    assert result["mean_difference"] < 0
    assert result["t"] < 0
    assert_matches(result, expected(POST, PRE))


def test_swapping_pre_and_post_flips_sign_and_keeps_p():
    forward = analyse(make_df(PRE, POST))
    backward = analyse(make_df(POST, PRE))
    assert backward["mean_difference"] == pytest.approx(-forward["mean_difference"])
    assert backward["t"] == pytest.approx(-forward["t"])
    assert backward["p"] == pytest.approx(forward["p"])
    assert backward["n_pairs"] == forward["n_pairs"]


def test_zero_mean_difference_gives_t_zero_and_p_one():
    # Differences -2, -1, 1, 2. A one-sided test would give p = 0.5.
    result = analyse(make_df([10, 10, 10, 10], [8, 9, 11, 12]))
    assert result["mean_difference"] == pytest.approx(0.0, abs=1e-12)
    assert result["t"] == pytest.approx(0.0, abs=1e-12)
    assert result["p"] == pytest.approx(1.0)


# --------------------------------------------------------------------------
# Robustness to the layout of the input
# --------------------------------------------------------------------------

def test_row_order_does_not_matter():
    pre = PRE + [NAN, 40.0]
    post = POST + [31.0, NAN]
    df = make_df(pre, post)
    shuffled = df.sample(frac=1, random_state=3)
    assert_matches(analyse(shuffled), expected(pre, post))


def test_string_ids_and_non_default_index():
    pre = [10.0, NAN, 14.0, 9.0, 20.0]
    post = [13.0, 12.0, 15.0, 13.0, 22.0]
    df = make_df(
        pre,
        post,
        ids=["P07", "P02", "P11", "P01", "P05"],
        index=[42, 7, 19, 3, 88],
    )
    assert_matches(analyse(df), expected(pre, post))


def test_integer_scores():
    df = pd.DataFrame(
        {
            "participant_id": [1, 2, 3, 4],
            "pre": [10, 12, 9, 15],
            "post": [12, 13, 14, 15],
        }
    )
    assert_matches(analyse(df), expected([10, 12, 9, 15], [12, 13, 14, 15]))