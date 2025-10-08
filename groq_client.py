# groq_client.py
from groq import AsyncGroq
import database
from messages import sanitize_html # Import the new sanitize_html function
from config import GROQ_API_KEY 

client = AsyncGroq(api_key=GROQ_API_KEY)

async def analyze_sentence(sentence: str, lang: str = "en", user_id: int = 0, username: str | None = None) -> str:
    cached_analysis = await database.get_cached(sentence)
    if cached_analysis:
        if user_id != 0: 
            await database.save_sentence(user_id=user_id, username=username, lang=lang, sentence=sentence, analysis=cached_analysis)
        # Sanitize cached analysis before returning
        return sanitize_html(cached_analysis)

    if lang == "ru":
        prompt = f"""
Вы – эксперт по синтаксису. Пользователь даёт предложение.
1. Определите: сложное (complex) или сложносочинённое (compound).
2. Объясните шаг за шагом (главные/придаточные части, союзы и т.д.).
3. Дайте итоговое заключение.
4. Отформатируйте свой ответ, используя *ТОЛЬКО* HTML-теги, поддерживаемые Telegram (например, <b>, <i>, <u>, <s>, <code>, <pre>, <blockquote>, <a href="...">). Используй \n для переноса строки. Убедитесь, что все теги корректно закрыты.

Предложение: "{sentence}"
"""
    else: # Default to English
        prompt = f"""
You are a syntax expert. The user provides an English sentence.
1. Decide if it is COMPLEX or COMPOUND.
2. Explain step by step (independent/dependent clauses, conjunctions, etc).
3. Provide final verdict.
4. Format your output using *ONLY* HTML tags supported by Telegram (e.g., <b>, <i>, <u>, <s>, <code>, <pre>, <a>). Use \n for line breaks. Ensure all tags are correctly closed.

Sentence: "{sentence}"
"""
    try:
        response = await client.chat.completions.create(
            model="openai/gpt-oss-120b", 
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7 
        )
        
        raw_analysis = response.choices[0].message.content

        # Save raw analysis to database
        await database.save_sentence(user_id=user_id, username=username, lang=lang, sentence=sentence, analysis=raw_analysis)
        
        # Sanitize Groq's output before returning it for Telegram
        return sanitize_html(raw_analysis)
    except Exception as e:
        print(f"Error calling Groq API: {e}")
        return "An error occurred while analyzing the sentence. Please try again later."