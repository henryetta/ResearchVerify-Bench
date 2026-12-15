"""Validate each task's expected outputs: Python reference vs independent R implementation vs recorded values.

Usage: python scripts/validate_ground_truth.py   (writes pilot/validation_log.json)
"""
import glob, importlib.util, json, math, os, pathlib, shutil, subprocess, sys
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOL = 1e-9

def load_py(path):
    spec = importlib.util.spec_from_file_location("ref", path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def find_rscript():
    """Rscript on PATH, else the newest standard Windows install, else the RSCRIPT environment variable."""
    if os.environ.get("RSCRIPT"):
        return os.environ["RSCRIPT"]
    found = shutil.which("Rscript")
    if found:
        return found
    hits = sorted(glob.glob(r"C:\Program Files\R\R-*\bin\Rscript.exe"))
    if hits:
        return hits[-1]
    sys.exit("Rscript not found. Install R from https://cran.r-project.org, or set RSCRIPT to the full path of Rscript.exe.")

RSCRIPT = find_rscript()

def run_r(task_dir, csv):
    code = (f'source("{(task_dir / "reference.R").as_posix()}"); r <- analyse("{pathlib.Path(csv).as_posix()}"); '
            'for (k in names(r)) cat(k, "=", sprintf("%.17g", as.numeric(r[[k]])), "\\n", sep="")')
    out = subprocess.run([RSCRIPT, "-e", code], capture_output=True, text=True, check=True).stdout
    return {k: float(v) for k, v in (line.split("=", 1) for line in out.strip().splitlines())}

def same(a, b):
    a, b = float(a), float(b)
    return (math.isnan(a) and math.isnan(b)) or abs(a - b) <= TOL * max(1.0, abs(a))

log = {"tolerance": TOL, "tasks": {}}
ok_all = True
for task_dir in sorted((ROOT / "tasks").iterdir()):
    expected = json.loads((task_dir / "expected.json").read_text())
    ref = load_py(task_dir / "reference.py")
    tlog = {}
    for fname, exp in expected.items():
        csv = task_dir / "data" / fname
        py = ref.analyse(pd.read_csv(csv))
        r = run_r(task_dir, csv)
        checks = {}
        for k, v in py.items():
            agree_r = same(v, r[k])
            rec = exp.get(k)
            agree_rec = None if rec is None else same(v, float("nan") if rec == "NaN" else rec)
            checks[k] = {"python": v if not (isinstance(v, float) and math.isnan(v)) else "NaN",
                         "R": r[k] if not math.isnan(r[k]) else "NaN",
                         "python_equals_R": agree_r, "matches_recorded": agree_rec}
            ok_all &= agree_r and agree_rec is not False
            if rec is None and agree_r:  # fill values that were left for validation
                exp[k] = v
        tlog[fname] = {"hand_check": exp.get("hand_check"), "checks": checks}
    (task_dir / "expected.json").write_text(json.dumps(expected, indent=1))
    log["tasks"][task_dir.name] = tlog
log["all_agree"] = ok_all
(ROOT / "pilot" / "validation_log.json").write_text(json.dumps(log, indent=1))
print("ALL AGREE" if ok_all else "DISAGREEMENT FOUND"); sys.exit(0 if ok_all else 1)
