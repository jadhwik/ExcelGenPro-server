from typing import Optional, Type
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from app.common.dao.base_dao import BaseDAO
from app.common.models.abstract_base_model import AbstractBaseModel, Status
from app.models.user import User


class UserDAO(BaseDAO):
    def get_model(self) -> Type[AbstractBaseModel]:
        return User
    
    async def find_by_email(self, email: str) -> Optional[User]:
        stmt = select(User).where(
            and_(
                User.email == email,
                User.status != Status.DELETED
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

