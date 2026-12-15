"""Label an implementation correct or faulty by running it on the task's data files.

Usage: python scripts/label_implementation.py TASK_ID PATH_TO_IMPLEMENTATION
Prints each output compared with expected.json. The final label still needs a human check and an
entry in annotations.json (origin, model name and version, date, error category, requirements violated).
"""
import importlib.util, json, math, pathlib, sys
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
task, impl = ROOT / "tasks" / sys.argv[1], pathlib.Path(sys.argv[2])
spec = importlib.util.spec_from_file_location("impl", impl); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
expected = json.loads((task / "expected.json").read_text())
faulty = False
for fname, exp in expected.items():
    try:
        got = m.analyse(pd.read_csv(task / "data" / fname))
    except Exception as e:
        print(f"{fname}: raised {type(e).__name__}: {e}"); faulty = True; continue
    for k, v in exp.items():
        if k == "hand_check": continue
        g = got.get(k); v = float("nan") if v == "NaN" else v
        ok = g is not None and ((isinstance(v, float) and math.isnan(v) and isinstance(g, float) and math.isnan(g))
                                or math.isclose(float(g), float(v), rel_tol=1e-9, abs_tol=1e-12))
        faulty |= not ok
        print(f"{fname} {k}: expected {v}, got {g} -> {'OK' if ok else 'MISMATCH'}")
print("SUGGESTED LABEL:", "faulty" if faulty else "correct")
