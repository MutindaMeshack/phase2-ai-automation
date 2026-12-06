import sys
from pathlib import Path

# Let the tests import red_flags.py and triage.py from the project folder.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))