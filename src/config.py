"""
config.py - the ONLY file you need to edit.

Paste your Anthropic API key below (console.anthropic.com):
  API_KEY = "sk-ant-..."
Leave it empty to run in DEMO MODE (rule-based agents, no API calls, free).

⚠️  Delete your key before pushing to GitHub or sharing the zip.
"""
import os

API_KEY = ""          # <-- paste your key here

MODEL = "claude-sonnet-5-5"       # tutor, quiz writer, planner, coach (see docs.claude.com for current names)
FAST_MODEL = "claude-haiku-5-5"   # router + reviewer
TEMPERATURE = 0.3
MAX_RETRIES = 4

API_KEY = API_KEY or os.environ.get("ANTHROPIC_API_KEY", "")
DEMO_MODE = not API_KEY
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA = os.path.join(ROOT, "data")
DB_PATH = os.path.join(DATA, "progress.db")
CACHE_DIR = os.path.join(ROOT, "outputs", "llm_cache")
TODAY = "2026-12-14"   # plan start date (fixed so the sample run is reproducible)
