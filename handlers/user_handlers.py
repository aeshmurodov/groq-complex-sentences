# handlers/user_handlers.py
from aiogram import types, F, Router
from aiogram.filters import CommandStart, Command
import database
import messages
import keyboards
import groq_client
from config import DEFAULT_LANG

user_router = Router()

admin_welcome_edit_states = {} # Still used by admin_handlers

# New in-memory state to track if a user is awaiting a sentence, and the message_id of the prompt
# Format: {user_id: prompt_message_id}
user_awaiting_sentence_state = {}

async def get_user_language(user_id: int) -> str:
    """Helper to get user's language, falling back to default if not set."""
    return await database.get_user_lang(user_id)

@user_router.message(CommandStart())                           
async def start_handler(message: types.Message):
    user_lang = await get_user_language(message.from_user.id)
    welcome_msg = await database.get_welcome_message(user_lang)
    await message.answer(welcome_msg) # Default parse_mode (HTML) from Bot properties

@user_router.message(Command("help"))
async def help_handler(message: types.Message):
    user_lang = await get_user_language(message.from_user.id)
    await message.answer(messages.MESSAGES[user_lang]["help"])

@user_router.message(Command("language"))
async def language_handler(message: types.Message):
    user_lang = await get_user_language(message.from_user.id)
    keyboard = keyboards.language_selection_keyboard()
    await message.answer(messages.MESSAGES[user_lang]["choose_lang"], reply_markup=keyboard)

@user_router.callback_query(F.data.startswith("set_lang:"))
async def set_language_callback_handler(callback: types.CallbackQuery):
    selected_lang = callback.data.split(":")[1]
    await database.set_user_lang(callback.from_user.id, selected_lang)
    
    raw_lang_name = messages.AVAILABLE_LANGS.get(selected_lang, selected_lang.upper())
    
    confirmation_lang_msg = messages.MESSAGES.get(selected_lang, messages.MESSAGES[DEFAULT_LANG])
    
    await callback.message.edit_text(
        confirmation_lang_msg["lang_set"].format(lang_name=raw_lang_name) 
    )
    await callback.answer()

@user_router.callback_query(F.data.startswith("analyze_sentence:"))
async def analyze_sentence_callback_handler(callback: types.CallbackQuery):
    # This handler processes the initial "Analyze this sentence" button click
    message_to_analyze_id = int(callback.data.split(":")[1])
    user_id = callback.from_user.id
    user_lang = await get_user_language(user_id)

    sentence_text = callback.message.text # Original message text
    
    if not sentence_text:
        await callback.answer("Could not retrieve sentence text.", show_alert=True)
        return

    await callback.message.edit_text(
        messages.MESSAGES[user_lang]["analyzing"], 
        reply_markup=None # Remove the "Analyze" button
    )

    username = callback.from_user.username if callback.from_user.username else f"id_{user_id}"
    analysis = await groq_client.analyze_sentence(
        sentence_text, 
        lang=user_lang, 
        user_id=user_id, 
        username=username
    )
    
    # Add "Analyze another" button to the final analysis
    analyze_another_keyboard = keyboards.analyze_another_button_keyboard(user_lang)
    await callback.message.edit_text(analysis, reply_markup=analyze_another_keyboard)
    await callback.answer()

@user_router.callback_query(F.data == "analyze_another_prompt")
async def analyze_another_callback_handler(callback: types.CallbackQuery):
    # This handler processes the "Analyze another" button click
    user_id = callback.from_user.id
    user_lang = await get_user_language(user_id)

    # Send a *new* message with the prompt for a new sentence and a cancel button
    prompt_keyboard = keyboards.prompt_with_cancel_keyboard(user_lang)
    prompt_message = await callback.message.answer(
        messages.MESSAGES[user_lang]["prompt_for_new_sentence"],
        reply_markup=prompt_keyboard
    )
    
    # Store the prompt's message_id to allow editing it later if canceled or a sentence is provided
    user_awaiting_sentence_state[user_id] = prompt_message.message_id
    
    await callback.answer("Ready for your next sentence!")
    
    # Do NOT edit the previous analysis message. It remains with its "Analyze another" button.

@user_router.callback_query(F.data == "cancel_sentence_prompt")
async def cancel_prompt_callback_handler(callback: types.CallbackQuery):
    # This handler processes the "Cancel" button click
    user_id = callback.from_user.id
    user_lang = await get_user_language(user_id)

    if user_id in user_awaiting_sentence_state:
        # Clear the state
        user_awaiting_sentence_state.pop(user_id)
        
        # Edit the prompt message to indicate cancellation
        await callback.message.edit_text(
            messages.MESSAGES[user_lang]["new_sentence_prompt_cancelled"],
            reply_markup=None # Remove the cancel button
        )
        await callback.answer("Canceled!")
    else:
        # Should not happen if state management is correct, but good for robustness
        await callback.answer("Nothing to cancel.", show_alert=True)
        await callback.message.edit_reply_markup(reply_markup=None)


@user_router.message(F.text) # Only text messages that are not commands
async def handle_sentence_for_button(message: types.Message):
    user_id = message.from_user.id
    user_lang = await get_user_language(user_id)

    if user_id in admin_welcome_edit_states:
        return # Admin is in editing state, this message is for admin_handlers

    if user_id in user_awaiting_sentence_state:
        # User was prompted to send a sentence, so analyze it directly
        prompt_message_id = user_awaiting_sentence_state.pop(user_id) # Clear state
        
        # We received a new message, but we want to edit the *prompt message*
        # which is now effectively the "slot" for the analysis.
        
        # First, acknowledge the new message from the user
        await message.answer(messages.MESSAGES[user_lang]["analyzing"]) # Send 'Analyzing...' in new message
        
        # Then, attempt to delete the previous prompt message, or edit it if deletion fails
        try:
            await message.bot.delete_message(chat_id=message.chat.id, message_id=prompt_message_id)
        except Exception as e:
            print(f"Could not delete prompt message {prompt_message_id}: {e}")
            # If deletion fails (e.g., message too old, or already deleted),
            # edit it to a neutral state or clear content if it still exists.
            try:
                await message.bot.edit_message_text(
                    chat_id=message.chat.id,
                    message_id=prompt_message_id,
                    text="...", # Replace with something minimal
                    reply_markup=None
                )
            except Exception as edit_e:
                print(f"Could not edit prompt message after delete failed: {edit_e}")


        username = message.from_user.username if message.from_user.username else f"id_{user_id}"
        analysis = await groq_client.analyze_sentence(
            message.text, 
            lang=user_lang, 
            user_id=user_id, 
            username=username
        )
        
        analyze_another_keyboard = keyboards.analyze_another_button_keyboard(user_lang)
        # Edit the 'Analyzing...' message that was just sent to display the final analysis
        await message.answer(
            analysis, # Send analysis in a new message
            reply_markup=analyze_another_keyboard
        )
        return

    # If not in awaiting state, treat as spontaneous message
    safe_user_text = messages.escape_html(message.text) 
    keyboard = keyboards.analyze_button_keyboard(message.message_id, user_lang)
    
    await message.answer(
        messages.MESSAGES[user_lang]["echo_with_analyze"].format(sentence=safe_user_text),
        reply_markup=keyboard
    )