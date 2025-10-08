# handlers/admin_handlers.py
from aiogram import types, F, Router
from aiogram.filters import Command
import database
import messages
import keyboards
from config import ADMIN_ID, DEFAULT_LANG
from handlers.user_handlers import admin_welcome_edit_states 

admin_router = Router()

def is_admin(user_id: int) -> bool:
    return user_id == ADMIN_ID

@admin_router.message(Command("stats"))
async def stats_handler(message: types.Message):
    user_lang = await database.get_user_lang(message.from_user.id)
    if not is_admin(message.from_user.id):
        await message.answer(messages.MESSAGES[user_lang]["not_allowed"])
        return
    
    stats = await database.get_stats()
    msg = messages.MESSAGES[user_lang]["stats"]
    for count, l in stats:
        lang_name = messages.AVAILABLE_LANGS.get(l, l.upper())
        msg += f"• {lang_name}: {count} sentences\n" # \n is fine here as it's not being rendered as full HTML
    await message.answer(msg)

@admin_router.message(Command("edit_welcome"))
async def edit_welcome_command_handler(message: types.Message):
    user_lang = await database.get_user_lang(message.from_user.id)
    if not is_admin(message.from_user.id):
        await message.answer(messages.MESSAGES[user_lang]["not_allowed"])
        return

    args = message.text.split(maxsplit=2) 
    
    if len(args) < 2:
        keyboard = keyboards.welcome_edit_lang_keyboard("admin_edit_welcome_lang")
        await message.answer(
            messages.MESSAGES[user_lang]["admin_choose_lang_for_welcome_edit"],
            reply_markup=keyboard
        )
        return

    lang_code = args[1].lower()
    if lang_code not in messages.AVAILABLE_LANGS:
        await message.answer(messages.MESSAGES[user_lang]["admin_welcome_edit_invalid_format"])
        return

    if len(args) == 2:
        current_message = await database.get_welcome_message(lang_code)
        lang_name = messages.AVAILABLE_LANGS.get(lang_code, lang_code.upper())
        await message.answer(
            messages.MESSAGES[user_lang]["admin_current_welcome"].format(
                lang_name=lang_name,
                message_text=current_message 
            ),
            parse_mode=types.ParseMode.HTML 
        )
        return

    new_message_text = args[2] 
    
    try:
        await database.set_welcome_message(lang_code, new_message_text)
        lang_name = messages.AVAILABLE_LANGS.get(lang_code, lang_code.upper())
        await message.answer(
            messages.MESSAGES[user_lang]["admin_welcome_edited"].format(lang_name=lang_name)
        )
    except Exception as e:
        print(f"Error updating welcome message for {lang_code}: {e}")
        await message.answer(messages.MESSAGES[user_lang]["unknown_error"])


@admin_router.callback_query(F.data.startswith("admin_edit_welcome_lang:"))
async def admin_select_welcome_lang_callback_handler(callback: types.CallbackQuery):
    selected_lang = callback.data.split(":")[1]
    
    user_lang = await database.get_user_lang(callback.from_user.id)
    if not is_admin(callback.from_user.id):
        await callback.message.edit_text(messages.MESSAGES[user_lang]["not_allowed"])
        await callback.answer()
        return

    lang_name = messages.AVAILABLE_LANGS.get(selected_lang, selected_lang.upper())
    
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text=f"✏️ Edit {lang_name}", callback_data=f"admin_start_edit_welcome:{selected_lang}")],
        [types.InlineKeyboardButton(text=f"👀 View {lang_name}", callback_data=f"admin_view_welcome:{selected_lang}")]
    ])

    await callback.message.edit_text(
        messages.MESSAGES[user_lang]["admin_choose_lang_for_welcome_edit"],
        reply_markup=keyboard
    )
    await callback.answer()

@admin_router.callback_query(F.data.startswith("admin_view_welcome:"))
async def admin_view_welcome_callback_handler(callback: types.CallbackQuery):
    selected_lang = callback.data.split(":")[1]
    user_lang = await database.get_user_lang(callback.from_user.id)

    if not is_admin(callback.from_user.id):
        await callback.message.edit_text(messages.MESSAGES[user_lang]["not_allowed"])
        await callback.answer()
        return

    current_message = await database.get_welcome_message(selected_lang)
    lang_name = messages.AVAILABLE_LANGS.get(selected_lang, selected_lang.upper())

    await callback.message.edit_text(
        messages.MESSAGES[user_lang]["admin_current_welcome"].format(
            lang_name=lang_name,
            message_text=current_message 
        ),
        parse_mode=types.ParseMode.HTML 
    )
    await callback.answer()

@admin_router.callback_query(F.data.startswith("admin_start_edit_welcome:"))
async def admin_start_edit_welcome_callback_handler(callback: types.CallbackQuery):
    selected_lang = callback.data.split(":")[1]
    user_lang = await database.get_user_lang(callback.from_user.id)

    if not is_admin(callback.from_user.id):
        await callback.message.edit_text(messages.MESSAGES[user_lang]["not_allowed"])
        await callback.answer()
        return

    lang_name = messages.AVAILABLE_LANGS.get(selected_lang, selected_lang.upper())

    admin_welcome_edit_states[callback.from_user.id] = selected_lang
    
    await callback.message.edit_text(
        messages.MESSAGES[user_lang]["admin_welcome_edit_prompt"].format(lang_name=lang_name),
        reply_markup=None 
    )
    await callback.answer()

@admin_router.message(
    F.from_user.id.in_(admin_welcome_edit_states), 
    F.text 
)
async def admin_receive_new_welcome_message(message: types.Message):
    user_id = message.from_user.id
    user_lang = await database.get_user_lang(user_id)

    if not is_admin(user_id):
        await message.answer(messages.MESSAGES[user_lang]["not_allowed"])
        return

    lang_to_edit = admin_welcome_edit_states.pop(user_id) 
    new_message_text = message.text 

    try:
        await database.set_welcome_message(lang_to_edit, new_message_text)
        lang_name = messages.AVAILABLE_LANGS.get(lang_to_edit, lang_to_edit.upper())
        await message.answer(
            messages.MESSAGES[user_lang]["admin_welcome_edited"].format(lang_name=lang_name)
        )
    except Exception as e:
        print(f"Error updating welcome message for {lang_to_edit}: {e}")
        await message.answer(messages.MESSAGES[user_lang]["unknown_error"])