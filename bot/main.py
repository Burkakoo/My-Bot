"""Entry point: `python -m bot.main`."""

from __future__ import annotations

import asyncio
import logging

from telegram import Update
from telegram.ext import Application, ApplicationBuilder

from bot import messages as msg
from bot.config import Config, ConfigError
from bot.handlers import PROFILE_KEY, register_handlers
from bot.profile import Profile, build_profile
from bot.server import serve

logging.basicConfig(
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    level=logging.INFO,
)
logging.getLogger("httpx").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)


def build_application(config: Config) -> Application:
    """Create the PTB application with all handlers and profile data."""
    assert config.bot_token is not None
    application = ApplicationBuilder().token(config.bot_token).build()
    profile = build_profile(config.profile_username)
    application.bot_data[PROFILE_KEY] = profile
    register_handlers(application)
    return application


async def set_commands(application: Application) -> None:
    profile: Profile = application.bot_data[PROFILE_KEY]
    await application.bot.set_my_commands(msg.build_commands(profile))


async def run_webhook(application: Application, config: Config) -> None:
    await application.initialize()
    await application.start()
    try:
        await application.bot.set_webhook(
            url=config.full_webhook_url,
            secret_token=config.webhook_secret_token,
            allowed_updates=Update.ALL_TYPES,
            drop_pending_updates=True,
        )
        await set_commands(application)
        logger.info("Webhook registered: %s", config.full_webhook_url)
        await serve(config, application.bot_data[PROFILE_KEY], application)
    finally:
        await application.stop()
        await application.shutdown()


def main() -> None:
    try:
        config = Config.from_env()
    except ConfigError as exc:
        logger.error("Configuration error: %s", exc)
        raise SystemExit(1) from exc

    profile = build_profile(config.profile_username)

    if config.setup_preview:
        logger.warning("PREVIEW=1 with no BOT_TOKEN: serving setup page only")
        asyncio.run(serve(config, profile, None))
        return

    application = build_application(config)

    if config.mode == "polling":
        logger.info("Starting in polling mode (local development)")
        application.run_polling(
            allowed_updates=Update.ALL_TYPES,
            post_init=set_commands,
        )
    else:
        logger.info("Starting in webhook mode")
        asyncio.run(run_webhook(application, config))


if __name__ == "__main__":
    main()
