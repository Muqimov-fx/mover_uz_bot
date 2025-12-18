from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from typing import Callable, Dict, Any, Awaitable
from database.db import db
from keyboards.builders import get_subscription_keyboard
from config import config

class SubscriptionMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message | CallbackQuery,
        data: Dict[str, Any]
    ) -> Any:
        
        user = data.get("event_from_user")
        if not user:
            return await handler(event, data)
        
        # Adminlarga tekshiruv shart emas
        if user.id in config.ADMIN_IDS:
             return await handler(event, data)

        # /start bosilganda tekshirmaymiz (user bazaga tushishi uchun)
        if isinstance(event, Message) and event.text == "/start":
             return await handler(event, data)
        
        channels = await db.get_mandatory_channels()
        if not channels:
            return await handler(event, data)

        not_subbed = []
        bot = data['bot']
        
        for ch in channels:
            try:
                member = await bot.get_chat_member(chat_id=ch['channel_id'], user_id=user.id)
                if member.status in ['left', 'kicked']:
                    not_subbed.append(ch)
            except Exception:
                continue

        if not_subbed:
            kb = get_subscription_keyboard(not_subbed)
            text = "⚠️ <b>Botdan to'liq foydalanish uchun quyidagi kanallarga obuna bo'ling!</b>"
            
            if isinstance(event, Message):
                await event.answer(text, reply_markup=kb, parse_mode="HTML")
            else:
                await event.answer("⚠️ Avval kanallarga obuna bo'ling!", show_alert=True)
                # Xabarni yangilashga urinish
                try:
                    await event.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
                except:
                    pass
            return 
            
        return await handler(event, data)