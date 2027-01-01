"""Configuration loaded from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Mapping
from urllib.parse import urlparse

from dotenv import load_dotenv


class ConfigError(ValueError):
    """Raised when the environment configuration is invalid."""


@dataclass(frozen=True)
class Config:
    bot_token: str | None
    mode: str = "polling"
    webhook_url: str = ""
    webhook_path: str = "/webhook"
    webhook_secret_token: str | None = None
    host: str = "0.0.0.0"
    port: int = 8000
    profile_username: str = "BurkaJaalalaa"
    setup_preview: bool = False

    @property
    def full_webhook_url(self) -> str:
        """Public URL Telegram should POST updates to."""
        return f"{self.webhook_url.rstrip('/')}{self.webhook_path}"

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> "Config":
        load_dotenv(override=False)
        source = os.environ if env is None else env

        def get(name: str, default: str = "") -> str:
            return (source.get(name) or default).strip()

        token = get("BOT_TOKEN")
        setup_preview = get("PREVIEW") == "1" and not token
        if not token and not setup_preview:
            raise ConfigError(
                "BOT_TOKEN is not set. Create a bot with @BotFather on Telegram, "
                "copy the token into a .env file (see .env.example), and restart."
            )

        # Cloud platforms often expose their public URL via an env var.
        fly_url = f"https://{get('FLY_APP_NAME')}.fly.dev" if get("FLY_APP_NAME") else ""
        webhook_url = (
            get("WEBHOOK_URL") or get("RENDER_EXTERNAL_URL") or fly_url
        ).rstrip("/")
        mode = get("MODE").lower()
        if not mode:
            mode = "webhook" if webhook_url else "polling"
        if mode not in {"webhook", "polling"}:
            raise ConfigError(f"MODE must be 'webhook' or 'polling', got {mode!r}")

        webhook_path = get("WEBHOOK_PATH", "/webhook")
        if not webhook_path.startswith("/"):
            webhook_path = "/" + webhook_path

        if mode == "webhook" and webhook_url:
            parsed = urlparse(webhook_url)
            if parsed.scheme != "https" or not parsed.netloc:
                raise ConfigError(
                    "WEBHOOK_URL must be a full HTTPS URL, e.g. https://my-bot.onrender.com"
                )
        elif mode == "webhook" and not setup_preview:
            raise ConfigError("WEBHOOK_URL is required when MODE=webhook")

        secret = get("WEBHOOK_SECRET_TOKEN") or None
        if secret is not None and not (1 <= len(secret) <= 256):
            raise ConfigError("WEBHOOK_SECRET_TOKEN must be 1-256 characters long")

        try:
            port = int(get("PORT", "8000"))
        except ValueError as exc:
            raise ConfigError("PORT must be a number") from exc
        if not (1 <= port <= 65535):
            raise ConfigError("PORT must be between 1 and 65535")

        username = get("PROFILE_USERNAME", "BurkaJaalalaa").lstrip("@")
        if not username:
            raise ConfigError("PROFILE_USERNAME cannot be empty")

        return cls(
            bot_token=token or None,
            mode=mode,
            webhook_url=webhook_url,
            webhook_path=webhook_path,
            webhook_secret_token=secret,
            host=get("HOST", "0.0.0.0"),
            port=port,
            profile_username=username,
            setup_preview=setup_preview,
        )
