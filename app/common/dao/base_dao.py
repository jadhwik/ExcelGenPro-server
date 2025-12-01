from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any, Type
from uuid import UUID
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete, func, and_
from sqlalchemy.orm import selectinload
from app.common.models.abstract_base_model import AbstractBaseModel, Status


class BaseDAO(ABC):
    def __init__(self, session: AsyncSession):
        self.session = session
    
    @abstractmethod
    def get_model(self) -> Type[AbstractBaseModel]:
        pass
    
    async def create(self, entity: AbstractBaseModel) -> AbstractBaseModel:
        self.session.add(entity)
        await self.session.flush()
        await self.session.refresh(entity)
        return entity
    
    async def find_by_id(self, id: str) -> Optional[AbstractBaseModel]:
        try:
            uuid_id = UUID(id) if isinstance(id, str) else id
            stmt = select(self.get_model()).where(
                and_(
                    self.get_model().id == uuid_id,
                    self.get_model().status != Status.DELETED
                )
            )
            result = await self.session.execute(stmt)
            return result.scalar_one_or_none()
        except (ValueError, TypeError):
            return None
    
    async def find_one(self, filter_dict: Dict[str, Any]) -> Optional[AbstractBaseModel]:
        stmt = select(self.get_model())
        conditions = [self.get_model().status != Status.DELETED]
        
        for key, value in filter_dict.items():
            if hasattr(self.get_model(), key):
                conditions.append(getattr(self.get_model(), key) == value)
        
        stmt = stmt.where(and_(*conditions))
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def find_all(
        self,
        filter_dict: Optional[Dict[str, Any]] = None,
        skip: int = 0,
        limit: int = 100,
        sort: Optional[List[tuple]] = None
    ) -> List[AbstractBaseModel]:
        stmt = select(self.get_model())
        conditions = [self.get_model().status != Status.DELETED]
        
        if filter_dict:
            for key, value in filter_dict.items():
                if hasattr(self.get_model(), key):
                    conditions.append(getattr(self.get_model(), key) == value)
        
        stmt = stmt.where(and_(*conditions))
        
        if sort:
            order_by_list = []
            for field, direction in sort:
                if hasattr(self.get_model(), field):
                    attr = getattr(self.get_model(), field)
                    order_by_list.append(attr.desc() if direction == -1 else attr.asc())
            if order_by_list:
                stmt = stmt.order_by(*order_by_list)
        
        stmt = stmt.offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
    
    async def update(self, id: str, update_dict: Dict[str, Any]) -> Optional[AbstractBaseModel]:
        try:
            uuid_id = UUID(id) if isinstance(id, str) else id
            
            existing = await self.find_by_id(id)
            if not existing:
                return None
            
            update_dict["updated_on"] = datetime.utcnow()
            update_dict["version"] = existing.version + 1
            
            for key, value in update_dict.items():
                if hasattr(existing, key):
                    setattr(existing, key, value)
            
            await self.session.flush()
            await self.session.refresh(existing)
            return existing
        except (ValueError, TypeError):
            return None
    
    async def delete(self, id: str, hard_delete: bool = False) -> bool:
        try:
            uuid_id = UUID(id) if isinstance(id, str) else id
            
            if hard_delete:
                stmt = delete(self.get_model()).where(self.get_model().id == uuid_id)
                result = await self.session.execute(stmt)
                await self.session.flush()
                return result.rowcount > 0
            else:
                existing = await self.find_by_id(id)
                if not existing:
                    return False
                existing.status = Status.DELETED
                existing.updated_on = datetime.utcnow()
                await self.session.flush()
                return True
        except (ValueError, TypeError):
            return False
    
    async def count(self, filter_dict: Optional[Dict[str, Any]] = None) -> int:
        stmt = select(func.count()).select_from(self.get_model())
        conditions = [self.get_model().status != Status.DELETED]
        
        if filter_dict:
            for key, value in filter_dict.items():
                if hasattr(self.get_model(), key):
                    conditions.append(getattr(self.get_model(), key) == value)
        
        stmt = stmt.where(and_(*conditions))
        result = await self.session.execute(stmt)
        return result.scalar() or 0
    
    async def exists(self, filter_dict: Dict[str, Any]) -> bool:
        count = await self.count(filter_dict)
        return count > 0
