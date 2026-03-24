import os
import subprocess
import sys

scripts = [
    "transformation/scripts/transform_location.py",
    "transformation/scripts/transform_developers.py",
    "transformation/scripts/transform_genres.py",
    "transformation/scripts/fact_games.py"
]

print("\n--- Start of transformation ---")

for script in scripts:
    vysledok = subprocess.run([sys.executable, script])

    if vysledok.returncode != 0:
        print(f"!!! Error: transformation {script} failed")
        sys.exit(1)

print("--- Transformation completed successfully ---\n")