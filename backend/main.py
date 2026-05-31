import os
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
import uvicorn

from app.core.config import config
from app.core.database import engine, Base
from app.api.routes import health, upload, auth, history, settings

from app.models import User, GenerationHistory, UserSettings, Task, Product
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Генератор описаний товаров по изображениям",
    version="2.0.0",
    description="Личный кабинет, история, несколько фото, редактирование"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключаем статическую раздачу файлов из папки uploads
uploads_dir = config.UPLOAD_DIR
if not os.path.exists(uploads_dir):
    os.makedirs(uploads_dir)
app.mount("/uploads", StaticFiles(directory=str(uploads_dir)), name="uploads")

app.include_router(health.router, prefix="/api", tags=["Здоровье"])
app.include_router(upload.router, prefix="/api", tags=["Загрузка"])
app.include_router(auth.router, prefix="/api", tags=["Авторизация"])
app.include_router(history.router, prefix="/api", tags=["История"])
app.include_router(settings.router, prefix="/api", tags=["Настройки"])

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"detail": f"Ошибка: {str(exc)}"}
    )

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=config.DEBUG)

# http://localhost:8000/docs
# cd C:\Users\ivann\OneDrive\Рабочий стол\учебба\диплом\DIPLOME\frontend\src
# npm start