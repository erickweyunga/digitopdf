"""OpenAI client wrapper."""

from __future__ import annotations

from openai import OpenAI
from src.utils.config import config


def get_client(model: str | None = None) -> tuple[OpenAI, str]:
    """Return an OpenAI client and model name."""
    return OpenAI(api_key=config.openai_api_key), model or config.model


def ask(client: OpenAI, model: str, prompt: str) -> str:
    """Send a text prompt and return the response."""
    resp = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=config.temperature,
    )
    return resp.choices[0].message.content.strip()


def describe_image(client: OpenAI, model: str, b64_data: str, ext: str, prompt: str = "Describe this image concisely.") -> str:
    """Send an image (base64) and return the description."""
    resp = client.chat.completions.create(
        model=model,
        messages=[{
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": f"data:image/{ext};base64,{b64_data}"}},
            ],
        }],
        max_tokens=config.image_max_tokens,
    )
    return resp.choices[0].message.content.strip()
