from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.template import TemplateCreate, TemplateUpdate, TemplateResponse
from app.services.template_service import (
    create_template,
    get_template,
    update_template,
    delete_template,
    list_templates
)
from app.routers.auth import get_current_user
from app.models.user import User
from app.utils.logger import log_api_request, log_api_response
from app.database import get_db

router = APIRouter(prefix="/templates", tags=["Templates"])


@router.post(
    "",
    response_model=TemplateResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create Template",
    description="Create a new Excel template with column definitions, formulas, and summary rows",
    responses={
        201: {"description": "Template created successfully"},
        500: {"description": "Internal server error"}
    }
)
async def create_template_endpoint(
    template_data: TemplateCreate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """
    Create a new Excel template.
    
    - **name**: Template name
    - **columns**: List of column definitions with types and validation rules
    - **formula_columns**: Optional list of formula columns
    - **summary_rows**: Optional list of summary row definitions
    
    Returns the created template with generated ID.
    """
    log_api_request("POST", "/templates", user_id=str(current_user.id))
    
    try:
        template_dict = template_data.model_dump()
        template = await create_template(current_user.id, template_dict, session)
        
        log_api_response("POST", "/templates", 201, user_id=str(current_user.id))
        
        return TemplateResponse(
            id=str(template.id),
            user_id=str(template.user_id),
            name=template.name,
            columns=template.columns,
            formula_columns=template.formula_columns,
            summary_rows=template.summary_rows,
            created_at=template.created_at,
            updated_at=template.updated_at
        )
    except Exception as e:
        log_api_response("POST", "/templates", 500, user_id=str(current_user.id))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating template: {str(e)}"
        )


@router.get(
    "",
    response_model=List[TemplateResponse],
    summary="List Templates",
    description="Get a paginated list of all templates for the current user",
    responses={
        200: {"description": "List of templates retrieved successfully"}
    }
)
async def list_templates_endpoint(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records to return"),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """
    List all templates for the authenticated user.
    
    - **skip**: Number of records to skip (for pagination)
    - **limit**: Maximum number of records to return (1-1000)
    
    Returns a list of templates sorted by creation date (newest first).
    """
    log_api_request("GET", "/templates", user_id=str(current_user.id))
    
    templates = await list_templates(current_user.id, session, skip, limit)
    
    log_api_response("GET", "/templates", 200, user_id=str(current_user.id))
    
    return [
        TemplateResponse(
            id=str(t.id),
            user_id=str(t.user_id),
            name=t.name,
            columns=t.columns,
            formula_columns=t.formula_columns,
            summary_rows=t.summary_rows,
            created_at=t.created_at,
            updated_at=t.updated_at
        )
        for t in templates
    ]


@router.get(
    "/{template_id}",
    response_model=TemplateResponse,
    summary="Get Template",
    description="Retrieve a specific template by ID",
    responses={
        200: {"description": "Template retrieved successfully"},
        404: {"description": "Template not found"}
    }
)
async def get_template_endpoint(
    template_id: str,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """
    Get a template by ID.
    
    - **template_id**: Unique template identifier
    
    Returns the template details if found and owned by the user.
    """
    log_api_request("GET", f"/templates/{template_id}", user_id=str(current_user.id))
    
    template = await get_template(template_id, current_user.id, session)
    if not template:
        log_api_response("GET", f"/templates/{template_id}", 404, user_id=str(current_user.id))
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    
    log_api_response("GET", f"/templates/{template_id}", 200, user_id=str(current_user.id))
    
    return TemplateResponse(
        id=str(template.id),
        user_id=str(template.user_id),
        name=template.name,
        columns=template.columns,
        formula_columns=template.formula_columns,
        summary_rows=template.summary_rows,
        created_at=template.created_at,
        updated_at=template.updated_at
    )


@router.put(
    "/{template_id}",
    response_model=TemplateResponse,
    summary="Update Template",
    description="Update an existing template (partial update supported)",
    responses={
        200: {"description": "Template updated successfully"},
        400: {"description": "No fields to update"},
        404: {"description": "Template not found"}
    }
)
async def update_template_endpoint(
    template_id: str,
    template_data: TemplateUpdate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """
    Update a template.
    
    - **template_id**: Unique template identifier
    - **template_data**: Fields to update (all fields are optional)
    
    Only provided fields will be updated. Returns the updated template.
    """
    log_api_request("PUT", f"/templates/{template_id}", user_id=str(current_user.id))
    
    update_dict = template_data.model_dump(exclude_unset=True)
    if not update_dict:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update"
        )
    
    template = await update_template(template_id, current_user.id, update_dict, session)
    if not template:
        log_api_response("PUT", f"/templates/{template_id}", 404, user_id=str(current_user.id))
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    
    log_api_response("PUT", f"/templates/{template_id}", 200, user_id=str(current_user.id))
    
    return TemplateResponse(
        id=str(template.id),
        user_id=str(template.user_id),
        name=template.name,
        columns=template.columns,
        formula_columns=template.formula_columns,
        summary_rows=template.summary_rows,
        created_at=template.created_at,
        updated_at=template.updated_at
    )


@router.delete(
    "/{template_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete Template",
    description="Delete a template (soft delete - sets status to DELETED)",
    responses={
        204: {"description": "Template deleted successfully"},
        404: {"description": "Template not found"}
    }
)
async def delete_template_endpoint(
    template_id: str,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """
    Delete a template.
    
    - **template_id**: Unique template identifier
    
    Performs a soft delete (sets status to DELETED). The template is not permanently removed.
    """
    log_api_request("DELETE", f"/templates/{template_id}", user_id=str(current_user.id))
    
    deleted = await delete_template(template_id, current_user.id, session)
    if not deleted:
        log_api_response("DELETE", f"/templates/{template_id}", 404, user_id=str(current_user.id))
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    
    log_api_response("DELETE", f"/templates/{template_id}", 204, user_id=str(current_user.id))

