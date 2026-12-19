"""Vercel entrypoint for the Campus Kitchen FastAPI application."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Backend"))

from main import app  # noqa: E402
