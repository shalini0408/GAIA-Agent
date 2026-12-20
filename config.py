import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
BASE_URL = "https://agents-course-unit4-scoring.hf.space"
MODEL = os.getenv("GEMINI_MODEL", "gemini-helium")
TIMEOUT = max(5, int(os.getenv("API_TIMEOUT", "45")))
MAX_ROUNDS = max(1, min(3, int(os.getenv("MAX_TOOL_ROUNDS", "2"))))
MAX_CALLS = max(1, min(8, int(os.getenv("MAX_TOOL_CALLS", "4"))))
