# database.py
import aiosqlite
from datetime import datetime
from config import DB_PATH, DEFAULT_LANG
from messages import DEFAULT_WELCOME_MESSAGES # Removed escape_markdown_v2 import

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
        CREATE TABLE IF NOT EXISTS sentences (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            username TEXT,
            lang TEXT,
            sentence TEXT,
            analysis TEXT,
            created_at TIMESTAMP
        )
        """)
        await db.execute("""
        CREATE TABLE IF NOT EXISTS user_settings (
            user_id INTEGER PRIMARY KEY,
            lang TEXT DEFAULT 'en'
        )
        """)
        await db.execute("""
        CREATE TABLE IF NOT EXISTS bot_settings (
            setting_name TEXT,
            lang TEXT,
            setting_value TEXT,
            PRIMARY KEY (setting_name, lang)
        )
        """)
        # Initialize default welcome messages if they don't exist
        for lang_code, default_message in DEFAULT_WELCOME_MESSAGES.items():
            # Store default messages as raw HTML, no escaping needed here as HTML is more forgiving
            await db.execute(
                "INSERT OR IGNORE INTO bot_settings (setting_name, lang, setting_value) VALUES (?, ?, ?)",
                ("welcome_message", lang_code, default_message)
            )
        await db.commit()

async def get_cached(sentence: str) -> str | None:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT analysis FROM sentences WHERE sentence = ?", (sentence,)) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else None

async def save_sentence(user_id: int, username: str | None, lang: str, sentence: str, analysis: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            INSERT INTO sentences (user_id, username, lang, sentence, analysis, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user_id, username, lang, sentence, analysis, datetime.utcnow()))
        await db.commit()

async def get_stats() -> list[tuple[int, str]]:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT COUNT(*), lang FROM sentences GROUP BY lang") as cursor:
            rows = await cursor.fetchall()
            return rows

async def get_user_lang(user_id: int) -> str:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT lang FROM user_settings WHERE user_id = ?", (user_id,)) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else DEFAULT_LANG

async def set_user_lang(user_id: int, lang: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR REPLACE INTO user_settings (user_id, lang) VALUES (?, ?)",
            (user_id, lang)
        )
        await db.commit()

async def get_welcome_message(lang: str) -> str:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT setting_value FROM bot_settings WHERE setting_name = 'welcome_message' AND lang = ?",
            (lang,)
        ) as cursor:
            row = await cursor.fetchone()
            # If not found, fall back to DEFAULT_WELCOME_MESSAGES. No escaping needed as they are HTML-formatted.
            return row[0] if row else DEFAULT_WELCOME_MESSAGES.get(lang, DEFAULT_WELCOME_MESSAGES[DEFAULT_LANG])

async def set_welcome_message(lang: str, message_text: str) -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        # Admin provides HTML text directly. Store as is.
        await db.execute(
            "INSERT OR REPLACE INTO bot_settings (setting_name, lang, setting_value) VALUES (?, ?, ?)",
            ("welcome_message", lang, message_text)
        )
        await db.commit()