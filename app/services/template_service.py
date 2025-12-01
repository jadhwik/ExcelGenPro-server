from typing import List, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.common.dao.template_dao import TemplateDAO
from app.models.template import Template
from app.utils.logger import logger


async def create_template(user_id: str | UUID, template_data: dict, session: AsyncSession) -> Template:
    template_dao = TemplateDAO(session)
    uuid_id = UUID(user_id) if isinstance(user_id, str) else user_id
    template = Template(
        user_id=uuid_id,
        name=template_data["name"],
        columns=template_data["columns"],
        formula_columns=template_data.get("formula_columns", []),
        summary_rows=template_data.get("summary_rows", [])
    )
    
    template = await template_dao.create(template)
    await session.commit()
    
    logger.info(f"Template created: {template.name} by user {user_id}")
    return template


async def get_template(template_id: str, user_id: str | UUID, session: AsyncSession) -> Optional[Template]:
    template_dao = TemplateDAO(session)
    uuid_id = UUID(user_id) if isinstance(user_id, str) else user_id
    try:
        template = await template_dao.find_by_id(template_id)
        if not template or template.user_id != uuid_id:
            return None
        return template
    except Exception as e:
        logger.error(f"Error getting template: {e}")
        return None


async def update_template(template_id: str, user_id: str | UUID, update_data: dict, session: AsyncSession) -> Optional[Template]:
    template = await get_template(template_id, user_id, session)
    if not template:
        return None
    
    template_dao = TemplateDAO(session)
    update_dict = {}
    if "name" in update_data:
        update_dict["name"] = update_data["name"]
    if "columns" in update_data:
        update_dict["columns"] = update_data["columns"]
    if "formula_columns" in update_data:
        update_dict["formula_columns"] = update_data["formula_columns"]
    if "summary_rows" in update_data:
        update_dict["summary_rows"] = update_data["summary_rows"]
    
    result = await template_dao.update(template_id, update_dict)
    await session.commit()
    return result


async def delete_template(template_id: str, user_id: str | UUID, session: AsyncSession) -> bool:
    template = await get_template(template_id, user_id, session)
    if not template:
        return False
    
    template_dao = TemplateDAO(session)
    result = await template_dao.delete(template_id)
    await session.commit()
    
    if result:
        logger.info(f"Template deleted: {template_id} by user {user_id}")
    
    return result


async def list_templates(user_id: str | UUID, session: AsyncSession, skip: int = 0, limit: int = 100) -> List[Template]:
    template_dao = TemplateDAO(session)
    return await template_dao.find_by_user_id(user_id, skip=skip, limit=limit)
