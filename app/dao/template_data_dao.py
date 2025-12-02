from typing import List, Dict, Any, Type
from uuid import UUID
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, and_
from app.common.dao.base_dao import BaseDAO
from app.common.models.abstract_base_model import AbstractBaseModel, Status
from app.models.template_data import TemplateData


class TemplateDataDAO(BaseDAO):
    def get_model(self) -> Type[AbstractBaseModel]:
        return TemplateData
    
    async def find_by_template_id(self, template_id: str | UUID, user_id: str | UUID) -> List[Dict[str, Any]]:
        template_uuid = UUID(template_id) if isinstance(template_id, str) else template_id
        user_uuid = UUID(user_id) if isinstance(user_id, str) else user_id
        
        stmt = select(TemplateData).where(
            and_(
                TemplateData.template_id == template_uuid,
                TemplateData.user_id == user_uuid,
                TemplateData.status != Status.DELETED
            )
        ).order_by(TemplateData.created_on.asc())
        
        result = await self.session.execute(stmt)
        rows = result.scalars().all()
        return [row.row_data for row in rows]
    
    async def delete_by_template_id(self, template_id: str | UUID) -> int:
        template_uuid = UUID(template_id) if isinstance(template_id, str) else template_id
        
        stmt = delete(TemplateData).where(TemplateData.template_id == template_uuid)
        result = await self.session.execute(stmt)
        await self.session.flush()
        return result.rowcount
    
    async def insert_many(self, documents: List[Dict[str, Any]]) -> None:
        if documents:
            entities = []
            for doc in documents:
                entity = TemplateData(
                    template_id=UUID(doc["template_id"]) if isinstance(doc["template_id"], str) else doc["template_id"],
                    user_id=UUID(doc["user_id"]) if isinstance(doc["user_id"], str) else doc["user_id"],
                    row_data=doc["row_data"],
                    created_on=doc.get("created_on", datetime.utcnow()),
                    version=doc.get("version", 1),
                    status=Status(doc.get("status", "active"))
                )
                entities.append(entity)
            
            self.session.add_all(entities)
            await self.session.flush()

