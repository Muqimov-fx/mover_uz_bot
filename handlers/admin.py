import asyncio
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from config import config
from states import AdminStates
from database.db import db
from keyboards.builders import (
    get_admin_menu, 
    get_stop_adding_keyboard, 
    get_channels_management_keyboard
)

router = Router()

router.message.filter(F.from_user.id.in_(config.ADMIN_IDS))
router.callback_query.filter(F.from_user.id.in_(config.ADMIN_IDS))

@router.message(Command("admin"))
async def admin_start(message: Message):
    await message.answer("👨‍💼 Admin panel:", reply_markup=get_admin_menu())

@router.callback_query(F.data == "admin_back_main")
async def back_to_main(call: CallbackQuery, state: FSMContext):
    await state.clear()
    await call.message.edit_text("👨‍💼 Admin panel:", reply_markup=get_admin_menu())

# --- KINO QO'SHISH ---
@router.callback_query(F.data == "admin_add_movie")
async def start_add_movie(call: CallbackQuery, state: FSMContext):
    await call.message.edit_text("🎬 Kino kodini kiriting (masalan: 77):")
    await state.set_state(AdminStates.waiting_for_movie_code)

@router.message(AdminStates.waiting_for_movie_code)
async def set_movie_code(message: Message, state: FSMContext):
    code = message.text.strip()
    existing = await db.get_movie_by_code(code)
    if existing:
        await message.answer("⚠️ Bu kod band! Boshqa kod yozing:")
        return
    
    await state.update_data(code=code)
    await message.answer("📝 Kino nomini yuboring:")
    await state.set_state(AdminStates.waiting_for_movie_title)

@router.message(AdminStates.waiting_for_movie_title)
async def set_movie_title(message: Message, state: FSMContext):
    title = message.text.strip()
    data = await state.get_data()
    
    movie_id = await db.add_movie(data['code'], title)
    await state.update_data(movie_id=movie_id)
    
    await message.answer(
        "📂 <b>Kino yaratildi!</b>\n\n"
        "Endi kinoni (video faylni) kanaldan shu yerga <b>FORWARD</b> qiling.\n"
        "Agar kino ko'p qismli bo'lsa, ketma-ket tashlang.",
        parse_mode="HTML",
        reply_markup=get_stop_adding_keyboard()
    )
    await state.set_state(AdminStates.waiting_for_movie_content)

@router.message(AdminStates.waiting_for_movie_content)
async def add_movie_part(message: Message, state: FSMContext):
    if not message.forward_from_chat:
        await message.answer("⚠️ Iltimos, xabarni KANALdan forward qiling! ID aniqlanmadi.")
        return

    data = await state.get_data()
    movie_id = data['movie_id']
    channel_id = message.forward_from_chat.id
    msg_id = message.forward_from_message_id
    
    parts = await db.get_movie_parts(movie_id)
    count = len(parts) + 1
    label = f"{count}-qism"
    
    await db.add_movie_part(movie_id, channel_id, msg_id, label)
    await message.answer(f"✅ {label} saqlandi! Yana yuboring yoki tugatishni bosing.", reply_markup=get_stop_adding_keyboard())

@router.callback_query(F.data == "finish_movie", AdminStates.waiting_for_movie_content)
async def finish_movie(call: CallbackQuery, state: FSMContext):
    await state.clear()
    await call.message.edit_text("✅ Kino muvaffaqiyatli saqlandi!", reply_markup=get_admin_menu())

# --- KANALLAR ---
@router.callback_query(F.data == "admin_channels")
async def manage_channels(call: CallbackQuery):
    channels = await db.get_mandatory_channels()
    text = "📢 <b>Ulangan kanallar ro'yxati:</b>\n\n"
    if not channels:
        text += "Hozircha kanallar yo'q."
    
    await call.message.edit_text(text, reply_markup=get_channels_management_keyboard(channels), parse_mode="HTML")

@router.callback_query(F.data == "admin_add_new_channel")
async def ask_channel_source(call: CallbackQuery, state: FSMContext):
    await call.message.edit_text(
        "📢 <b>Kanal qo'shish:</b>\n\n"
        "1. Botni kanalingizga <b>ADMIN</b> qiling.\n"
        "2. Keyin kanalning <b>Username</b> (@kanal) yoki <b>ID</b> sini (-100...) yuboring.",
        parse_mode="HTML"
    )
    await state.set_state(AdminStates.waiting_for_channel)

@router.message(AdminStates.waiting_for_channel)
async def save_channel(message: Message, state: FSMContext):
    target = message.text.strip()
    try:
        chat = await message.bot.get_chat(chat_id=target)
        if chat.type not in ['channel', 'supergroup']:
            await message.answer("⚠️ Bu kanal emas.")
            return

        await db.add_channel(chat.id, chat.title, chat.username)
        await message.answer(f"✅ <b>{chat.title}</b> qo'shildi!", parse_mode="HTML")
        await state.clear()
        await message.answer("Admin panel:", reply_markup=get_admin_menu())
        
    except Exception as e:
        await message.answer(f"⚠️ Xatolik: Bot kanalda admin emas yoki ID noto'g'ri.\nError: {e}")

@router.callback_query(F.data.startswith("del_channel:"))
async def delete_channel_handler(call: CallbackQuery):
    channel_id = int(call.data.split(":")[1])
    await db.delete_channel(channel_id)
    await call.answer("🗑 Kanal o'chirildi!", show_alert=True)
    await manage_channels(call)

# --- REKLAMA ---
@router.callback_query(F.data == "admin_broadcast")
async def start_broadcast(call: CallbackQuery, state: FSMContext):
    await call.message.edit_text("✉️ Reklama xabarini yuboring (Rasm, Video, Text, Ovoz):")
    await state.set_state(AdminStates.waiting_for_broadcast_msg)

@router.message(AdminStates.waiting_for_broadcast_msg)
async def process_broadcast(message: Message, state: FSMContext):
    users = await db.get_all_users_id()
    
    status_msg = await message.answer(f"🚀 Yuborish boshlandi... (Jami: {len(users)})")
    
    count = 0
    blocked = 0
    
    for row in users:
        user_id = row['telegram_id']
        try:
            await message.copy_to(chat_id=user_id)
            count += 1
            await asyncio.sleep(0.05)
        except Exception:
            blocked += 1
            
    await status_msg.edit_text(
        f"✅ <b>Reklama tugadi!</b>\n\n"
        f"🟢 Yetib bordi: {count}\n"
        f"🔴 Bloklangan/Xato: {blocked}",
        parse_mode="HTML"
    )
    await state.clear()
    await message.answer("Admin panel:", reply_markup=get_admin_menu())

@router.callback_query(F.data == "admin_stats")
async def show_stats(call: CallbackQuery):
    users, movies = await db.get_stats()
    await call.answer(f"📊 Statistika:\n\n👤 Foydalanuvchilar: {users}\n🎬 Kinolar: {movies}", show_alert=True)