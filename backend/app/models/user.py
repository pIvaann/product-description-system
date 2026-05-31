from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from ..core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)

    total_sales = Column(Integer, default=0)
    best_conversion_desc = Column(String, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    history = relationship("GenerationHistory", back_populates="user")
    settings = relationship("UserSettings", back_populates="user", uselist=False)