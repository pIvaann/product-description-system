from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional

from ...core.database import get_db
from ...models.user import User
from ...models.settings import UserSettings
from .auth import get_current_user

router = APIRouter(prefix="/settings", tags=["Настройки"])


class SettingsUpdate(BaseModel):
    default_style: Optional[str] = None
    description_length: Optional[str] = None
    tone: Optional[str] = None
    use_emojis: Optional[int] = None
    use_bullet_points: Optional[int] = None
    include_colors: Optional[int] = None
    include_materials: Optional[int] = None
    include_dimensions: Optional[int] = None
    include_brand: Optional[int] = None
    include_benefits: Optional[int] = None
    include_objects: Optional[int] = None
    custom_prompt_template: Optional[str] = None
    saved_filters: Optional[dict] = None


@router.get("/")
def get_settings(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    settings = db.query(UserSettings).filter(UserSettings.user_id == current_user.id).first()
    if not settings:
        # Создаем настройки по умолчанию
        settings = UserSettings(user_id=current_user.id)
        db.add(settings)
        db.commit()
        db.refresh(settings)
        print(f"✅ Созданы настройки по умолчанию для пользователя {current_user.id}")
    else:
        print(
            f"✅ Настройки загружены для пользователя {current_user.id}: tone={settings.tone}, length={settings.description_length}")
    return settings


@router.put("/")
def update_settings(data: SettingsUpdate, current_user: User = Depends(get_current_user),
                    db: Session = Depends(get_db)):
    settings = db.query(UserSettings).filter(UserSettings.user_id == current_user.id).first()
    if not settings:
        settings = UserSettings(user_id=current_user.id)
        db.add(settings)

    # Обновляем все поля, которые пришли
    update_data = data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(settings, key, value)
        print(f"  Обновлено {key} = {value}")

    db.commit()
    db.refresh(settings)
    print(f"✅ Настройки сохранены для пользователя {current_user.id}")

    return {"success": True}