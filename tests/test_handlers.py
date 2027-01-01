import asyncio
from unittest.mock import AsyncMock, MagicMock

from bot import messages as msg
from bot.handlers import PROFILE_KEY, callback_router, inline_query
from bot.profile import build_profile


def make_context():
    context = MagicMock()
    context.application.bot_data = {PROFILE_KEY: build_profile()}
    return context


class SimpleUpdate:
    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)


def test_faq_callback_shows_answer():
    query = AsyncMock()
    query.data = f"{msg.CB_FAQ_PREFIX}0"
    context = make_context()

    asyncio.run(callback_router(SimpleUpdate(callback_query=query), context))

    query.answer.assert_awaited_once()
    assert context.application.bot_data[PROFILE_KEY].faq[0].question in query.edit_message_text.call_args.args[0]


def test_stale_faq_callback_is_handled():
    query = AsyncMock()
    query.data = f"{msg.CB_FAQ_PREFIX}999"
    context = make_context()

    asyncio.run(callback_router(SimpleUpdate(callback_query=query), context))

    assert "no longer available" in query.edit_message_text.call_args.args[0]


def test_inline_query_returns_profile_card():
    iq = AsyncMock()
    context = make_context()

    asyncio.run(inline_query(SimpleUpdate(inline_query=iq), context))

    results = iq.answer.call_args.args[0]
    assert len(results) == 1
    assert "@BurkaJaalalaa" in results[0].title
    assert iq.answer.call_args.kwargs["switch_pm_text"] == "Open bot"
