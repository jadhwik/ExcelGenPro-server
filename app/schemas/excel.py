from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.common.schemas.base_view_model import AbstractBaseViewModel
from app.common.schemas.base_model_config import get_base_model_config


class ExcelGenerateRequest(BaseModel):
    include_formulas: bool = True
    include_summary_rows: bool = True
    background_task: bool = False

    model_config = get_base_model_config()


class ExcelPreviewResponse(BaseModel):
    template_id: str
    data: List[Dict[str, Any]]
    formulas: Dict[str, Any] = {}
    summary_rows: List[Dict[str, Any]] = []

    model_config = get_base_model_config()


class GeneratedFileResponse(AbstractBaseViewModel):
    template_id: str
    filename: str
    file_status: str
    download_url: Optional[str] = None

