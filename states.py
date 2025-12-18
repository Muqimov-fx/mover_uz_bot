from aiogram.fsm.state import State, StatesGroup

class AdminStates(StatesGroup):
    # Kino qo'shish
    waiting_for_movie_code = State()
    waiting_for_movie_title = State()
    waiting_for_movie_content = State()
    
    # Kanal qo'shish
    waiting_for_channel = State()
    
    # Reklama
    waiting_for_broadcast_msg = State()