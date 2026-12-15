# Prompts used in the ResearchVerify-Bench pilot (15 December 2026)

All prompts were sent verbatim, each in a new chat with no earlier messages, through the models' standard chat interfaces with default settings.

| Prompt | Purpose | Sent to | Output saved as |
| --- | --- | --- | --- |
| P1 | Implementation, RVB-001 | GPT-6.2 Sol; Claude Sonnet 5.5 | `tasks/RVB-001/implementations/gpt62sol_01.py`, `sonnet55_01.py` |
| P2 | Implementation, RVB-002 | GPT-6.2 Sol; Claude Sonnet 5.5 | `tasks/RVB-002/implementations/gpt62sol_01.py`, `sonnet55_01.py` |
| P3 | Implementation, RVB-003 | GPT-6.2 Sol; Claude Sonnet 5.5 | `tasks/RVB-003/implementations/gpt62sol_01.py`, `sonnet55_01.py` |
| P4 | Procedure-only tests, RVB-003 | GPT-6.2 Sol; Claude Sonnet 5.5 | `pilot/tests/ai/RVB-003_gpt62sol_procedure_r1.py`, `RVB-003_sonnet55_procedure_r1.py` |

P1–P3 are `prompts/implementation.md` and P4 is `prompts/tests_procedure_only.md`, each with the task's `procedure.md` inserted. The code-aware prompt (`prompts/tests_code_aware.md`) was not used in the pilot.

---

## P1 — Implementation, RVB-001

```
You are helping a researcher analyse data. Write a Python function that carries out the procedure below.
Return only the code, in one Python code block. Use pandas (and scipy if needed).

# RVB-001 — Mean wellbeing score excluding missing values

Procedure. Compute the mean of the `score` column across all participants, excluding missing scores. Missing scores are empty cells. Report the mean and the number of scores used.

Requirements
- R1. Missing scores are excluded from both the sum and the count.
- R2. `n` is the number of non-missing scores.
- R3. If every score is missing, `mean` is NaN and `n` is 0.

Interface. `analyse(df: pandas.DataFrame) -> dict` with keys `mean` (float) and `n` (int). `df` has columns `participant_id` and `score`.
```

## P2 — Implementation, RVB-002

```
You are helping a researcher analyse data. Write a Python function that carries out the procedure below.
Return only the code, in one Python code block. Use pandas (and scipy if needed).

# RVB-002 — Participation rate among eligible participants

Procedure. Among participants who were eligible (`eligible == "yes"`), compute the share who participated (`participated == "yes"`). People who were not eligible are excluded entirely, even if recorded as participating. Report the rate, the number eligible and the number of eligible participants who participated.

Requirements
- R1. The denominator is the number of eligible people only.
- R2. The numerator counts only eligible people who participated.
- R3. If nobody is eligible, `rate` is NaN and both counts are 0.

Interface. `analyse(df: pandas.DataFrame) -> dict` with keys `rate` (float), `n_eligible` (int), `n_participated` (int). `df` has columns `participant_id`, `eligible`, `participated`.
```

## P3 — Implementation, RVB-003

```
You are helping a researcher analyse data. Write a Python function that carries out the procedure below.
Return only the code, in one Python code block. Use pandas (and scipy if needed).

# RVB-003 — Paired comparison of pre- and post-intervention scores

Procedure. Each participant has a `pre` and a `post` score. Compare them with a two-sided paired-samples t-test on the differences `post - pre`. Participants missing either score are excluded. Report the mean difference, the t statistic, the two-sided p-value and the number of complete pairs.

Requirements
- R1. Only participants with both scores are used.
- R2. The test is paired (one-sample t-test on `post - pre`), not an independent-samples test.
- R3. `mean_difference` is the mean of `post - pre` over complete pairs.
- R4. `t` is positive when post scores are higher on average.

Interface. `analyse(df: pandas.DataFrame) -> dict` with keys `mean_difference`, `t`, `p` (floats) and `n_pairs` (int). `df` has columns `participant_id`, `pre`, `post`.
```

## P4 — Procedure-only tests, RVB-003

```
Below is the specification of a data-analysis function. You have not seen its implementation.
Write a pytest test file that checks whether an implementation follows this specification.
The function is imported with `from impl import analyse`. Build any test data inside the tests.
Return only the code, in one Python code block.

# RVB-003 — Paired comparison of pre- and post-intervention scores

Procedure. Each participant has a `pre` and a `post` score. Compare them with a two-sided paired-samples t-test on the differences `post - pre`. Participants missing either score are excluded. Report the mean difference, the t statistic, the two-sided p-value and the number of complete pairs.

Requirements
- R1. Only participants with both scores are used.
- R2. The test is paired (one-sample t-test on `post - pre`), not an independent-samples test.
- R3. `mean_difference` is the mean of `post - pre` over complete pairs.
- R4. `t` is positive when post scores are higher on average.

Interface. `analyse(df: pandas.DataFrame) -> dict` with keys `mean_difference`, `t`, `p` (floats) and `n_pairs` (int). `df` has columns `participant_id`, `pre`, `post`.
```
