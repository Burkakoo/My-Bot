"""Telegram command, callback, and inline-query handlers."""

from __future__ import annotations

import logging

from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InlineQueryResultArticle,
    InputTextMessageContent,
    Update,
)
from telegram.error import BadRequest
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    InlineQueryHandler,
    MessageHandler,
    filters,
)
from telegram.constants import ParseMode

from bot import messages as msg
from bot.profile import Profile

logger = logging.getLogger(__name__)

PROFILE_KEY = "profile"


def _profile(context: ContextTypes.DEFAULT_TYPE) -> Profile:
    return context.application.bot_data[PROFILE_KEY]


async def _reply(
    update: Update, text: str, reply_markup: InlineKeyboardMarkup | None = None
) -> None:
    assert update.effective_message is not None
    await update.effective_message.reply_text(
        text,
        reply_markup=reply_markup,
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
    )


async def _edit(
    query, text: str, reply_markup: InlineKeyboardMarkup | None = None
) -> None:
    """Edit a callback message, ignoring 'message not modified' errors."""
    if query.message is None:
        return
    try:
        await query.edit_message_text(
            text,
            reply_markup=reply_markup,
            parse_mode=ParseMode.HTML,
            disable_web_page_preview=True,
        )
    except BadRequest as exc:
        if "message is not modified" not in str(exc).lower():
            raise


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    profile = _profile(context)
    await _reply(update, msg.welcome_text(profile), msg.main_keyboard())


async def about(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    profile = _profile(context)
    await _reply(update, msg.about_text(profile), msg.back_keyboard())


async def links(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    profile = _profile(context)
    await _reply(update, msg.links_text(profile), msg.links_keyboard(profile.links))


async def faq(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    profile = _profile(context)
    await _reply(update, msg.faq_text(profile), msg.faq_keyboard(profile))


async def contact(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    profile = _profile(context)
    await _reply(update, msg.contact_text(profile), msg.contact_keyboard(profile))


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    profile = _profile(context)
    await _reply(update, msg.help_text(profile), msg.main_keyboard())


async def callback_router(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if query is None:
        return
    await query.answer()
    profile = _profile(context)
    data = query.data or ""

    if data == msg.CB_MENU:
        await _edit(query, msg.welcome_text(profile), msg.main_keyboard())
    elif data == msg.CB_ABOUT:
        await _edit(query, msg.about_text(profile), msg.back_keyboard())
    elif data == msg.CB_LINKS:
        await _edit(query, msg.links_text(profile), msg.links_keyboard(profile.links))
    elif data == msg.CB_FAQ:
        await _edit(query, msg.faq_text(profile), msg.faq_keyboard(profile))
    elif data.startswith(msg.CB_FAQ_PREFIX):
        raw_index = data[len(msg.CB_FAQ_PREFIX):]
        try:
            index = int(raw_index)
            text = msg.faq_answer_text(profile, index)
        except (ValueError, IndexError):
            logger.warning("Stale FAQ callback data: %r", data)
            await _edit(query, "That question is no longer available.", msg.back_keyboard())
        else:
            await _edit(query, text, msg.back_keyboard())
    elif data == msg.CB_CONTACT:
        await _edit(query, msg.contact_text(profile), msg.contact_keyboard(profile))
    elif data == msg.CB_HELP:
        await _edit(query, msg.help_text(profile), msg.main_keyboard())
    else:
        logger.warning("Unknown callback data: %r", data)
        await _edit(query, msg.welcome_text(profile), msg.main_keyboard())


async def inline_query(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Let users share the profile card by typing the bot's @username in any chat."""
    profile = _profile(context)
    keyboard = InlineKeyboardMarkup(
        [[InlineKeyboardButton("Open Telegram chat", url=f"https://t.me/{profile.username}")]]
    )
    result = InlineQueryResultArticle(
        id="profile",
        title=msg.inline_result_title(profile),
        description=msg.inline_result_description(profile),
        input_message_content=InputTextMessageContent(
            msg.inline_result_text(profile),
            parse_mode=ParseMode.HTML,
            disable_web_page_preview=True,
        ),
        reply_markup=keyboard,
    )
    assert update.inline_query is not None
    await update.inline_query.answer(
        [result],
        switch_pm_text="Open bot",
        switch_pm_parameter="start",
        cache_time=60,
    )


async def text_fallback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    profile = _profile(context)
    if update.message is not None and update.message.text and update.message.text.startswith("/"):
        await _reply(update, msg.unknown_command_text(), msg.main_keyboard())
    else:
        await _reply(update, msg.fallback_text(profile), msg.main_keyboard())


def register_handlers(application: Application) -> None:
    """Attach all handlers to the PTB application."""
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler(["about", "bio"], about))
    application.add_handler(CommandHandler("links", links))
    application.add_handler(CommandHandler("faq", faq))
    application.add_handler(CommandHandler(["contact", "dm"], contact))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CallbackQueryHandler(callback_router))
    application.add_handler(InlineQueryHandler(inline_query))
    application.add_handler(MessageHandler(filters.ALL, text_fallback))
