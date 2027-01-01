"""Text and inline-keyboard builders (pure functions, no network calls)."""

from __future__ import annotations

from html import escape

from telegram import BotCommand, InlineKeyboardButton, InlineKeyboardMarkup

from bot.profile import Link, Profile

CB_MENU = "menu"
CB_ABOUT = "about"
CB_LINKS = "links"
CB_FAQ = "faq"
CB_CONTACT = "contact"
CB_HELP = "help"
CB_FAQ_PREFIX = "faq:"

def build_commands(profile: Profile) -> tuple[BotCommand, ...]:
    """Command list shown in Telegram's command menu."""
    return (
        BotCommand("start", "Open the main menu"),
        BotCommand("about", f"About @{profile.username}"),
        BotCommand("links", "My links"),
        BotCommand("faq", "Frequently asked questions"),
        BotCommand("contact", "How to reach me"),
        BotCommand("help", "List all commands"),
    )


def _h(value: str) -> str:
    """Escape untrusted text for Telegram HTML parse mode."""
    return escape(value, quote=False)


def main_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("About", callback_data=CB_ABOUT),
                InlineKeyboardButton("Links", callback_data=CB_LINKS),
            ],
            [
                InlineKeyboardButton("FAQ", callback_data=CB_FAQ),
                InlineKeyboardButton("Contact", callback_data=CB_CONTACT),
            ],
            [InlineKeyboardButton("Help / Commands", callback_data=CB_HELP)],
        ]
    )


def back_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton("« Back to menu", callback_data=CB_MENU)]]
    )


def links_keyboard(links: tuple[Link, ...]) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(link.label, url=link.url)]
        for link in links
    ]
    rows.append([InlineKeyboardButton("« Back to menu", callback_data=CB_MENU)])
    return InlineKeyboardMarkup(rows)


def faq_keyboard(profile: Profile) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton(
                f"{index + 1}. {item.question[:48]}",
                callback_data=f"{CB_FAQ_PREFIX}{index}",
            )
        ]
        for index, item in enumerate(profile.faq)
    ]
    rows.append([InlineKeyboardButton("« Back to menu", callback_data=CB_MENU)])
    return InlineKeyboardMarkup(rows)


def contact_keyboard(profile: Profile) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    "Open Telegram chat", url=f"https://t.me/{profile.username}"
                )
            ],
            [
                InlineKeyboardButton("Share this bot", switch_inline_query="profile"),
                InlineKeyboardButton("« Back to menu", callback_data=CB_MENU),
            ],
        ]
    )


def welcome_text(profile: Profile) -> str:
    return (
        f"👋 Hi! I'm the personal bot of <b>@{_h(profile.username)}</b>.\n\n"
        f"<i>{_h(profile.tagline)}</i>\n\n"
        "Pick something below to get started:"
    )


def about_text(profile: Profile) -> str:
    return f"ℹ️ <b>About @{_h(profile.username)}</b>\n\n{_h(profile.bio)}"


def links_text(profile: Profile) -> str:
    lines = [f"🔗 <b>Links for @{_h(profile.username)}</b>", ""]
    for link in profile.links:
        line = f"• <a href=\"{_h(link.url)}\">{_h(link.label)}</a>"
        if link.description:
            line += f" — {_h(link.description)}"
        lines.append(line)
    lines.append("\nTap a button below to open a link.")
    return "\n".join(lines)


def faq_text(profile: Profile) -> str:
    lines = [f"❓ <b>FAQ — @{_h(profile.username)}</b>", "", "Choose a question:"]
    for index, item in enumerate(profile.faq, start=1):
        lines.append(f"{index}. {_h(item.question)}")
    return "\n".join(lines)


def faq_answer_text(profile: Profile, index: int) -> str:
    item = profile.faq[index]
    return (
        f"❓ <b>{_h(item.question)}</b>\n\n"
        f"{_h(item.answer)}\n\n"
        f"<i>From @{_h(profile.username)}'s FAQ</i>"
    )


def contact_text(profile: Profile) -> str:
    return (
        f"📩 <b>Contact @{_h(profile.username)}</b>\n\n"
        f"{_h(profile.contact_note)}\n\n"
        f"Telegram: <a href=\"https://t.me/{_h(profile.username)}\">"
        f"@{_h(profile.username)}</a>"
    )


def help_text(profile: Profile) -> str:
    lines = ["🛠 <b>Available commands</b>", ""]
    lines += [f"/{cmd.command} — {_h(cmd.description)}" for cmd in build_commands(profile)]
    lines.append("")
    lines.append(
        "You can also use the buttons in the menu, or type your bot's @username "
        f"in any chat to share @{_h(profile.username)}'s profile card."
    )
    return "\n".join(lines)


def fallback_text(profile: Profile) -> str:
    return (
        f"I'm a link hub for <b>@{_h(profile.username)}</b>, so I don't chat back — "
        "but I can point you in the right direction!\n\n"
        "Use the menu below or send /help to see all commands."
    )


def unknown_command_text() -> str:
    return "I don't know that command. Send /help or use the menu below."


def inline_result_title(profile: Profile) -> str:
    return f"@{profile.username} — {profile.tagline}"


def inline_result_description(profile: Profile) -> str:
    return profile.bio.replace("\n", " ")[:180]


def inline_result_text(profile: Profile) -> str:
    return (
        f"👋 <b>@{_h(profile.username)}</b>\n"
        f"<i>{_h(profile.tagline)}</i>\n\n"
        f"{_h(profile.bio)}\n\n"
        f"💬 <a href=\"https://t.me/{_h(profile.username)}\">"
        f"Message @{_h(profile.username)} on Telegram</a>"
    )
