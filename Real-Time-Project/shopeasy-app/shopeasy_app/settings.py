"""Settings come from environment variables, like in a real deployment."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB_PATH = Path(os.getenv("SHOPEASY_DB", ROOT.parent / "shopeasy.db"))
UPLOAD_DIR = Path(os.getenv("SHOPEASY_UPLOADS", ROOT.parent / "uploads"))
HOST = os.getenv("SHOPEASY_HOST", "127.0.0.1")
PORT = int(os.getenv("SHOPEASY_PORT", "8000"))

# 1 = the /api/test/... endpoints are on (reset data, backdate a delivery). Never on in production.
TEST_MODE = os.getenv("SHOPEASY_TEST_MODE", "1") == "1"
# 1 = seven deliberate bugs are switched on, for bug-hunting practice (see docs/bugs-mode.md).
BUGS = os.getenv("SHOPEASY_BUGS", "0") == "1"
# Extra delay for the product list API, so loading spinners and waiting are visible.
LATENCY_MS = int(os.getenv("SHOPEASY_LATENCY_MS", "300"))

SESSION_HOURS = 8
MAX_FAILED_LOGINS = 5
