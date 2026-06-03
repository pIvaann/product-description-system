from sqlalchemy import Column, Integer, String, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from ..core.database import Base

class UserSettings(Base):
    __tablename__ = "user_settings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)

    default_style = Column(String(50), default="marketing")
    description_length = Column(String(20), default="medium")
    tone = Column(String(20), default="professional")
    use_emojis = Column(Integer, default=1)
    use_bullet_points = Column(Integer, default=1)

    custom_prompt_template = Column(Text, nullable=True)

    include_colors = Column(Integer, default=1)
    include_materials = Column(Integer, default=1)
    include_dimensions = Column(Integer, default=0)
    include_brand = Column(Integer, default=0)
    include_benefits = Column(Integer, default=1)
    include_objects = Column(Integer, default=1)

    saved_filters = Column(JSON, nullable=True)

    user = relationship("User", back_populates="settings")