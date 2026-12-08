"""Entry point.

    python main.py                 # analyse saved evidence with Gemini
    python main.py run --date 2026-12-08
    python main.py reparse         # re-parse data/gemini_response.txt, no API call
    python main.py validate        # validate data/final_output.json, no API call
"""

import sys

from harvest_signal.cli import main

if __name__ == "__main__":
    sys.exit(main())
