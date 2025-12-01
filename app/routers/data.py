from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.data import DataUpload, DataValidationResult
from app.services.data_service import upload_data, get_template_data, validate_template_data
from app.routers.auth import get_current_user
from app.models.user import User
from app.utils.logger import log_api_request, log_api_response
from app.database import get_db

router = APIRouter(prefix="/templates", tags=["Data"])


@router.post(
    "/{template_id}/data",
    status_code=status.HTTP_200_OK,
    summary="Upload Template Data",
    description="Upload bulk data for a template. Data is validated against template schema.",
    responses={
        200: {"description": "Data uploaded successfully"},
        404: {"description": "Template not found"},
        500: {"description": "Error uploading data"}
    }
)
async def upload_data_endpoint(
    template_id: str,
    data: DataUpload,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """
    Upload bulk data for a template.
    
    - **template_id**: Template ID to upload data for
    - **rows**: List of data rows (each row is a dictionary of column values)
    
    Data is validated against the template schema. Invalid rows are rejected with error messages.
    Returns upload summary with valid/invalid row counts and error details.
    """
    log_api_request("POST", f"/templates/{template_id}/data", user_id=str(current_user.id))
    
    try:
        rows = [row.data for row in data.rows]
        result = await upload_data(template_id, current_user.id, rows, session)
        
        log_api_response("POST", f"/templates/{template_id}/data", 200, user_id=str(current_user.id))
        
        return {
            "message": "Data uploaded successfully",
            "template_id": result["template_id"],
            "total_rows": result["total_rows"],
            "valid_rows": result["valid_rows"],
            "invalid_rows": result["invalid_rows"],
            "errors": result["errors"]
        }
    except ValueError as e:
        log_api_response("POST", f"/templates/{template_id}/data", 404, user_id=str(current_user.id))
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        log_api_response("POST", f"/templates/{template_id}/data", 500, user_id=str(current_user.id))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error uploading data: {str(e)}"
        )


@router.get(
    "/{template_id}/data",
    summary="Get Template Data",
    description="Retrieve all data rows for a template",
    responses={
        200: {"description": "Data retrieved successfully"},
        404: {"description": "Template not found"}
    }
)
async def get_data_endpoint(
    template_id: str,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """
    Get all data rows for a template.
    
    - **template_id**: Template ID to retrieve data for
    
    Returns all data rows that have been uploaded for the template.
    """
    log_api_request("GET", f"/templates/{template_id}/data", user_id=str(current_user.id))
    
    try:
        rows = await get_template_data(template_id, current_user.id, session)
        log_api_response("GET", f"/templates/{template_id}/data", 200, user_id=str(current_user.id))
        return {"template_id": template_id, "rows": rows, "count": len(rows)}
    except ValueError as e:
        log_api_response("GET", f"/templates/{template_id}/data", 404, user_id=str(current_user.id))
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.post(
    "/{template_id}/data/validate",
    response_model=DataValidationResult,
    summary="Validate Template Data",
    description="Validate data against template schema without saving to database",
    responses={
        200: {"description": "Validation completed"},
        404: {"description": "Template not found"}
    }
)
async def validate_data_endpoint(
    template_id: str,
    data: DataUpload,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """
    Validate data against template schema without saving.
    
    - **template_id**: Template ID to validate against
    - **rows**: List of data rows to validate
    
    Returns validation results including valid/invalid row counts and error details.
    Useful for checking data before uploading.
    """
    log_api_request("POST", f"/templates/{template_id}/data/validate", user_id=str(current_user.id))
    
    try:
        rows = [row.data for row in data.rows]
        result = await validate_template_data(template_id, current_user.id, rows, session)
        
        log_api_response("POST", f"/templates/{template_id}/data/validate", 200, user_id=str(current_user.id))
        
        return DataValidationResult(
            valid=result["valid"],
            errors=result["errors"],
            valid_rows=result["valid_rows"],
            invalid_rows=result["invalid_rows"]
        )
    except ValueError as e:
        log_api_response("POST", f"/templates/{template_id}/data/validate", 404, user_id=str(current_user.id))
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )

