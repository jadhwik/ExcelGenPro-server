from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from app.common.schemas.base_model_config import get_base_model_config


class DataRow(BaseModel):
    data: Dict[str, Any] = Field(..., description="Row data as key-value pairs")

    model_config = get_base_model_config()


class DataUpload(BaseModel):
    rows: List[DataRow] = Field(..., description="List of data rows to upload")

    model_config = get_base_model_config()


class DataValidationResult(BaseModel):
    valid: bool
    errors: List[Dict[str, Any]] = Field(
        default=[],
        description="List of validation errors with row index and message"
    )
    valid_rows: int = 0
    invalid_rows: int = 0

    model_config = get_base_model_config()

