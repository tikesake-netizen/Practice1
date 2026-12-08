
import os
from dotenv import load_dotenv

load_dotenv()

# Game settings
WIDTH = 800
HEIGHT = 650
CELL_SIZE = 20

GAME_WIDTH = 600
GAME_HEIGHT = 600
GAME_LEFT = 100
GAME_TOP = 40

FPS = 60

# Database settings
DB_NAME = "snake_game_db"
DB_USER = "postgres"
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = "localhost"
DB_PORT = "5432"
