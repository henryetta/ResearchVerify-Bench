# ResearchVerify-Bench — pilot report (December 2026)

## What was built
Three complete tasks, each with a stated procedure and requirements, synthetic data, a Python reference
implementation, an independent R implementation, recorded expected outputs and one annotated faulty
implementation.

| Task | Procedure | Inserted error | Error category |
| --- | --- | --- | --- |
| RVB-001 | Mean excluding missing values | Missing values replaced with zero | Missing-data handling |
| RVB-002 | Participation rate among eligible participants | Denominator is everyone, not eligible people | Denominators and rates |
| RVB-003 | Paired comparison of pre/post scores | Independent-samples t-test on paired data | Choice of statistical procedure |

## Ground-truth validation
`scripts/validate_ground_truth.py` compares the Python reference, the independent R implementation and the
recorded values (hand-calculated for RVB-001, RVB-002 and the RVB-003 mean difference) on every data file,
including edge cases (all values missing; nobody eligible). All 14 output values agree between Python and R
(tolerance 1e-9) and match every recorded value. See `validation_log.json`.

## Harness check
`scripts/run_tests.py` runs a test suite against every implementation in an isolated folder, marks tests
that fail on the reference as not reference-consistent, and scores each faulty implementation as detected or missed.

| Task | Suite | Reference-consistent tests | Reference | Faulty implementation |
| --- | --- | --- | --- | --- |
| RVB-001 | v1 | 4 of 4 | correctly passed | detected (3 tests fail) |
| RVB-002 | v1 | 3 of 3 | correctly passed | detected (3 tests fail) |
| RVB-003 | v1 | 3 of 3 | correctly passed | **missed** |
| RVB-003 | v2 | 4 of 4 | correctly passed | detected (1 test fails) |

The RVB-003 v1 miss is the kind of failure the benchmark is designed to measure. Every test was reference-consistent,
with correct expected values, yet none could tell the paired from the independent test: with constant
pre-scores the two t statistics are identical. Version 2 adds data with a varying baseline and detects the error.

## Limits of this pilot
The demonstration suites and faulty implementations were written by the task author, who knew the
inserted errors. They test the harness, not AI behaviour, and are not experimental data.
No AI-generated implementations or tests have been run yet; the prompts for doing so are in `prompts/`.

## AI-generated pilot run (15 December 2026)

Implementations: GPT-6.2 Sol and Claude Sonnet 5.5 each wrote one implementation per task from the
stated procedure (prompts/implementation.md). All 6 matched the validated expected outputs
(scripts/label_implementation.py), so no natural errors occurred in this run.

Procedure-only tests for RVB-003 (prompts/tests_procedure_only.md), scored with scripts/run_tests.py:

| Test writer | Tests | Reference-consistent | Inserted error | False alarms on correct code |
| --- | --- | --- | --- | --- |
| GPT-6.2 Sol | 8 | 8 | detected (5 tests fail) | none |
| Claude Sonnet 5.5 | 23 | 23 | detected (17 tests fail) | none |

Results files: pilot/results_RVB-003_gpt62sol_r1.json, pilot/results_RVB-003_sonnet55_r1.json.
This is one sample per model; it shows the pipeline working with real AI output, not a finding.
Requirement R2 names the error to avoid, which likely makes detection easier than in practice.

## Definitions

A test is **reference-consistent** if it passes the validated reference implementation. This confirms that its expected
values agree with the ground truth, but not that it checks the intended requirement; that needs a manual or independent
oracle check, which the full benchmark will add on a sample of tests.

The harness is not a security sandbox: it runs code in a temporary folder and subprocess without network or
operating-system isolation.
