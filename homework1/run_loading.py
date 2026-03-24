import os
import subprocess
import sys

scripts = [
    "loading/bulk_all.py"
]

print("\n--- Start of database loading ---")

for script in scripts:
    vysledok = subprocess.run([sys.executable, script])

    if vysledok.returncode != 0:
        print(f"!!! Error: loading script {script} failed")
        sys.exit(1)

print("--- Database loading completed successfully ---\n")