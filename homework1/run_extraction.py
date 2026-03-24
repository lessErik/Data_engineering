import os
import subprocess
import sys

scripts = [
    "extraction/scripts/extract_gameDevelopers_webScrap_xml.py",
    "extraction/scripts/extract_gameStatistics_fileDown_csv.py",
    "extraction/scripts/extract_playerActivity_api_json.py"
]

print("\n--- Start of extraction ---")

for script in scripts:
    vysledok = subprocess.run([sys.executable, script])

    if vysledok.returncode != 0:
        print(f"!!! Error: script {script} failed")
        sys.exit(1)

print("--- Extraction completed successfully ---\n")