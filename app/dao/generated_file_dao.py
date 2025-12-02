from typing import List, Type
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.common.dao.base_dao import BaseDAO
from app.common.models.abstract_base_model import AbstractBaseModel
from app.models.generated_file import GeneratedFile


class GeneratedFileDAO(BaseDAO):
    def get_model(self) -> Type[AbstractBaseModel]:
        return GeneratedFile
    
    async def find_by_user_id(self, user_id: str | UUID, skip: int = 0, limit: int = 100) -> List[GeneratedFile]:
        uuid_id = UUID(user_id) if isinstance(user_id, str) else user_id
        filter_dict = {"user_id": uuid_id}
        return await self.find_all(filter_dict, skip=skip, limit=limit, sort=[("created_on", -1)])
    
    async def find_by_template_id(self, template_id: str | UUID) -> List[GeneratedFile]:
        uuid_id = UUID(template_id) if isinstance(template_id, str) else template_id
        filter_dict = {"template_id": uuid_id}
        return await self.find_all(filter_dict)

