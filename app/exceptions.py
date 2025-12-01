from fastapi import HTTPException, status


class ExcelGenException(HTTPException):
    """Base exception for ExcelGen Pro"""
    pass


class TemplateNotFoundError(ExcelGenException):
    def __init__(self, template_id: str):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Template not found: {template_id}"
        )


class DataNotFoundError(ExcelGenException):
    def __init__(self, template_id: str):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No data found for template: {template_id}"
        )


class ValidationError(ExcelGenException):
    def __init__(self, message: str):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Validation error: {message}"
        )


class FileNotFoundError(ExcelGenException):
    def __init__(self, file_id: str):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"File not found: {file_id}"
        )


class FormulaEvaluationError(ExcelGenException):
    def __init__(self, formula: str, error: str):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Formula evaluation error for '{formula}': {error}"
        )

