import asyncio
import json
from types import SimpleNamespace

from tornado.testing import AsyncHTTPTestCase

from bot.config import Config
from bot.profile import build_profile
from bot.server import SECRET_HEADER, make_app


class FakePTBApp:
    def __init__(self):
        self.bot = object()
        self.update_queue = asyncio.Queue()


class ServerTests(AsyncHTTPTestCase):
    def get_app(self):
        self.ptb_app = FakePTBApp()
        self.config = Config(
            bot_token="123:secret-token-must-not-appear",
            mode="webhook",
            webhook_path="/webhook",
            webhook_secret_token="shared-secret",
            profile_username="BurkaJaalalaa",
        )
        self.profile = build_profile("BurkaJaalalaa")
        return make_app(self.config, self.profile, self.ptb_app)

    def test_health_and_status_page(self):
        health = self.fetch("/health")
        assert health.code == 200
        assert json.loads(health.body) == {"status": "ok"}

        status = self.fetch("/")
        assert status.code == 200
        body = status.body.decode()
        assert "Burka Jaalalaa" in body
        assert "/start" in body
        assert "secret-token-must-not-appear" not in body
        assert "shared-secret" not in body

    def test_webhook_rejects_wrong_secret(self):
        response = self.fetch(
            "/webhook", method="POST", body=json.dumps({"update_id": 1}),
            headers={SECRET_HEADER: "wrong"},
        )
        assert response.code == 403
        assert self.ptb_app.update_queue.empty()

    def test_webhook_enqueues_valid_update(self):
        payload = {"update_id": 42, "message": {"message_id": 1, "date": 1700000000,
                   "chat": {"id": 123, "type": "private"}, "text": "/start"}}
        response = self.fetch(
            "/webhook", method="POST", body=json.dumps(payload),
            headers={SECRET_HEADER: "shared-secret", "Content-Type": "application/json"},
        )
        assert response.code == 200
        assert json.loads(response.body) == {"ok": True}
        update = self.ptb_app.update_queue.get_nowait()
        assert update.update_id == 42


class SetupPreviewTests(AsyncHTTPTestCase):
    def get_app(self):
        config = Config(bot_token=None, mode="webhook", setup_preview=True)
        return make_app(config, build_profile(), None)

    def test_health_unavailable_and_setup_notice(self):
        health = self.fetch("/health")
        assert health.code == 503
        assert json.loads(health.body) == {"status": "setup_required"}
        assert "Finish setup" in self.fetch("/").body.decode()
        assert self.fetch("/webhook", method="POST", body="{}").code == 503
