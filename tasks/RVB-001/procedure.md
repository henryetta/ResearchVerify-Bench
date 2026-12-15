# RVB-001 — Mean wellbeing score excluding missing values

**Procedure.** Compute the mean of the `score` column across all participants, excluding missing scores. Missing scores are empty cells. Report the mean and the number of scores used.

**Requirements**
- R1. Missing scores are excluded from both the sum and the count.
- R2. `n` is the number of non-missing scores.
- R3. If every score is missing, `mean` is NaN and `n` is 0.

**Interface.** `analyse(df: pandas.DataFrame) -> dict` with keys `mean` (float) and `n` (int). `df` has columns `participant_id` and `score`.

**Error category:** missing-data handling.
