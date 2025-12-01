from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class ExcelGenerateRequest(BaseModel):
    include_formulas: bool = True
    include_summary_rows: bool = True
    background_task: bool = False


class ExcelPreviewResponse(BaseModel):
    template_id: str
    data: List[Dict[str, Any]]
    formulas: Dict[str, Any] = {}
    summary_rows: List[Dict[str, Any]] = []


class GeneratedFileResponse(BaseModel):
    id: str
    template_id: str
    filename: str
    status: str
    created_at: Optional[datetime] = None
    download_url: Optional[str] = None
    
    class Config:
        from_attributes = True

