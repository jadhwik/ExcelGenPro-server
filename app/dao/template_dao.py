from typing import List, Type
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.common.dao.base_dao import BaseDAO
from app.common.models.abstract_base_model import AbstractBaseModel
from app.models.template import Template


class TemplateDAO(BaseDAO):
    def get_model(self) -> Type[AbstractBaseModel]:
        return Template
    
    async def find_by_user_id(self, user_id: str | UUID, skip: int = 0, limit: int = 100) -> List[Template]:
        uuid_id = UUID(user_id) if isinstance(user_id, str) else user_id
        filter_dict = {"user_id": uuid_id}
        return await self.find_all(filter_dict, skip=skip, limit=limit, sort=[("created_on", -1)])

