from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.excel import ExcelGenerateRequest, ExcelPreviewResponse, GeneratedFileResponse
from app.services.excel_service import (
    generate_excel,
    preview_excel_data
)
from app.routers.auth import get_current_user
from app.models.user import User
from app.utils.logger import log_api_request, log_api_response
from app.database import get_db
from app.tasks.excel_generation import generate_excel_background

router = APIRouter(prefix="/templates", tags=["Excel"])


@router.post(
    "/{template_id}/generate",
    response_model=GeneratedFileResponse,
    summary="Generate Excel File",
    description="Generate an Excel file from a template and uploaded data",
    responses={
        200: {"description": "Excel file generated successfully"},
        202: {"description": "Excel generation started as background task"},
        404: {"description": "Template or data not found"},
        500: {"description": "Error generating Excel file"}
    }
)
async def generate_excel_endpoint(
    template_id: str,
    request: ExcelGenerateRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """
    Generate an Excel file from template and data.
    
    - **template_id**: Template ID to use for generation
    - **include_formulas**: Whether to include formula columns (default: true)
    - **include_summary_rows**: Whether to include summary rows (default: true)
    - **background_task**: If true, generation runs asynchronously (default: false)
    
    Returns file information including download URL when completed.
    """
    log_api_request("POST", f"/templates/{template_id}/generate", user_id=str(current_user.id))
    
    try:
        if request.background_task:
            # Run as background task
            background_tasks.add_task(
                generate_excel_background,
                template_id,
                str(current_user.id),
                request.include_formulas,
                request.include_summary_rows
            )
            
            log_api_response("POST", f"/templates/{template_id}/generate", 202, user_id=str(current_user.id))
            
            return GeneratedFileResponse(
                id="",
                template_id=template_id,
                filename="processing",
                status="processing",
                created_at=None,
                download_url=None
            )
        else:
            # Generate synchronously
            generated_file = await generate_excel(
                template_id,
                current_user.id,
                session,
                request.include_formulas,
                request.include_summary_rows
            )
            
            download_url = f"/api/v1/files/{generated_file.id}/download"
            
            log_api_response("POST", f"/templates/{template_id}/generate", 200, user_id=str(current_user.id))
            
            return GeneratedFileResponse(
                id=str(generated_file.id),
                template_id=str(generated_file.template_id),
                filename=generated_file.filename,
                status=generated_file.file_status,
                created_at=generated_file.created_at,
                download_url=download_url
            )
    except ValueError as e:
        log_api_response("POST", f"/templates/{template_id}/generate", 404, user_id=str(current_user.id))
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        log_api_response("POST", f"/templates/{template_id}/generate", 500, user_id=str(current_user.id))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating Excel: {str(e)}"
        )


@router.get(
    "/{template_id}/preview",
    response_model=ExcelPreviewResponse,
    summary="Preview Excel Data",
    description="Preview Excel data as JSON before generation",
    responses={
        200: {"description": "Preview data retrieved successfully"},
        404: {"description": "Template or data not found"}
    }
)
async def preview_excel_endpoint(
    template_id: str,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """
    Preview Excel data as JSON.
    
    - **template_id**: Template ID to preview
    
    Returns template data with evaluated formulas and summary calculations as JSON.
    Useful for validating data before generating the Excel file.
    """
    log_api_request("GET", f"/templates/{template_id}/preview", user_id=str(current_user.id))
    
    try:
        preview = await preview_excel_data(template_id, current_user.id, session)
        
        log_api_response("GET", f"/templates/{template_id}/preview", 200, user_id=str(current_user.id))
        
        return ExcelPreviewResponse(
            template_id=preview["template_id"],
            data=preview["data"],
            formulas=preview["formulas"],
            summary_rows=preview["summary_rows"]
        )
    except ValueError as e:
        log_api_response("GET", f"/templates/{template_id}/preview", 404, user_id=str(current_user.id))
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )



