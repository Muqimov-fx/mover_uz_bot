import os
from dotenv import load_dotenv
from dataclasses import dataclass

load_dotenv()

@dataclass
class Config:
    BOT_TOKEN: str
    ADMIN_IDS: list[int]
    DB_NAME: str

config = Config(
    BOT_TOKEN=os.getenv("BOT_TOKEN"),
    ADMIN_IDS=[int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip()],
    DB_NAME=os.getenv("DB_NAME", "moviebot.db"),
)