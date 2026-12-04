
from pathlib import Path

# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Data directories
DATA_DIR = PROJECT_ROOT / "data"

# Configuration file locations
POLICY_FILE = DATA_DIR / "policies.json"
SAMPLE_CALLS_FILE = DATA_DIR / "sample_calls.json"

# Audit storage
AUDIT_DB_PATH = DATA_DIR / "audit.db"

# Input validation limits
MAX_TRANSCRIPT_CHARS = 50_000

# Supported conversation speaker roles
SUPPORTED_SPEAKER_ROLES = {
    "customer",
    "agent",
    "system"
}
