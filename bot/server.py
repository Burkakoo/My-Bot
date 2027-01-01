"""Tornado web server for Telegram webhook updates, health checks, and status page.

Using our own Tornado app (Tornado is already installed by PTB's `[webhooks]`
extra) lets us expose /health and a human-readable / page alongside the webhook
without touching python-telegram-bot internals.
"""

from __future__ import annotations

import html
import json
import logging
from typing import Any

import tornado.web
from tornado.httpserver import HTTPServer

from telegram import Update
from telegram.ext import Application

from bot import messages as msg
from bot.config import Config
from bot.profile import Profile

logger = logging.getLogger(__name__)

SECRET_HEADER = "X-Telegram-Bot-Api-Secret-Token"


class TelegramWebhookHandler(tornado.web.RequestHandler):
    SUPPORTED_METHODS = ("POST",)

    def initialize(self, ptb_app: Application, secret_token: str | None) -> None:
        self.ptb_app = ptb_app
        self.secret_token = secret_token

    async def post(self) -> None:
        if self.ptb_app is None:
            raise tornado.web.HTTPError(503, reason="Setup required")
        if self.secret_token:
            received = self.request.headers.get(SECRET_HEADER, "")
            if received != self.secret_token:
                logger.warning("Rejected webhook request with invalid secret token")
                raise tornado.web.HTTPError(403, reason="Forbidden")

        try:
            data = json.loads(self.request.body.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise tornado.web.HTTPError(400, reason="Invalid JSON") from exc
        if not isinstance(data, dict):
            raise tornado.web.HTTPError(400, reason="Invalid update")

        update = Update.de_json(data, self.ptb_app.bot)
        await self.ptb_app.update_queue.put(update)
        self.set_header("Content-Type", "application/json")
        self.write({"ok": True})


class HealthHandler(tornado.web.RequestHandler):
    def initialize(self, ready: bool) -> None:
        self.ready = ready

    def get(self) -> None:
        self.set_header("Content-Type", "application/json")
        if not self.ready:
            self.set_status(503)
            self.write({"status": "setup_required"})
            return
        self.write({"status": "ok"})


class StatusHandler(tornado.web.RequestHandler):
    def initialize(self, config: Config, profile: Profile, ready: bool) -> None:
        self.config = config
        self.profile = profile
        self.ready = ready

    def get(self) -> None:
        self.set_header("Content-Type", "text/html; charset=utf-8")
        self.write(render_status_page(self.config, self.profile, self.ready))


def render_status_page(config: Config, profile: Profile, ready: bool) -> str:
    """Render a simple, secret-free dashboard shown at the app root URL."""
    e = html.escape
    badge = (
        '<span class="badge ok">● Running</span>'
        if ready
        else '<span class="badge warn">● Setup required</span>'
    )
    mode = "Webhook" if config.mode == "webhook" else "Polling"

    commands = "".join(
        f"<tr><td><code>/{e(cmd.command)}</code></td><td>{e(cmd.description)}</td></tr>"
        for cmd in msg.build_commands(profile)
    )

    setup_notice = ""
    if not ready:
        setup_notice = """
        <section class="card notice">
          <h2>Finish setup to bring the bot online</h2>
          <ol>
            <li>Message <a href="https://t.me/BotFather">@BotFather</a> on Telegram and run
                <code>/newbot</code> to create your bot and get a token.</li>
            <li>Copy <code>.env.example</code> to <code>.env</code> and set
                <code>BOT_TOKEN</code> (and <code>WEBHOOK_URL</code> for cloud hosting).</li>
            <li>Restart the app. See <code>README.md</code> for full instructions.</li>
          </ol>
        </section>"""

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(profile.display_name)} — Telegram Bot</title>
  <style>
    :root {{ color-scheme: light dark; --bg: #f6f7fb; --card: #fff; --fg: #17202a;
             --muted: #5b6774; --border: #e3e7ee; --accent: #229ed9; }}
    @media (prefers-color-scheme: dark) {{
      :root {{ --bg: #111820; --card: #1b2530; --fg: #eef3f8; --muted: #9fb0c0;
               --border: #2d3a48; }}
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
            background: var(--bg); color: var(--fg); line-height: 1.55; }}
    main {{ max-width: 680px; margin: 0 auto; padding: 40px 20px 64px; }}
    .badge {{ display: inline-block; padding: 4px 12px; border-radius: 999px;
              font-size: 13px; font-weight: 600; }}
    .badge.ok {{ background: #d8f5e3; color: #0b6b3a; }}
    .badge.warn {{ background: #fff0cf; color: #8a5a00; }}
    h1 {{ margin: 16px 0 4px; font-size: 28px; }}
    h2 {{ margin: 0 0 12px; font-size: 17px; }}
    p.sub {{ margin: 0 0 24px; color: var(--muted); }}
    .card {{ background: var(--card); border: 1px solid var(--border);
             border-radius: 14px; padding: 22px 24px; margin-bottom: 18px; }}
    .notice {{ border-left: 4px solid var(--accent); }}
    table {{ width: 100%; border-collapse: collapse; }}
    td {{ padding: 7px 0; border-bottom: 1px solid var(--border); }}
    tr:last-child td {{ border-bottom: none; }}
    code {{ background: rgba(127,127,127,.14); padding: 2px 6px; border-radius: 5px;
            font-size: 0.9em; }}
    a {{ color: var(--accent); text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    .meta {{ color: var(--muted); font-size: 14px; }}
    .meta strong {{ color: var(--fg); }}
    footer {{ text-align: center; color: var(--muted); font-size: 13px; margin-top: 28px; }}
  </style>
</head>
<body>
<main>
  {badge}
  <h1>{e(profile.display_name)}'s Telegram Bot</h1>
  <p class="sub">{e(profile.tagline)} · <a href="https://t.me/{e(profile.username)}">@{e(profile.username)}</a></p>

  {setup_notice}

  <section class="card">
    <h2>Commands</h2>
    <table>{commands}</table>
  </section>

  <section class="card meta">
    <p><strong>Update mode:</strong> {mode} &nbsp;·&nbsp;
       <strong>Webhook path:</strong> <code>{e(config.webhook_path)}</code> &nbsp;·&nbsp;
       <strong>Health check:</strong> <a href="/health"><code>/health</code></a></p>
    <p>Webhook updates are accepted at <code>{e(config.webhook_path)}</code>.
       All secrets are kept server-side and never shown on this page.</p>
  </section>

  <footer>Built with python-telegram-bot · <a href="https://t.me/{e(profile.username)}">@{e(profile.username)}</a></footer>
</main>
</body>
</html>
"""


def make_app(
    config: Config, profile: Profile, ptb_app: Application | None = None
) -> tornado.web.Application:
    ready = ptb_app is not None
    return tornado.web.Application(
        [
            (config.webhook_path + "/?", TelegramWebhookHandler,
             {"ptb_app": ptb_app, "secret_token": config.webhook_secret_token}),
            ("/health", HealthHandler, {"ready": ready}),
            ("/?", StatusHandler, {"config": config, "profile": profile, "ready": ready}),
        ]
    )


async def serve(config: Config, profile: Profile, ptb_app: Application | None = None) -> None:
    """Run the HTTP server until interrupted."""
    import asyncio
    import signal

    app = make_app(config, profile, ptb_app)
    server = HTTPServer(app)
    server.listen(config.port, address=config.host)
    logger.info("HTTP server listening on %s:%s (mode=%s)", config.host, config.port, config.mode)
    logger.info("Status page: http://%s:%s/ | Health: http://%s:%s/health",
                config.host, config.port, config.host, config.port)

    stop_event = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, stop_event.set)
        except NotImplementedError:  # Windows
            pass

    try:
        await stop_event.wait()
    finally:
        server.stop()
        await server.close_all_connections()
