"""Shared test setup. Runs before any test file is imported."""

import os
import sys
from pathlib import Path

# Settings the app needs when it is imported. They are set first, so they win over config.env and .env.
os.environ["BUSINESS_NAME"] = "Test Shop"
os.environ["SIGN_OFF_NAME"] = "Tester"
os.environ["ANTHROPIC_API_KEY"] = "test-key-not-real"
os.environ["DISABLE_FILE_LOG"] = "1"

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))