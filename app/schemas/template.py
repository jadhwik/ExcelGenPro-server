from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class ColumnDefinition(BaseModel):
    name: str
    type: str = Field(..., description="Column type: text, number, date, dropdown")
    required: bool = False
    validation_rules: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Validation rules like min, max, pattern, dropdown_options"
    )


class FormulaColumn(BaseModel):
    name: str
    formula: str = Field(..., description="Excel formula like SUM(A1:A10), A1+B2, etc.")
    column_index: Optional[int] = Field(
        default=None,
        description="Column index where formula should be placed"
    )


class SummaryRow(BaseModel):
    type: str = Field(..., description="Summary type: SUM, AVG, MIN, MAX")
    column_name: str = Field(..., description="Column to summarize")
    label: Optional[str] = Field(default=None, description="Label for summary row")


class TemplateCreate(BaseModel):
    name: str
    columns: List[ColumnDefinition]
    formula_columns: Optional[List[FormulaColumn]] = []
    summary_rows: Optional[List[SummaryRow]] = []


class TemplateUpdate(BaseModel):
    name: Optional[str] = None
    columns: Optional[List[ColumnDefinition]] = None
    formula_columns: Optional[List[FormulaColumn]] = None
    summary_rows: Optional[List[SummaryRow]] = None


class TemplateResponse(BaseModel):
    id: str
    user_id: str
    name: str
    columns: List[Dict[str, Any]]
    formula_columns: List[Dict[str, Any]]
    summary_rows: List[Dict[str, Any]]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

