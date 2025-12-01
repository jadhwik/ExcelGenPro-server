from sqlalchemy import Column, String, ForeignKey
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID, JSONB
from sqlalchemy.orm import relationship
from app.database import Base
from app.common.models.abstract_base_model import AbstractBaseModel


class Template(AbstractBaseModel, Base):
    __tablename__ = "templates"
    
    user_id = Column(PostgresUUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    columns = Column(JSONB, nullable=False)
    formula_columns = Column(JSONB, default=list)
    summary_rows = Column(JSONB, default=list)
    
    user = relationship("User", back_populates="templates")
    generated_files = relationship("GeneratedFile", back_populates="template", cascade="all, delete-orphan")
    template_data = relationship("TemplateData", back_populates="template", cascade="all, delete-orphan")
    
    @property
    def created_at(self):
        return self.created_on
    
    @property
    def updated_at(self):
        return self.updated_on
