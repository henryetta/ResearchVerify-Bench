"""Run a generated test suite against every implementation of a task and score it.

Usage: python scripts/run_tests.py TASK_ID TEST_FILE [--out results.json]

Each implementation is copied to a separate temporary folder as impl.py and run in a subprocess;
the test file imports `from impl import analyse`. This is NOT a security sandbox: there is no network
or operating-system isolation, so read AI-generated code first or run this inside a container or VM.

Tests that fail on the reference implementation are listed in `invalid_tests`; the rest are
reference-consistent (their expected values agree with the ground truth, which does not by itself
show they check the intended requirement). A faulty implementation is 'detected' if at least one
reference-consistent test fails on it.
"""
import argparse, json, os, pathlib, shutil, subprocess, sys, tempfile, xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent

def run_suite(impl_path, test_file, timeout=60):
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        shutil.copy(impl_path, tmp / "impl.py"); shutil.copy(test_file, tmp / "test_suite.py")
        xml = tmp / "r.xml"
        subprocess.run([sys.executable, "-I", "-m", "pytest", "-q", "-p", "no:cacheprovider",
                        f"--junitxml={xml}", "test_suite.py"], cwd=tmp, capture_output=True,
                       text=True, timeout=timeout,
                       env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")})
        out = {}
        for tc in ET.parse(xml).getroot().iter("testcase"):
            out[tc.get("name")] = "fail" if (tc.find("failure") is not None or tc.find("error") is not None) else "pass"
        return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("task"); ap.add_argument("test_file"); ap.add_argument("--out")
    a = ap.parse_args()
    task = ROOT / "tasks" / a.task
    ann = json.loads((task / "annotations.json").read_text())["implementations"]
    results = {rel: run_suite(task / rel, a.test_file) for rel in ann}
    ref = results["reference.py"]
    valid = [t for t, s in ref.items() if s == "pass"]
    summary = {"task": a.task, "test_file": str(a.test_file), "n_tests": len(ref),
               "valid_tests": len(valid), "invalid_tests": [t for t in ref if t not in valid], "implementations": {}}
    for rel, res in results.items():
        failing_valid = [t for t in valid if res.get(t) == "fail"]
        label = ann[rel]["label"]
        summary["implementations"][rel] = {"label": label, "failing_valid_tests": failing_valid,
            "verdict": ("detected" if failing_valid else "missed") if label == "faulty"
                       else ("false alarm" if failing_valid else "correctly passed")}
    text = json.dumps(summary, indent=1); print(text)
    if a.out: pathlib.Path(a.out).write_text(text)

if __name__ == "__main__":
    main()
