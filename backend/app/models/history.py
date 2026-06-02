from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Boolean, Float
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from ..core.database import Base


class GenerationHistory(Base):
    __tablename__ = "generation_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    original_images_paths = Column(Text)
    generated_text = Column(Text)
    edited_text = Column(Text, nullable=True)

    style = Column(String(50), default="marketing")
    product_type = Column(String(100), nullable=True)
    colors = Column(String(200), nullable=True)
    objects_detected = Column(String(200), nullable=True)
    base_description = Column(Text, nullable=True)

    is_pinned = Column(Integer, default=0)

    # Статистика продаж
    sales_count = Column(Integer, default=0)
    conversion_rate = Column(Integer, default=0)
    views_count = Column(Integer, default=0)
    orders_count = Column(Integer, default=0)
    revenue = Column(Float, default=0.0)

    # A/B тестирование
    ab_test_won = Column(Boolean, default=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User", back_populates="history")