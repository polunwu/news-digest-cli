import os
from dotenv import load_dotenv

load_dotenv()


def _require(key: str) -> str:
    value = os.getenv(key)
    if not value:
        raise RuntimeError(f"Missing required env var: {key}. Copy .env.example to .env and fill it in.")
    return value


API_KEY: str = _require("GEMINI_API_KEY")
BASE_URL: str = _require("GEMINI_BASE_URL")
MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
