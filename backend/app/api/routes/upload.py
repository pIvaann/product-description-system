import os
import uuid
import json
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks, Form, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import aiofiles

from ...core.database import get_db
from ...core.config import config
from ...models.task import Task
from ...models.settings import UserSettings
from ...services.pipeline_service import ProductDescriptionPipeline, task_stages
from .auth import get_current_user
from ...models.user import User

router = APIRouter()

task_results = {}
pipeline = ProductDescriptionPipeline()


async def process_and_save_task(task_id: str, image_paths: list, style: str, db: Session, user_id: int,
                                custom_prompt: str = None, settings: dict = None):
    try:
        task = db.query(Task).filter(Task.task_id == task_id).first()
        if task:
            task.status = "processing"
            db.commit()

        if len(image_paths) == 1:
            result = await pipeline.process_image(
                image_paths[0],
                style,
                custom_prompt=custom_prompt,
                settings=settings,
                generation_id=task_id
            )
        else:
            result = await pipeline.process_multiple_images(
                image_paths,
                style,
                settings=settings,
                generation_id=task_id
            )

        result["image_paths"] = image_paths
        result["image_count"] = len(image_paths)

        if task:
            task.status = result.get("status", "completed")
            task.result = result
            if "error" in result:
                task.error_message = result["error"]
            db.commit()

        task_results[task_id] = result

    except Exception as e:
        print(f"Ошибка в process_and_save_task: {e}")
        if task:
            task.status = "failed"
            task.error_message = str(e)
            db.commit()
        task_results[task_id] = {"error": str(e), "status": "failed"}


@router.post("/upload", response_model=None)
async def upload_image(
        background_tasks: BackgroundTasks,
        files: list[UploadFile] = File(...),
        style: str = Form("marketing"),
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    if not files:
        raise HTTPException(status_code=400, detail="Нет файлов")

    user_settings = db.query(UserSettings).filter(UserSettings.user_id == current_user.id).first()
    custom_prompt = None
    settings_dict = {}

    if user_settings:
        if user_settings.custom_prompt_template and user_settings.custom_prompt_template.strip():
            if len(user_settings.custom_prompt_template.strip()) > 5:
                custom_prompt = user_settings.custom_prompt_template

        settings_dict = {
            "description_length": user_settings.description_length if user_settings.description_length else "medium",
            "tone": user_settings.tone if user_settings.tone else "professional",
            "use_emojis": user_settings.use_emojis if user_settings.use_emojis is not None else 1,
            "use_bullet_points": user_settings.use_bullet_points if user_settings.use_bullet_points is not None else 1,
            "include_colors": user_settings.include_colors if user_settings.include_colors is not None else 1,
            "include_materials": user_settings.include_materials if user_settings.include_materials is not None else 1,
            "include_dimensions": user_settings.include_dimensions if user_settings.include_dimensions is not None else 0,
            "include_brand": user_settings.include_brand if user_settings.include_brand is not None else 0,
            "include_benefits": user_settings.include_benefits if user_settings.include_benefits is not None else 1,
            "include_objects": user_settings.include_objects if user_settings.include_objects is not None else 1,
            "default_style": user_settings.default_style if user_settings.default_style else "marketing"
        }

    task_id = str(uuid.uuid4())
    saved_paths = []

    for i, file in enumerate(files):
        file_extension = os.path.splitext(file.filename)[1].lower()
        if file_extension not in config.ALLOWED_EXTENSIONS:
            raise HTTPException(status_code=400, detail=f"Неподдерживаемый формат: {file.filename}")

        file_path = config.UPLOAD_DIR / f"{task_id}_{i}{file_extension}"

        async with aiofiles.open(file_path, 'wb') as out_file:
            content = await file.read()
            if len(content) > config.MAX_FILE_SIZE:
                raise HTTPException(status_code=400, detail=f"Файл слишком большой: {file.filename}")
            await out_file.write(content)

        saved_paths.append(str(file_path))

    task = Task(
        task_id=task_id,
        image_path=json.dumps(saved_paths),
        style=style,
        status="pending"
    )
    db.add(task)
    db.commit()

    background_tasks.add_task(
        process_and_save_task,
        task_id=task_id,
        image_paths=saved_paths,
        style=style,
        db=db,
        user_id=current_user.id,
        custom_prompt=custom_prompt,
        settings=settings_dict
    )

    return JSONResponse(content={
        "task_id": task_id,
        "status": "pending",
        "message": f"✅ {len(files)} изображений загружено!",
        "files_count": len(files)
    })


@router.get("/result/{task_id}")
async def get_result(task_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    # Проверяем этап обработки
    if task_id in task_stages:
        return {
            "task_id": task_id,
            "status": "processing",
            "stage": task_stages[task_id].get("stage", "processing"),
            "progress": task_stages[task_id].get("progress", 50),
            "message": task_stages[task_id].get("message", "Обработка...")
        }

    if task_id in task_results:
        return task_results[task_id]

    task = db.query(Task).filter(Task.task_id == task_id).first()
    if task:
        if task.status == "completed":
            return task.result
        else:
            return {
                "task_id": task_id,
                "status": task.status,
                "error": task.error_message
            }

    raise HTTPException(status_code=404, detail="Задача не найдена")