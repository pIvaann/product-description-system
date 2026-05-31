"""
Конфигурация приложения.
Загружает переменные окружения и хранит настройки.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Загружаем переменные из .env файла
load_dotenv()

class Config:
    # Базовые настройки
    PROJECT_NAME = "Генератор описаний товаров по изображениям"
    VERSION = "1.0.0"
    DEBUG = os.getenv("DEBUG", "False").lower() == "true"

    # Пути
    BASE_DIR = Path(__file__).resolve().parent.parent.parent
    UPLOAD_DIR = BASE_DIR / "uploads"

    # Создаем директорию для загрузок, если её нет
    UPLOAD_DIR.mkdir(exist_ok=True)

    # Настройки базы данных
    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        "sqlite:///./products.db"
    )

    # Настройки Redis (для Celery)
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

    # Настройки CORS
    ALLOWED_ORIGINS = [
        "http://localhost:3000",
        "http://localhost:8000",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:8000",
    ]

    # Настройки загрузки файлов
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 МБ
    ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

    # ML модели
    BLIP_MODEL_NAME = "Salesforce/blip-image-captioning-base"
    CLIP_MODEL_NAME = "openai/clip-vit-base-patch32"
    GPT2_MODEL_NAME = "gpt2"

    # Стили описаний на русском
    STYLES = {
        "marketing": "Маркетинговый (продающий текст)",
        "technical": "Технический (характеристики)",
        "seo": "SEO-оптимизированный (для поисковиков)",
        "simple": "Краткий (простое описание)"
    }

config = Config()