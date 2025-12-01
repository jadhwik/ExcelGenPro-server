from datetime import datetime
from typing import Optional
from enum import Enum
from uuid import uuid4, UUID
from sqlalchemy import Column, DateTime, Integer, Enum as SQLEnum, func
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.orm import declarative_mixin


class Status(Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    DELETED = "deleted"


@declarative_mixin
class AbstractBaseModel:
    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=uuid4, index=True)
    created_on = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_on = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    version = Column(Integer, default=1, nullable=False)
    status = Column(SQLEnum(Status), default=Status.ACTIVE, nullable=False)
    
    def update_version(self):
        self.version += 1
        self.updated_on = datetime.utcnow()
    
    def soft_delete(self):
        self.status = Status.DELETED
        self.updated_on = datetime.utcnow()
