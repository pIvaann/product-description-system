"""
Эндпоинт для проверки работоспособности.
"""
from fastapi import APIRouter

router = APIRouter()

@router.get("/health", summary="Проверка состояния сервера")
async def health_check():
    """
    Проверка статуса API.

    Returns:
        - status: состояние сервера
        - message: сообщение о работе
        - timestamp: время проверки
    """
    from datetime import datetime

    return {
        "status": "healthy",
        "message": "Сервер работает нормально",
        "timestamp": datetime.now().isoformat()
    }

@router.get("/", summary="Главная страница API")
async def root():
    """
    Корневой эндпоинт с информацией о доступных методах.
    """
    return {
        "name": "Генератор описаний товаров по изображениям",
        "version": "1.0.0",
        "description": "Автоматическое создание описаний товаров на основе фотографий",
        "endpoints": {
            "upload": {
                "url": "/api/upload",
                "method": "POST",
                "description": "Загрузить изображение и начать обработку"
            },
            "result": {
                "url": "/api/result/{task_id}",
                "method": "GET",
                "description": "Получить результат обработки"
            },
            "health": {
                "url": "/api/health",
                "method": "GET",
                "description": "Проверить состояние сервера"
            },
            "docs": {
                "url": "/docs",
                "description": "Интерактивная документация (Swagger UI)"
            }
        },
        "styles": {
            "marketing": "Маркетинговый - продающий текст",
            "technical": "Технический - характеристики и спецификации",
            "seo": "SEO-оптимизированный - для поисковиков",
            "simple": "Краткий - короткое и простое описание"
        }
    }