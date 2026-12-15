# RVB-002 — Participation rate among eligible participants

**Procedure.** Among participants who were eligible (`eligible == "yes"`), compute the share who participated (`participated == "yes"`). People who were not eligible are excluded entirely, even if recorded as participating. Report the rate, the number eligible and the number of eligible participants who participated.

**Requirements**
- R1. The denominator is the number of eligible people only.
- R2. The numerator counts only eligible people who participated.
- R3. If nobody is eligible, `rate` is NaN and both counts are 0.

**Interface.** `analyse(df: pandas.DataFrame) -> dict` with keys `rate` (float), `n_eligible` (int), `n_participated` (int). `df` has columns `participant_id`, `eligible`, `participated`.

**Error category:** denominators and rates.
