from sqlalchemy import Column, String
from sqlalchemy.orm import relationship
from app.database import Base
from app.common.models.abstract_base_model import AbstractBaseModel


class User(AbstractBaseModel, Base):
    __tablename__ = "users"
    
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    
    templates = relationship("Template", back_populates="user", cascade="all, delete-orphan")
    generated_files = relationship("GeneratedFile", back_populates="user", cascade="all, delete-orphan")
    
    @property
    def created_at(self):
        return self.created_on
