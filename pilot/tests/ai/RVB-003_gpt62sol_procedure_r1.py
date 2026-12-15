import numpy as np
import pandas as pd
import pytest
from scipy import stats

from impl import analyse


def test_complete_pairs_only():
    df = pd.DataFrame({
        "participant_id": [1, 2, 3, 4, 5, 6, 7],
        "pre": [10, 20, np.nan, 30, 40, 50, np.nan],
        "post": [12, 25, 100, np.nan, 41, 58, np.nan],
    })

    differences = np.array([2, 5, 1, 8], dtype=float)
    expected = stats.ttest_1samp(differences, popmean=0)

    result = analyse(df)

    assert result["n_pairs"] == 4
    assert result["mean_difference"] == pytest.approx(differences.mean())
    assert result["t"] == pytest.approx(expected.statistic)
    assert result["p"] == pytest.approx(expected.pvalue)


def test_paired_not_independent():
    df = pd.DataFrame({
        "participant_id": [1, 2, 3, 4, 5],
        "pre": [10, 100, 200, 300, 400],
        "post": [12, 103, 204, 305, 406],
    })

    differences = np.array([2, 3, 4, 5, 6], dtype=float)
    expected = stats.ttest_1samp(differences, popmean=0)

    result = analyse(df)

    assert result["n_pairs"] == 5
    assert result["mean_difference"] == pytest.approx(4.0)
    assert result["t"] == pytest.approx(expected.statistic)
    assert result["p"] == pytest.approx(expected.pvalue)


def test_mean_difference_post_minus_pre():
    df = pd.DataFrame({
        "participant_id": [1, 2, 3, 4, 5],
        "pre": [10, 20, 30, 40, 50],
        "post": [14, 18, 36, 40, 57],
    })

    # Differences: 4, -2, 6, 0, 7.
    result = analyse(df)

    assert result["n_pairs"] == 5
    assert result["mean_difference"] == pytest.approx(3.0)


def test_positive_t_when_post_scores_increase():
    df = pd.DataFrame({
        "participant_id": [1, 2, 3, 4],
        "pre": [10, 20, 30, 40],
        "post": [11, 23, 35, 47],
    })

    differences = np.array([1, 3, 5, 7], dtype=float)
    expected = stats.ttest_1samp(differences, popmean=0)

    result = analyse(df)

    assert result["mean_difference"] > 0
    assert result["t"] > 0
    assert result["t"] == pytest.approx(expected.statistic)
    assert result["p"] == pytest.approx(expected.pvalue)


def test_negative_t_when_post_scores_decrease():
    df = pd.DataFrame({
        "participant_id": [1, 2, 3, 4],
        "pre": [11, 23, 35, 47],
        "post": [10, 20, 30, 40],
    })

    differences = np.array([-1, -3, -5, -7], dtype=float)
    expected = stats.ttest_1samp(differences, popmean=0)

    result = analyse(df)

    assert result["mean_difference"] == pytest.approx(-4.0)
    assert result["t"] < 0
    assert result["t"] == pytest.approx(expected.statistic)
    assert result["p"] == pytest.approx(expected.pvalue)


def test_two_sided_p_value():
    df = pd.DataFrame({
        "participant_id": [1, 2, 3, 4, 5],
        "pre": [10, 20, 30, 40, 50],
        "post": [11, 22, 33, 44, 55],
    })

    differences = np.array([1, 2, 3, 4, 5], dtype=float)
    n = len(differences)

    expected_t = differences.mean() / (
        differences.std(ddof=1) / np.sqrt(n)
    )
    expected_p = 2 * stats.t.sf(abs(expected_t), df=n - 1)

    result = analyse(df)

    assert result["t"] == pytest.approx(expected_t)
    assert result["p"] == pytest.approx(expected_p)


def test_zero_mean_difference():
    df = pd.DataFrame({
        "participant_id": [1, 2, 3, 4, 5],
        "pre": [10, 20, 30, 40, 50],
        "post": [8, 19, 30, 41, 52],
    })

    result = analyse(df)

    assert result["n_pairs"] == 5
    assert result["mean_difference"] == pytest.approx(0.0)
    assert result["t"] == pytest.approx(0.0)
    assert result["p"] == pytest.approx(1.0)


def test_output_interface():
    df = pd.DataFrame({
        "participant_id": [1, 2, 3, 4],
        "pre": [10, 20, 30, 40],
        "post": [12, 23, 31, 45],
    })

    result = analyse(df)

    assert isinstance(result, dict)
    assert {"mean_difference", "t", "p", "n_pairs"} <= result.keys()

    for key in ("mean_difference", "t", "p"):
        assert isinstance(result[key], (float, np.floating))

    assert isinstance(result["n_pairs"], (int, np.integer))
    assert not isinstance(result["n_pairs"], (bool, np.bool_))
    assert result["n_pairs"] == 4
    assert 0.0 <= result["p"] <= 1.0