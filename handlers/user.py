from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart
from database.db import db
from keyboards.builders import get_movie_parts_keyboard

router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message):
    await db.add_user(message.from_user.id, message.from_user.full_name)
    await message.answer(
        "👋 <b>Assalomu alaykum!</b>\n\n"
        "🎬 Kino ko'rish uchun kino kodini yuboring:",
        parse_mode="HTML"
    )

@router.callback_query(F.data == "check_subs")
async def check_subs_btn(call: CallbackQuery):
    await call.message.delete()
    await call.message.answer("✅ Obuna tasdiqlandi! Kino kodini yuboring:")

@router.callback_query(F.data.startswith("get_part:"))
async def send_movie_part(call: CallbackQuery, bot: Bot):
    part_id = int(call.data.split(":")[1])
    part = await db.get_part_by_id(part_id)
    
    if not part:
        await call.answer("⚠️ Kino topilmadi.", show_alert=True)
        return

    try:
        await bot.forward_message(
            chat_id=call.from_user.id,
            from_chat_id=part['channel_id'],
            message_id=part['message_id']
        )
    except Exception:
        await call.answer("⚠️ Kanalda fayl o'chirilgan bo'lishi mumkin.", show_alert=True)

@router.message()
async def search_movie(message: Message):
    code = message.text.strip()
    movie = await db.get_movie_by_code(code)
    
    if not movie:
        await message.answer("⚠️ Bunday kodli kino topilmadi. Qayta urinib ko'ring.")
        return

    parts = await db.get_movie_parts(movie['id'])
    
    if not parts:
        await message.answer("⚠️ Kino bor, lekin fayllar yuklanmagan.")
        return

    if len(parts) == 1:
        try:
            await message.forward(
                chat_id=message.chat.id,
                from_chat_id=parts[0]['channel_id'],
                message_id=parts[0]['message_id']
            )
            await message.answer(f"🎬 {movie['title']}")
        except Exception:
            await message.answer("⚠️ Xatolik: Faylni forward qilib bo'lmadi.")
    else:
        await message.answer(
            f"🎬 <b>{movie['title']}</b>\n\nQismlarni tanlang:",
            reply_markup=get_movie_parts_keyboard(parts),
            parse_mode="HTML"
        )