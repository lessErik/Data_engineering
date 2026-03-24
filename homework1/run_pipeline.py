import subprocess
import sys

pipeline = ["run_extraction.py", "run_transformation.py", "run_loading.py"]

for stage in pipeline:
    res = subprocess.run([sys.executable, stage])
    if res.returncode != 0:
        sys.exit(1)