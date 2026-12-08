"""Entry point.

python harvest.py                 # analyse saved evidence with Gemini
python harvest.py run --date 2026-12-08
python harvest.py reparse         # re-parse data/gemini_raw.txt, no API call
python harvest.py validate        # validate data/harvest_report.json, no API call
"""

import sys

from harvest_signal.cli import main

if __name__ == "__main__":
    sys.exit(main())
