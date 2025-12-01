from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import FileResponse
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
import os
from app.schemas.excel import GeneratedFileResponse
from app.services.excel_service import list_generated_files, get_generated_file
from app.routers.auth import get_current_user
from app.models.user import User
from app.utils.logger import log_api_request, log_api_response
from app.database import get_db

router = APIRouter(prefix="/files", tags=["Files"])


@router.get(
    "",
    response_model=List[GeneratedFileResponse],
    summary="List Generated Files",
    description="Get a paginated list of all generated Excel files for the current user",
    responses={
        200: {"description": "List of files retrieved successfully"}
    }
)
async def list_files_endpoint(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records to return"),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """
    List all generated Excel files for the authenticated user.
    
    - **skip**: Number of records to skip (for pagination)
    - **limit**: Maximum number of records to return (1-1000)
    
    Returns a list of generated files sorted by creation date (newest first).
    """
    log_api_request("GET", "/files", user_id=str(current_user.id))
    
    files = await list_generated_files(current_user.id, session, skip, limit)
    
    log_api_response("GET", "/files", 200, user_id=str(current_user.id))
    
    return [
        GeneratedFileResponse(
            id=str(f.id),
            template_id=str(f.template_id),
            filename=f.filename,
            status=f.file_status,
            created_at=f.created_at,
            download_url=f"/api/v1/files/{f.id}/download" if f.file_status == "completed" else None
        )
        for f in files
    ]


@router.get(
    "/{file_id}/download",
    summary="Download Excel File",
    description="Download a generated Excel file",
    responses={
        200: {
            "description": "File downloaded successfully",
            "content": {
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": {}
            }
        },
        400: {"description": "File is not ready for download"},
        404: {"description": "File not found"}
    }
)
async def download_file_endpoint(
    file_id: str,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """
    Download a generated Excel file.
    
    - **file_id**: Generated file ID
    
    Returns the Excel file as a downloadable attachment.
    File must be in 'completed' status to download.
    """
    log_api_request("GET", f"/files/{file_id}/download", user_id=str(current_user.id))
    
    generated_file = await get_generated_file(file_id, current_user.id, session)
    if not generated_file:
        log_api_response("GET", f"/files/{file_id}/download", 404, user_id=str(current_user.id))
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    if generated_file.file_status != "completed":
        log_api_response("GET", f"/files/{file_id}/download", 400, user_id=str(current_user.id))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File is not ready. Status: {generated_file.file_status}"
        )
    
    if not os.path.exists(generated_file.file_path):
        log_api_response("GET", f"/files/{file_id}/download", 404, user_id=str(current_user.id))
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found on disk"
        )
    
    log_api_response("GET", f"/files/{file_id}/download", 200, user_id=str(current_user.id))
    
    return FileResponse(
        generated_file.file_path,
        filename=generated_file.filename,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

