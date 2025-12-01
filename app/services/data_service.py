from typing import List, Dict, Any, Optional
from uuid import UUID
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from app.common.dao.template_data_dao import TemplateDataDAO
from app.common.models.abstract_base_model import Status
from app.services.template_service import get_template
from app.utils.validators import validate_data_row
from app.utils.logger import logger


async def upload_data(template_id: str, user_id: str | UUID, rows: List[Dict[str, Any]], session: AsyncSession) -> Dict[str, Any]:
    template_data_dao = TemplateDataDAO(session)
    template = await get_template(template_id, user_id, session)
    if not template:
        raise ValueError("Template not found")
    
    all_errors = []
    valid_rows = []
    
    for idx, row in enumerate(rows):
        errors = validate_data_row(row, template.columns, idx)
        if errors:
            all_errors.extend(errors)
        else:
            valid_rows.append(row)
    
    uuid_user_id = UUID(user_id) if isinstance(user_id, str) else user_id
    await template_data_dao.delete_by_template_id(template_id)
    
    if valid_rows:
        documents = [
            {
                "template_id": template_id,
                "user_id": uuid_user_id,
                "row_data": row,
                "created_on": datetime.utcnow(),
                "version": 1,
                "status": "active"
            }
            for row in valid_rows
        ]
        await template_data_dao.insert_many(documents)
        await session.commit()
    
    logger.info(f"Data uploaded for template {template_id}: {len(valid_rows)} valid rows, {len(all_errors)} errors")
    
    return {
        "template_id": template_id,
        "total_rows": len(rows),
        "valid_rows": len(valid_rows),
        "invalid_rows": len(all_errors),
        "errors": all_errors
    }


async def get_template_data(template_id: str, user_id: str | UUID, session: AsyncSession) -> List[Dict[str, Any]]:
    template_data_dao = TemplateDataDAO(session)
    template = await get_template(template_id, user_id, session)
    if not template:
        raise ValueError("Template not found")
    
    return await template_data_dao.find_by_template_id(template_id, user_id)


async def validate_template_data(template_id: str, user_id: str | UUID, rows: List[Dict[str, Any]], session: AsyncSession) -> Dict[str, Any]:
    template = await get_template(template_id, user_id, session)
    if not template:
        raise ValueError("Template not found")
    
    all_errors = []
    valid_count = 0
    
    for idx, row in enumerate(rows):
        errors = validate_data_row(row, template.columns, idx)
        if errors:
            all_errors.extend(errors)
        else:
            valid_count += 1
    
    return {
        "valid": len(all_errors) == 0,
        "valid_rows": valid_count,
        "invalid_rows": len(all_errors),
        "errors": all_errors
    }
