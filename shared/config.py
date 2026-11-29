import os
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LOANS_PORT = 8002
DESK_PORT = 8003

DEMO_MODE = os.environ.get("LIBRARY_DEMO_MODE") == "1"
DEFAULT_DB_NAME = "library-demo.sqlite3" if DEMO_MODE else "library.sqlite3"
DB_PATH = ROOT / Path(
    os.environ.get("LIBRARY_DB_PATH", f"instance/{DEFAULT_DB_NAME}")
).expanduser()

AUTH_SESSION_URL = os.environ.get(
    "LIBRARY_AUTH_SESSION_URL", "http://127.0.0.1:8001/session"
)
