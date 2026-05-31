from sqlalchemy import Column, Integer, String, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from ..core.database import Base


class UserSettings(Base):
    __tablename__ = "user_settings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)

    # Основные настройки
    default_style = Column(String(50), default="marketing")
    description_length = Column(String(20), default="medium")  # short, medium, long
    tone = Column(String(20), default="professional")  # professional, friendly, enthusiastic, luxury
    use_emojis = Column(Integer, default=1)  # 0 или 1
    use_bullet_points = Column(Integer, default=1)  # 0 или 1

    # Кастомный промпт
    custom_prompt_template = Column(Text, nullable=True)

    # Структура описания
    include_colors = Column(Integer, default=1)
    include_materials = Column(Integer, default=1)
    include_dimensions = Column(Integer, default=0)
    include_brand = Column(Integer, default=0)
    include_benefits = Column(Integer, default=1)
    include_objects = Column(Integer, default=1)

    # Сохраненные фильтры
    saved_filters = Column(JSON, nullable=True)

    user = relationship("User", back_populates="settings")