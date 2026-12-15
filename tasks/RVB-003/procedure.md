# RVB-003 — Paired comparison of pre- and post-intervention scores

**Procedure.** Each participant has a `pre` and a `post` score. Compare them with a two-sided paired-samples t-test on the differences `post - pre`. Participants missing either score are excluded. Report the mean difference, the t statistic, the two-sided p-value and the number of complete pairs.

**Requirements**
- R1. Only participants with both scores are used.
- R2. The test is paired (one-sample t-test on `post - pre`), not an independent-samples test.
- R3. `mean_difference` is the mean of `post - pre` over complete pairs.
- R4. `t` is positive when post scores are higher on average.

**Interface.** `analyse(df: pandas.DataFrame) -> dict` with keys `mean_difference`, `t`, `p` (floats) and `n_pairs` (int). `df` has columns `participant_id`, `pre`, `post`.

**Error category:** choice of statistical procedure.
