"""Personalise your bot here.

Everything a visitor sees lives in this file. Edit the text, add your real
links, and write your own FAQ answers, then redeploy (or restart) the bot.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Link:
    label: str
    url: str
    description: str = ""


@dataclass(frozen=True)
class FAQItem:
    question: str
    answer: str


@dataclass(frozen=True)
class Profile:
    username: str
    display_name: str
    tagline: str
    bio: str
    links: tuple[Link, ...]
    faq: tuple[FAQItem, ...]
    contact_note: str


def build_profile(username: str = "BurkaJaalalaa") -> Profile:
    """Return the profile shown to users of the bot.

    TODO: replace the placeholder bio, links and FAQ answers with your own.
    """
    return Profile(
        username=username,
        display_name="Burka Jaalalaa",
        tagline="Your personal Telegram hub",
        # TODO: Write a short bio in your own words (2-4 sentences).
        bio=(
            "Welcome! This is the personal Telegram hub of Burka Jaalalaa.\n\n"
            "Here you can find my Telegram profile, useful links, answers to "
            "common questions, and the best way to get in touch."
        ),
        # TODO: Add your real links here, for example:
        #   Link("GitHub", "https://github.com/your-handle", "Code and projects"),
        #   Link("Website", "https://example.com", "My portfolio"),
        links=(
            Link("Telegram profile", f"https://t.me/{username}", "Chat with me on Telegram"),
        ),
        # TODO: Add your own questions and answers here.
        faq=(
            FAQItem(
                "What is this bot?",
                "It's a personal info and link hub for @BurkaJaalalaa — a quick "
                "way to find links and answers without scrolling through chats.",
            ),
            FAQItem(
                "How do I contact Burka?",
                f"Tap the Contact button or open t.me/{username} to send a message "
                "directly on Telegram.",
            ),
            FAQItem(
                "Can I share this bot with someone?",
                "Yes! Use the Share button in the menu, or mention @"
                f"{username} to people who might find it useful.",
            ),
        ),
        # TODO: Customise how people should reach you (e.g. "DMs are open").
        contact_note=(
            "The fastest way to reach me is a direct message on Telegram. "
            "Tap the button below to open the chat."
        ),
    )
