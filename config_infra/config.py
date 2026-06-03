# 📄 config.pyconfig  — env vars, settings

# config.py
from dotenv import load_dotenv
import os

load_dotenv()
DATABASE_URL = "postgresql+psycopg2://postgres:root@localhost:5432/store_intelligence"


# DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./store_intelligence.db")
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")