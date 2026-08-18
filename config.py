from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()

# ==========================================================
# Application
# ==========================================================

APP_NAME = os.getenv("APP_NAME", "V-Discovery")
APP_VERSION = os.getenv("APP_VERSION", "0.1.0")

# ==========================================================
# LLM
# ==========================================================

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "lmstudio")

LLM_BASE_URL = os.getenv(
    "LLM_BASE_URL",
    "http://127.0.0.1:1234/v1"
)

LLM_API_KEY = os.getenv(
    "LLM_API_KEY",
    "lm-studio"
)

LLM_MODEL = os.getenv(
    "LLM_MODEL",
    "google/gemma-3-12b"
)

LLM_TEMPERATURE = float(
    os.getenv("LLM_TEMPERATURE", "0.1")
)

LLM_MAX_TOKENS = int(
    os.getenv("LLM_MAX_TOKENS", "400")
)

# ==========================================================
# Playwright
# ==========================================================

HEADLESS = os.getenv(
    "HEADLESS",
    "true"
).lower() == "true"

PLAYWRIGHT_TIMEOUT = int(
    os.getenv("PLAYWRIGHT_TIMEOUT", "30000")
)

MAX_PAGES = int(
    os.getenv("MAX_PAGES", "5")
)

# ==========================================================
# Reports
# ==========================================================

REPORT_FOLDER = os.getenv(
    "REPORT_FOLDER",
    "data/reports"
)

# ==========================================================
# Logging
# ==========================================================

LOG_LEVEL = os.getenv(
    "LOG_LEVEL",
    "INFO"
)

DEVELOPER_MODE = os.getenv(
    "DEVELOPER_MODE",
    "true"
).lower() == "true"