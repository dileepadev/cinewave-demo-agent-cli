import os
from dotenv import load_dotenv

load_dotenv()

CINEWAVE_CORE_API_URI: str = os.getenv(
    "CINEWAVE_CORE_API_URI") or "http://localhost:8000/v1"
REQUEST_TIMEOUT: int = 10
DEBUG_MODE: bool = os.getenv("DEBUG", "false").lower() == "true"
