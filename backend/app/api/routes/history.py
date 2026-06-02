from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc
from pydantic import BaseModel
from typing import List, Optional
import json
from datetime import datetime

from ...core.database import get_db
from ...models.user import User
from ...models.history import GenerationHistory
from .auth import get_current_user

router = APIRouter(prefix="/history", tags=["История"])


class HistoryItem(BaseModel):
    id: int
    generated_text: str
    edited_text: Optional[str] = None
    style: str
    product_type: Optional[str] = None
    colors: Optional[str] = None
    objects_detected: Optional[str] = None
    base_description: Optional[str] = None
    is_pinned: int
    sales_count: int
    conversion_rate: int
    views_count: int
    orders_count: int
    revenue: float
    ab_test_won: bool
    created_at: str


class SaveHistoryRequest(BaseModel):
    generated_text: str
    style: str
    product_type: Optional[str] = None
    colors: Optional[list] = None
    objects_detected: Optional[list] = None
    base_description: Optional[str] = None
    images_paths: Optional[list] = None


class UpdateHistoryRequest(BaseModel):
    edited_text: Optional[str] = None
    sales_count: Optional[int] = None
    conversion_rate: Optional[int] = None
    views_count: Optional[int] = None
    orders_count: Optional[int] = None
    revenue: Optional[float] = None
    ab_test_won: Optional[bool] = None


@router.post("/save")
def save_history(data: SaveHistoryRequest, current_user: User = Depends(get_current_user),
                 db: Session = Depends(get_db)):
    history = GenerationHistory(
        user_id=current_user.id,
        generated_text=data.generated_text,
        style=data.style,
        product_type=data.product_type,
        colors=json.dumps(data.colors) if data.colors else None,
        objects_detected=json.dumps(data.objects_detected) if data.objects_detected else None,
        base_description=data.base_description,
        original_images_paths=json.dumps(data.images_paths) if data.images_paths else None
    )
    db.add(history)
    db.commit()
    db.refresh(history)
    return {"success": True, "id": history.id}


@router.get("/all", response_model=List[HistoryItem])
def get_history(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    history = db.query(GenerationHistory).filter(
        GenerationHistory.user_id == current_user.id
    ).order_by(desc(GenerationHistory.created_at)).all()

    result = []
    for item in history:
        result.append({
            "id": item.id,
            "generated_text": item.generated_text,
            "edited_text": item.edited_text,
            "style": item.style,
            "product_type": item.product_type,
            "colors": item.colors,
            "objects_detected": item.objects_detected,
            "base_description": item.base_description,
            "is_pinned": item.is_pinned,
            "sales_count": item.sales_count or 0,
            "conversion_rate": item.conversion_rate or 0,
            "views_count": item.views_count or 0,
            "orders_count": item.orders_count or 0,
            "revenue": item.revenue or 0.0,
            "ab_test_won": item.ab_test_won or False,
            "created_at": item.created_at.isoformat() if item.created_at else ""
        })

    return result


@router.get("/{history_id}")
def get_history_item(history_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.query(GenerationHistory).filter(
        GenerationHistory.id == history_id,
        GenerationHistory.user_id == current_user.id
    ).first()
    if not item:
        raise HTTPException(status_code=404, detail="Запись не найдена")

    return {
        "id": item.id,
        "generated_text": item.generated_text,
        "edited_text": item.edited_text,
        "style": item.style,
        "product_type": item.product_type,
        "colors": item.colors,
        "objects_detected": item.objects_detected,
        "base_description": item.base_description,
        "is_pinned": item.is_pinned,
        "sales_count": item.sales_count or 0,
        "conversion_rate": item.conversion_rate or 0,
        "views_count": item.views_count or 0,
        "orders_count": item.orders_count or 0,
        "revenue": item.revenue or 0.0,
        "ab_test_won": item.ab_test_won or False,
        "created_at": item.created_at.isoformat() if item.created_at else ""
    }


@router.put("/{history_id}")
def update_history(history_id: int, data: UpdateHistoryRequest, current_user: User = Depends(get_current_user),
                   db: Session = Depends(get_db)):
    item = db.query(GenerationHistory).filter(
        GenerationHistory.id == history_id,
        GenerationHistory.user_id == current_user.id
    ).first()
    if not item:
        raise HTTPException(status_code=404, detail="Запись не найдена")

    if data.edited_text is not None:
        item.edited_text = data.edited_text
    if data.sales_count is not None:
        item.sales_count = data.sales_count
    if data.conversion_rate is not None:
        item.conversion_rate = data.conversion_rate
    if data.views_count is not None:
        item.views_count = data.views_count
    if data.orders_count is not None:
        item.orders_count = data.orders_count
    if data.revenue is not None:
        item.revenue = data.revenue
    if data.ab_test_won is not None:
        item.ab_test_won = data.ab_test_won

    db.commit()
    db.refresh(item)

    return {
        "success": True,
        "message": "Статистика сохранена",
        "item": {
            "id": item.id,
            "sales_count": item.sales_count,
            "conversion_rate": item.conversion_rate,
            "views_count": item.views_count,
            "orders_count": item.orders_count,
            "revenue": item.revenue,
            "ab_test_won": item.ab_test_won
        }
    }


@router.delete("/{history_id}")
def delete_history(history_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.query(GenerationHistory).filter(
        GenerationHistory.id == history_id,
        GenerationHistory.user_id == current_user.id
    ).first()
    if not item:
        raise HTTPException(status_code=404, detail="Запись не найдена")

    db.delete(item)
    db.commit()
    return {"success": True, "message": "Запись удалена"}


@router.post("/{history_id}/pin")
def pin_history(history_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.query(GenerationHistory).filter(
        GenerationHistory.id == history_id,
        GenerationHistory.user_id == current_user.id
    ).first()
    if not item:
        raise HTTPException(status_code=404, detail="Запись не найдена")

    item.is_pinned = 1 if item.is_pinned == 0 else 0
    db.commit()
    return {"pinned": item.is_pinned == 1}