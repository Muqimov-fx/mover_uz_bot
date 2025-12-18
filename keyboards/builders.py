from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

def get_subscription_keyboard(channels):
    builder = InlineKeyboardBuilder()
    for ch in channels:
        if ch['username']:
            url = f"https://t.me/{ch['username']}"
        else:
            # Username yo'q bo'lsa, ID orqali link yasaymiz
            chat_id_str = str(ch['channel_id']).replace("-100", "")
            url = f"https://t.me/c/{chat_id_str}/1"
            
        builder.button(text=f"📢 {ch['title']}", url=url)
    
    builder.button(text="✅ Obunani tekshirish", callback_data="check_subs")
    builder.adjust(1)
    return builder.as_markup()

def get_movie_parts_keyboard(parts):
    builder = InlineKeyboardBuilder()
    for part in parts:
        builder.button(text=f"🎬 {part['label']}", callback_data=f"get_part:{part['id']}")
    builder.adjust(2) 
    return builder.as_markup()

def get_admin_menu():
    builder = InlineKeyboardBuilder()
    builder.button(text="🎬 Kino qo'shish", callback_data="admin_add_movie")
    builder.button(text="📢 Kanallar", callback_data="admin_channels")
    builder.button(text="✉️ Reklama", callback_data="admin_broadcast")
    builder.button(text="📊 Statistika", callback_data="admin_stats")
    builder.adjust(2)
    return builder.as_markup()

def get_channels_management_keyboard(channels):
    builder = InlineKeyboardBuilder()
    for ch in channels:
        builder.button(text=f"❌ O'chirish: {ch['title']}", callback_data=f"del_channel:{ch['channel_id']}")
    
    builder.button(text="➕ Kanal qo'shish", callback_data="admin_add_new_channel")
    builder.button(text="🔙 Orqaga", callback_data="admin_back_main")
    builder.adjust(1)
    return builder.as_markup()

def get_stop_adding_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Tugatish (Saqlash)", callback_data="finish_movie")]
    ])