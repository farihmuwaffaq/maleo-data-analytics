"""Project-wide configuration and paths."""
from __future__ import annotations

import os
from pathlib import Path

TIMEZONE = "Asia/Jakarta"

REPO_ROOT = Path(__file__).resolve().parents[2]
SHARED_DIR = REPO_ROOT / "shared"
EXAMPLES_DIR = REPO_ROOT / "examples"
SAMPLE_INPUTS = EXAMPLES_DIR / "sample-inputs"
SAMPLE_OUTPUTS = EXAMPLES_DIR / "sample-outputs"

# Local working output (gitignored). Override with MALEO_OUTPUT_DIR.
OUTPUT_DIR = Path(os.environ.get("MALEO_OUTPUT_DIR", REPO_ROOT / "outputs"))

# Demo mode: notebooks use synthetic data when True, live APIs when False.
DEMO_MODE = os.environ.get("MALEO_DEMO_MODE", "1") == "1"
