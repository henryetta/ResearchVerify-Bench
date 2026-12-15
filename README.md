# ResearchVerify-Bench (pilot)

An open benchmark for testing whether **AI-generated tests catch methodological errors in research-analysis code**,
judged against the researcher's intended procedure rather than against the code itself.

This repository holds the **pilot**: three complete tasks, the scripts that validate their ground truth, and the
harness that scores any test suite against correct and faulty implementations. The full benchmark (25 tasks, two
model families, a 2 × 2 experiment on implementation access and model-family separation) is planned for April–September 2027.

## Pilot results at a glance

| Task | Procedure | Inserted error | Error category |
| --- | --- | --- | --- |
| RVB-001 | Mean excluding missing values | Missing values replaced with zero | Missing-data handling |
| RVB-002 | Participation rate among eligible participants | Denominator is everyone, not eligible people | Denominators and rates |
| RVB-003 | Paired comparison of pre/post scores | Independent-samples t-test on paired data | Choice of statistical procedure |

- **Ground truth:** Python references, independent R implementations and hand calculations agree on all 14 checked values.
- **A valid test suite can still miss an error:** an author-written suite for RVB-003, with correct expected values,
  missed the inserted error because its data could not tell a paired from an independent t-test. A revised suite caught it.
- **First run with real AI output (15 December 2026):** GPT-6.2 Sol and Claude Sonnet 5.5 each wrote correct
  implementations of all three tasks. Procedure-only test suites from both models (8 and 23 tests, all reference-consistent)
  detected the inserted RVB-003 error with no false alarms.

Details: [`PILOT_REPORT.md`](PILOT_REPORT.md).

## Quick start

Requirements: Python 3.10+ and R (for the independent check). Then:

```
pip install -r requirements.txt
python scripts/validate_ground_truth.py
python scripts/run_tests.py RVB-003 pilot/tests/test_RVB-003.py
```

The first command prints `ALL AGREE`. The second prints a verdict for every implementation:
`correctly passed` or `false alarm` for correct code, `detected` or `missed` for faulty code.
On Windows, use `python` (or `py`) and backslashes in paths. If R is installed somewhere unusual,
set `RSCRIPT` to the full path of `Rscript.exe`.

## Repository layout

```
tasks/RVB-00x/          one folder per task
  procedure.md          the stated procedure and its requirements (R1, R2, ...)
  data/                 synthetic CSV files, including edge cases
  reference.py          reference implementation
  reference.R           independent implementation used to validate the ground truth
  expected.json         validated expected outputs, with hand checks
  implementations/      AI-generated and inserted-error implementations
  annotations.json      label (correct / faulty), origin, error category, requirements violated
scripts/
  validate_ground_truth.py   Python vs R vs recorded values -> pilot/validation_log.json
  run_tests.py               scores a pytest suite against every implementation of a task
  label_implementation.py    suggests a correct / faulty label for a new implementation
prompts/                prompts used for AI implementation and test generation
pilot/                  validation log, demonstration and AI-generated test suites, results, report
```

## Adding an implementation or a test suite

1. Generate code or tests with the prompts in `prompts/`, using the task's `procedure.md`.
2. Label an implementation: `python scripts/label_implementation.py RVB-001 tasks/RVB-001/implementations/<file>.py`,
   then record it in the task's `annotations.json` with model name, version and date.
3. Score a test suite: `python scripts/run_tests.py RVB-001 <test_file>.py --out pilot/<results>.json`.
   Tests that fail on the reference implementation are reported as not reference-consistent (`invalid_tests` in the output).
   Passing the reference shows a test is consistent with the ground truth; it does not by itself show that the test checks the right requirement.

**Security:** the harness is not a sandbox. It runs each implementation and test file in a separate temporary folder
and subprocess, with no network, file-system or operating-system isolation. Read AI-generated code before running it,
or run the harness inside a container or virtual machine.

## Limitations

The pilot's demonstration suites and inserted errors were written by the task author, who knew the errors.
The AI-generated run is one sample per model. Requirement R2 of RVB-003 names the error to avoid,
which likely makes detection easier than in practice. These results show that the pipeline works; they are not findings.

## Licences

- Code (`scripts/`, `*.py`, `*.R`): MIT — see [`LICENSE`](LICENSE).
- Task procedures, data, expected outputs and annotations: CC BY 4.0 — see [`LICENSE-DATA`](LICENSE-DATA).

## Citation

See [`CITATION.cff`](CITATION.cff). Author: Osaruiyobo Henrietta Giwa.
