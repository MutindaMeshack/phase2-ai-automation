import os
import sys
from pathlib import Path

# Let the tests import the project's modules (red_flags, triage, app, ...).
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# Set before anything imports app.py, so a real .env on this computer cannot change the tests.
os.environ["ANTHROPIC_API_KEY"] = "test-key-not-real"
os.environ["FARM_NAME"] = "Test Farm"
os.environ["DISABLE_FILE_LOG"] = "1"
os.environ["SEARCH_MODE"] = "trusted"
os.environ["DAILY_LIMIT"] = "30"
os.environ["HOURLY_PER_IP"] = "5"