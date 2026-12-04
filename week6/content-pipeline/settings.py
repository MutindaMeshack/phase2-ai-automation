"""
Settings for the content pipeline.

Business details (name, voice, tone, language, default audience) come from config.env,
or from the host's environment variables. The AI key comes from .env or the host.
A mistake gives a plain sentence, not a Python error.
"""

import os
from dataclasses import dataclass

from pipeline import LANGUAGES, TONES


class ConfigError(Exception):
    """A settings problem, with a message the owner can follow."""


@dataclass(frozen=True)
class Settings:
    api_key: str
    business_name: str
    voice: str
    tone: str
    language: str
    audience: str
    support_contact: str


def load_settings():
    api_key = os.getenv("ANTHROPIC_API_KEY", "").strip()
    if not api_key:
        raise ConfigError("ANTHROPIC_API_KEY is missing. Add it to your .env file (see .env.example).")

    business_name = os.getenv("BUSINESS_NAME", "").strip()
    if not business_name or business_name == "Your Business Name":
        raise ConfigError("BUSINESS_NAME has not been filled in. Open config.env (copy config.env.example "
                          "if you do not have one) and write the business name.")

    tone = os.getenv("TONE", "friendly").strip().lower()
    if tone not in TONES:
        raise ConfigError(f"TONE is '{tone}', but it must be one of: {', '.join(TONES)}.")

    language = os.getenv("LANGUAGE", "english").strip().lower()
    if language not in LANGUAGES:
        raise ConfigError(f"LANGUAGE is '{language}', but it must be one of: {', '.join(LANGUAGES)}.")

    return Settings(
        api_key=api_key,
        business_name=business_name,
        voice=os.getenv("VOICE", "").strip(),
        tone=tone,
        language=language,
        audience=os.getenv("DEFAULT_AUDIENCE", "small business owners in Kenya").strip(),
        support_contact=os.getenv("SUPPORT_CONTACT", "the person who set this up for you").strip(),
    )