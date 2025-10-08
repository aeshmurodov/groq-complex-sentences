# keyboards.py
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from messages import AVAILABLE_LANGS, MESSAGES

def language_selection_keyboard() -> InlineKeyboardMarkup:
    """Creates an inline keyboard for language selection."""
    buttons = []
    for lang_code, lang_name in AVAILABLE_LANGS.items():
        buttons.append([InlineKeyboardButton(text=lang_name, callback_data=f"set_lang:{lang_code}")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def welcome_edit_lang_keyboard(action_prefix: str) -> InlineKeyboardMarkup:
    """Creates an inline keyboard for selecting language for welcome message editing/viewing."""
    buttons = []
    for lang_code, lang_name in AVAILABLE_LANGS.items():
        buttons.append([InlineKeyboardButton(text=lang_name, callback_data=f"{action_prefix}:{lang_code}")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def analyze_button_keyboard(message_id: int, user_lang: str) -> InlineKeyboardMarkup:
    """Creates an inline keyboard with an 'Analyze this sentence' button."""
    analyze_text = MESSAGES.get(user_lang, MESSAGES["en"])["analyze_button_text"]
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=analyze_text, callback_data=f"analyze_sentence:{message_id}")]
    ])

def analyze_another_button_keyboard(user_lang: str) -> InlineKeyboardMarkup:
    """Creates an inline keyboard with an 'Analyze another' button."""
    analyze_another_text = MESSAGES.get(user_lang, MESSAGES["en"])["analyze_another_button_text"]
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=analyze_another_text, callback_data="analyze_another_prompt")]
    ])

def prompt_with_cancel_keyboard(user_lang: str) -> InlineKeyboardMarkup:
    """Creates an inline keyboard with a 'Cancel' button for the sentence prompt."""
    cancel_text = MESSAGES.get(user_lang, MESSAGES["en"])["cancel_button_text"]
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=cancel_text, callback_data="cancel_sentence_prompt")]
    ])