"""Validate the shipped report against the shipped evidence - no API key needed.

python examples/validate_offline.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from harvest_signal.evidence import load_evidence
from harvest_signal.validate import find_problems

data_dir = Path(__file__).resolve().parent.parent / "data"
evidence = load_evidence(data_dir / "source_evidence.json")
report = json.loads((data_dir / "harvest_report.json").read_text(encoding="utf-8"))

problems = find_problems(report, evidence)
if problems:
    print("Problems found:")
    for p in problems:
        print(" -", p)
    sys.exit(1)

print(f"OK: report cites only the {len(evidence)} known sources and covers all 5 states.")
for row in report["festival_dates"]:
    print(f"{row['state']:<15} {row['date']}  [{row['verification_status']}]")
