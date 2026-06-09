"""Application configuration from .env and config.yaml."""

from __future__ import annotations

import os

import yaml
from pydantic_settings import BaseSettings, SettingsConfigDict


def _load_yaml() -> dict:
    path = os.path.join(os.path.dirname(__file__), "..", "..", "config.yaml")
    if os.path.exists(path):
        with open(path) as f:
            return yaml.safe_load(f) or {}
    return {}


_yaml = _load_yaml()


class Config(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    openai_api_key: str = ""
    model: str = _yaml.get("model", "gpt-4.1-mini")
    output_dir: str = _yaml.get("output_dir", "output")
    max_text_chars: int = _yaml.get("max_text_chars", 8000)
    image_max_tokens: int = _yaml.get("image_max_tokens", 300)
    temperature: float = _yaml.get("temperature", 0.3)


config = Config()
