from abc import ABC, abstractmethod
from typing import TypeVar, Generic, Optional, List, Type
from uuid import UUID
from pydantic import BaseModel
from datetime import datetime

EntityType = TypeVar("EntityType")
SchemaType = TypeVar("SchemaType", bound=BaseModel)


class BaseMapper(ABC, Generic[EntityType, SchemaType]):

    schema_class: Type[SchemaType]
    entity_class: Type[EntityType]

    # ---------- PUBLIC METHODS ----------

    def to_schema(self, entity: Optional[EntityType]) -> Optional[SchemaType]:
        """Auto convert entity → schema"""
        if entity is None:
            return None

        data = {}

        for field in self.schema_class.__fields__:
            value = getattr(entity, field, None)

            # UUID → str
            if isinstance(value, UUID):
                value = str(value)

            # Enum → value
            if hasattr(value, "value"):
                value = value.value

            data[field] = value

        return self.schema_class(**data)

    def to_entity(
        self, schema: Optional[SchemaType], existing_entity: Optional[EntityType] = None
    ) -> Optional[EntityType]:
        """Auto convert schema → entity"""
        if schema is None:
            return None

        source = schema.dict()

        if existing_entity:
            entity = existing_entity
        else:
            entity = self.entity_class()

        for key, value in source.items():

            # str → UUID
            if isinstance(value, str):
                try:
                    value = UUID(value)
                except:
                    pass

            setattr(entity, key, value)

        return entity

    # ---------- LIST HELPERS ----------
    def to_schema_list(self, entities: List[EntityType]) -> List[SchemaType]:
        return [self.to_schema(e) for e in entities if e]

    def to_entity_list(self, schemas: List[SchemaType]) -> List[EntityType]:
        return [self.to_entity(s) for s in schemas if s]
