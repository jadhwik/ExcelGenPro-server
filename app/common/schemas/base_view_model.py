from pydantic import BaseModel
from datetime import datetime
from uuid import UUID
from app.common.schemas.base_model_config import get_base_model_config


class AbstractBaseViewModel(BaseModel):
    id: str
    created_on: datetime
    updated_on: datetime
    version: int
    status: str

    model_config = get_base_model_config()

