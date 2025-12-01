from sqlalchemy import Column, ForeignKey
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID, JSONB
from sqlalchemy.orm import relationship
from app.database import Base
from app.common.models.abstract_base_model import AbstractBaseModel


class TemplateData(AbstractBaseModel, Base):
    __tablename__ = "template_data"
    
    template_id = Column(PostgresUUID(as_uuid=True), ForeignKey("templates.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(PostgresUUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    row_data = Column(JSONB, nullable=False)
    
    template = relationship("Template", back_populates="template_data")
    user = relationship("User")

