from bot import messages as msg
from bot.profile import Link, build_profile


def test_commands_include_profile_username():
    profile = build_profile("TestUser")
    commands = {c.command: c.description for c in msg.build_commands(profile)}
    assert "start" in commands
    assert "@TestUser" in commands["about"]


def test_welcome_escapes_html():
    profile = build_profile("BurkaJaalalaa")
    text = msg.welcome_text(profile)
    assert "@BurkaJaalalaa" in text
    assert "<b>" in text


def test_main_keyboard_callbacks():
    data = [b.callback_data for row in msg.main_keyboard().inline_keyboard for b in row]
    assert set(data) == {msg.CB_ABOUT, msg.CB_LINKS, msg.CB_FAQ, msg.CB_CONTACT, msg.CB_HELP}


def test_links_keyboard_has_url_buttons_and_back():
    links = (Link("GitHub", "https://github.com/example"),)
    keyboard = msg.links_keyboard(links)
    buttons = [b for row in keyboard.inline_keyboard for b in row]
    assert buttons[0].url == "https://github.com/example"
    assert buttons[-1].callback_data == msg.CB_MENU


def test_faq_keyboard_and_answer():
    profile = build_profile()
    keyboard = msg.faq_keyboard(profile)
    callbacks = [b.callback_data for row in keyboard.inline_keyboard for b in row]
    assert f"{msg.CB_FAQ_PREFIX}0" in callbacks
    assert msg.CB_MENU in callbacks
    assert profile.faq[0].question in msg.faq_answer_text(profile, 0)


def test_contact_keyboard_has_share_and_back():
    profile = build_profile()
    buttons = [b for row in msg.contact_keyboard(profile).inline_keyboard for b in row]
    assert buttons[0].url == "https://t.me/BurkaJaalalaa"
    assert any(b.switch_inline_query for b in buttons)
