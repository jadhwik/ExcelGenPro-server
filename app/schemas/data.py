from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional


class DataRow(BaseModel):
    data: Dict[str, Any] = Field(..., description="Row data as key-value pairs")


class DataUpload(BaseModel):
    rows: List[DataRow] = Field(..., description="List of data rows to upload")


class DataValidationResult(BaseModel):
    valid: bool
    errors: List[Dict[str, Any]] = Field(
        default=[],
        description="List of validation errors with row index and message"
    )
    valid_rows: int = 0
    invalid_rows: int = 0

