"""
Settings for the Complaint Reply Drafter (client pack).

Business details come from config.env, which the client edits.
Secrets such as the API key come from .env (or the host's environment variables),
which the person installing the tool sets up.
Values already set in the environment (for example on Render) are never overwritten.
"""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

BASE = Path(__file__).resolve().parent
TONES = ("friendly", "formal", "warm")
LANGUAGES = ("auto", "english", "swahili")
EXAMPLE_VALUES = ("", "your business name", "your name here")
MAX_LENGTH = 100


class ConfigError(Exception):
    """A settings problem we can explain in plain words."""


@dataclass(frozen=True)
class Settings:
    business_name: str
    sign_off_name: str
    contact_line: str
    tone: str
    language: str
    support_contact: str
    api_key: str


def _required(name, help_text):
    value = (os.getenv(name) or "").strip()
    if value.lower() in EXAMPLE_VALUES:
        raise ConfigError(f"{name} has not been filled in. {help_text}")
    if len(value) > MAX_LENGTH:
        raise ConfigError(f"{name} is too long (the limit is {MAX_LENGTH} characters). Open config.env and shorten it.")
    return value


def _optional(name, default=""):
    value = (os.getenv(name) or "").strip()
    if len(value) > MAX_LENGTH:
        raise ConfigError(f"{name} is too long (the limit is {MAX_LENGTH} characters). Open config.env and shorten it.")
    return value or default


def load_settings():
    load_dotenv(BASE / "config.env")  # client settings
    load_dotenv(BASE / ".env")        # secrets
    load_dotenv()                     # a .env further up the folders, if there is one

    business = _required("BUSINESS_NAME", "Open config.env and type your business name.")
    sign_off = _required("SIGN_OFF_NAME", "Open config.env and type the name that should sign the replies.")
    contact = _optional("CONTACT_LINE")
    support = _optional("SUPPORT_CONTACT", "the person who set this tool up for you")

    tone = _optional("TONE", "friendly").lower()
    if tone not in TONES:
        raise ConfigError(f"TONE must be one of: {', '.join(TONES)}. Open config.env and fix it.")

    language = _optional("LANGUAGE", "auto").lower()
    if language not in LANGUAGES:
        raise ConfigError(f"LANGUAGE must be one of: {', '.join(LANGUAGES)}. Open config.env and fix it.")

    api_key = (os.getenv("ANTHROPIC_API_KEY") or "").strip()
    if not api_key:
        raise ConfigError(f"The AI key is missing. Please contact {support}.")

    return Settings(business, sign_off, contact, tone, language, support, api_key)