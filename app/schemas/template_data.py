from pydantic import BaseModel
from typing import Dict, Any
from app.common.schemas.base_view_model import AbstractBaseViewModel


class TemplateDataResponse(AbstractBaseViewModel):
    template_id: str
    user_id: str
    row_data: Dict[str, Any]

