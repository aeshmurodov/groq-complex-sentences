# messages.py
import re

def escape_html(text: str) -> str:
    """Escapes HTML special characters in text (like <, >, &) for literal display."""
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def sanitize_html(html_text: str) -> str:
    """
    Sanitizes HTML text to be safe for Telegram ParseMode.HTML.
    - Escapes all HTML entities first.
    - Then unescapes only supported tags.
    - Removes <br> completely; use \n for line breaks.
    """
    if not isinstance(html_text, str):
        html_text = str(html_text)

    # Escape generic HTML entities
    html_text = html_text.replace('&', '&amp;')
    html_text = html_text.replace('<', '&lt;')
    html_text = html_text.replace('>', '&gt;')

    # Telegram supported tags
    supported_tags = [
        r'<b>', r'</b>', r'<i>', r'</i>', r'<u>', r'</u>',
        r'<s>', r'</s>', r'<strike>', r'</strike>', r'<del>', r'</del>',
        r'<strong>', r'</strong>', r'<em>', r'</em>', r'<ins>', r'</ins>',
        r'<spoiler>', r'</spoiler>', r'<code>', r'</code>',
        r'<pre>', r'</pre>', r'<blockquote>', r'</blockquote>',
        r'<a href="[^"]+">', r'</a>', r'<tg-spoiler>', r'</tg-spoiler>'
    ]

    # Unescape only supported tags
    for tag in supported_tags:
        if '<a href=' in tag:
            html_text = re.sub(r'&lt;a href="([^"]*)"&gt;', r'<a href="\1">', html_text)
            html_text = html_text.replace('&lt;/a&gt;', '</a>')
        else:
            html_text = html_text.replace(tag.replace('<', '&lt;').replace('>', '&gt;'), tag)

    # Remove any leftover <br> entirely
    html_text = re.sub(r'&lt;br\s*/?&gt;', '', html_text, flags=re.IGNORECASE)

    return html_text

DEFAULT_LANG = "en"
AVAILABLE_LANGS = {
    "en": "English",
    "ru": "Русский"
}

# ALL STATIC STRINGS IN MESSAGES DICTIONARY NOW USE HTML TAGS
# Using \n for line breaks here is fine as these strings are directly passed
# to message.answer/edit_text which has parse_mode=HTML, and the '\n'
# is treated as a simple newline, not a <br/>, UNLESS you explicitly
# sanitize it first, which we are doing for Groq output.
# For manual static messages, if you want <br/>, you must put <br/>.
# For simplicity, I'm keeping '\n' in static messages where it gives a logical break,
# as Telegram's HTML parser often handles raw newlines within an overall HTML context
# better than Groq's inconsistent <br> output.
MESSAGES = {
    "en": {
        "help": "📘 Just send a sentence. I'll detect:\n- Independent/Dependent clauses\n- Conjunctions\n- Final verdict: Complex or Compound.",
        "analyzing": "🔎 Analyzing your sentence...",
        "stats": "📊 Statistics:\n",
        "choose_lang": "🌐 Please choose your preferred language:",
        "lang_set": "✅ Language set to <b>{lang_name}</b>.",
        "not_allowed": "⛔ You are not allowed to use this command.",
        "admin_welcome_edit_prompt": "📝 Please send the new welcome message for <b>{lang_name}</b>. "
                                     "Remember to use HTML for formatting. Example:\n"
                                     "<code>/edit_welcome en Hello world! Use &lt;b&gt;bold&lt;/b&gt; text.</code>",
        "admin_welcome_edited": "✅ Welcome message for <b>{lang_name}</b> has been updated.",
        "admin_welcome_edit_invalid_format": "❌ Invalid format. Use: <code>/edit_welcome [lang_code] [new_message]</code>",
        "admin_current_welcome": "Current welcome message for <b>{lang_name}</b>:\n\n{message_text}",
        "admin_choose_lang_for_welcome_edit": "🌐 Please choose the language for which you want to edit the welcome message or view its current value:",
        "unknown_error": "An unknown error occurred. Please try again later.",
        "analyze_button_text": "✨ Analyze this sentence",
        "analyze_another_button_text": "🔄 Analyze another", # New button text
        "echo_with_analyze": "You sent: <code>{sentence}</code>\n\n<i>Press the button below to analyze it.</i>",
        'cancel_button_text': "❌ Cancel", # New cancel button text
        "prompt_for_new_sentence": "📝 Please send the sentence you want to analyze now. You can also <b>Cancel</b>.", # New configurable prompt

    },
    "ru": {
        "cancel_button_text": "❌ Отменить", # New cancel button text
        "help": "📘 Просто отправь предложение. Я определю:\n- Главные/придаточные части\n- Союзы\n- Итог: Сложное или Сложносочинённое.",
        "analyzing": "🔎 Анализирую предложение...",
        "stats": "📊 Статистика:\n",
        "choose_lang": "🌐 Пожалуйста, выберите предпочтительный язык:",
        "lang_set": "✅ Язык установлен на <b>{lang_name}</b>.",
        "not_allowed": "⛔ Вам запрещено использовать эту команду.",
        "admin_welcome_edit_prompt": "📝 Пожалуйста, отправьте новое приветственное сообщение для <b>{lang_name}</b>. "
                                     "Используйте HTML для форматирования. Пример:\n"
                                     "<code>/edit_welcome ru Привет мир! Используйте &lt;b&gt;жирный&lt;/b&gt; текст.</code>",
        "admin_welcome_edited": "✅ Приветственное сообщение для <b>{lang_name}</b> обновлено.",
        "admin_welcome_edit_invalid_format": "❌ Неверный формат. Используйте: <code>/edit_welcome [код_языка] [новое_сообщение]</code>",
        "admin_current_welcome": "Текущее приветственное сообщение для <b>{lang_name}</b>:\n\n{message_text}",
        "admin_choose_lang_for_welcome_edit": "🌐 Пожалуйста, выберите язык, для которого вы хотите отредактировать приветственное сообщение или просмотреть его текущее значение:",
        "unknown_error": "Произошла неизвестная ошибка. Пожалуйста, попробуйте позже.",
        "analyze_button_text": "✨ Проанализировать предложение",
        "analyze_another_button_text": "🔄 Проанализировать другое", # New button text
        "prompt_for_new_sentence": "📝 Пожалуйста, отправьте предложение для анализа. Вы также можете <b>Отменить</b>.", # New configurable prompt
        "echo_with_analyze": "Вы отправили: <code>{sentence}</code>\n\n<i>Нажмите кнопку ниже, чтобы проанализировать.</i>",
    },
}

# DEFAULT_WELCOME_MESSAGES are defined using HTML tags
DEFAULT_WELCOME_MESSAGES = {
    "en": "👋 Hi! I analyze if your sentence is <b>Complex</b> or <b>Compound</b>. "
          "Send /help for more info or /language to change my language.",
    "ru": "👋 Привет! Я анализирую, является ли ваше предложение <b>Сложным</b> или <b>Сложносочинённым</b>. "
          "Отправь /help для информации или /language чтобы сменить язык.",
}