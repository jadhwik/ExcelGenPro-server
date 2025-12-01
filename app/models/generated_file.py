from sqlalchemy import Column, String, ForeignKey
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.orm import relationship
from app.database import Base
from app.common.models.abstract_base_model import AbstractBaseModel


class GeneratedFile(AbstractBaseModel, Base):
    __tablename__ = "generated_files"
    
    user_id = Column(PostgresUUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    template_id = Column(PostgresUUID(as_uuid=True), ForeignKey("templates.id", ondelete="CASCADE"), nullable=False, index=True)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_status = Column(String(50), default="pending", nullable=False)
    
    user = relationship("User", back_populates="generated_files")
    template = relationship("Template", back_populates="generated_files")
    
    @property
    def created_at(self):
        return self.created_on
