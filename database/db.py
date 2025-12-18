import aiosqlite
from config import config

class Database:
    def __init__(self):
        self.db_path = config.DB_NAME

    async def create_tables(self):
        async with aiosqlite.connect(self.db_path) as db:
            with open("database/schema.sql", "r") as f:
                await db.executescript(f.read())
            await db.commit()

    # --- User Methods ---
    async def add_user(self, telegram_id, full_name):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "INSERT OR IGNORE INTO users (telegram_id, full_name) VALUES (?, ?)",
                (telegram_id, full_name)
            )
            await db.commit()

    async def get_all_users_id(self):
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT telegram_id FROM users") as cursor:
                return await cursor.fetchall()

    async def get_stats(self):
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT COUNT(*) FROM users") as cursor:
                users = await cursor.fetchone()
            async with db.execute("SELECT COUNT(*) FROM movies") as cursor:
                movies = await cursor.fetchone()
            return users[0], movies[0]

    # --- Channel Methods ---
    async def add_channel(self, channel_id, title, username):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "INSERT OR REPLACE INTO channels (channel_id, title, username) VALUES (?, ?, ?)",
                (channel_id, title, username)
            )
            await db.commit()

    async def get_mandatory_channels(self):
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM channels WHERE is_active = 1") as cursor:
                return await cursor.fetchall()

    async def delete_channel(self, channel_id):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("DELETE FROM channels WHERE channel_id = ?", (channel_id,))
            await db.commit()

    # --- Movie Methods ---
    async def add_movie(self, code, title):
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "INSERT INTO movies (code, title) VALUES (?, ?)",
                (code, title)
            )
            await db.commit()
            return cursor.lastrowid

    async def add_movie_part(self, movie_id, channel_id, message_id, label):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "INSERT INTO movie_parts (movie_id, channel_id, message_id, label) VALUES (?, ?, ?, ?)",
                (movie_id, channel_id, message_id, label)
            )
            await db.commit()

    async def get_movie_by_code(self, code):
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM movies WHERE code = ?", (code,)) as cursor:
                return await cursor.fetchone()

    async def get_movie_parts(self, movie_id):
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM movie_parts WHERE movie_id = ? ORDER BY id ASC", (movie_id,)) as cursor:
                return await cursor.fetchall()
    
    async def get_part_by_id(self, part_id):
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM movie_parts WHERE id = ?", (part_id,)) as cursor:
                return await cursor.fetchone()

db = Database()