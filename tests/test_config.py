import pytest

from bot.config import Config, ConfigError


def test_missing_token_raises_helpful_error():
    with pytest.raises(ConfigError, match="BOT_TOKEN"):
        Config.from_env({})


def test_polling_default_without_webhook_url():
    cfg = Config.from_env({"BOT_TOKEN": "123:abc"})
    assert cfg.mode == "polling"
    assert cfg.bot_token == "123:abc"
    assert cfg.profile_username == "BurkaJaalalaa"


def test_webhook_mode_requires_https_url():
    with pytest.raises(ConfigError, match="WEBHOOK_URL is required"):
        Config.from_env({"BOT_TOKEN": "123:abc", "MODE": "webhook"})

    with pytest.raises(ConfigError, match="HTTPS"):
        Config.from_env({"BOT_TOKEN": "123:abc", "WEBHOOK_URL": "http://example.com"})


def test_webhook_url_auto_detection_and_joining():
    cfg = Config.from_env({
        "BOT_TOKEN": "123:abc",
        "RENDER_EXTERNAL_URL": "https://my-bot.onrender.com/",
        "WEBHOOK_PATH": "hook",
        "WEBHOOK_SECRET_TOKEN": "s3cret",
    })
    assert cfg.mode == "webhook"
    assert cfg.webhook_path == "/hook"
    assert cfg.full_webhook_url == "https://my-bot.onrender.com/hook"
    assert cfg.webhook_secret_token == "s3cret"


def test_fly_app_name_fallback():
    cfg = Config.from_env({"BOT_TOKEN": "123:abc", "FLY_APP_NAME": "burka-bot"})
    assert cfg.full_webhook_url == "https://burka-bot.fly.dev/webhook"


def test_invalid_mode_and_port():
    with pytest.raises(ConfigError, match="MODE"):
        Config.from_env({"BOT_TOKEN": "123:abc", "MODE": "magic"})
    with pytest.raises(ConfigError, match="PORT"):
        Config.from_env({"BOT_TOKEN": "123:abc", "PORT": "not-a-number"})


def test_setup_preview_allows_missing_token():
    cfg = Config.from_env({"PREVIEW": "1", "MODE": "webhook"})
    assert cfg.setup_preview is True
    assert cfg.bot_token is None
