from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from app.common.schemas.base_view_model import AbstractBaseViewModel
from app.common.schemas.base_model_config import get_base_model_config


class ColumnDefinition(BaseModel):
    name: str
    type: str = Field(..., description="Column type: text, number, date, dropdown")
    required: bool = False
    validation_rules: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Validation rules like min, max, pattern, dropdown_options"
    )

    model_config = get_base_model_config()


class FormulaColumn(BaseModel):
    name: str
    formula: str = Field(..., description="Excel formula like SUM(A1:A10), A1+B2, etc.")
    column_index: Optional[int] = Field(
        default=None,
        description="Column index where formula should be placed"
    )

    model_config = get_base_model_config()


class SummaryRow(BaseModel):
    type: str = Field(..., description="Summary type: SUM, AVG, MIN, MAX")
    column_name: str = Field(..., description="Column to summarize")
    label: Optional[str] = Field(default=None, description="Label for summary row")

    model_config = get_base_model_config()


class TemplateCreate(BaseModel):
    name: str
    columns: List[ColumnDefinition]
    formula_columns: Optional[List[FormulaColumn]] = []
    summary_rows: Optional[List[SummaryRow]] = []

    model_config = get_base_model_config()


class TemplateUpdate(BaseModel):
    name: Optional[str] = None
    columns: Optional[List[ColumnDefinition]] = None
    formula_columns: Optional[List[FormulaColumn]] = None
    summary_rows: Optional[List[SummaryRow]] = None

    model_config = get_base_model_config()


class TemplateResponse(AbstractBaseViewModel):
    user_id: str
    name: str
    columns: List[Dict[str, Any]]
    formula_columns: List[Dict[str, Any]]
    summary_rows: List[Dict[str, Any]]

