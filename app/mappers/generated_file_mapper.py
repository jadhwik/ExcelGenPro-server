from typing import Optional
from uuid import UUID
from app.common.mappers.base_mapper import BaseMapper
from app.models.generated_file import GeneratedFile
from app.schemas.excel import GeneratedFileResponse


class GeneratedFileMapper(BaseMapper[GeneratedFile, GeneratedFileResponse]):
    schema_class = GeneratedFileResponse
    entity_class = GeneratedFile
    
    def to_schema(self, entity: Optional[GeneratedFile]) -> Optional[GeneratedFileResponse]:
        if entity is None:
            return None
        
        data = {}
        
        for field in self.schema_class.__fields__:
            if field == "download_url":
                download_url = None
                if entity.file_status == "completed" and entity.id:
                    download_url = f"/api/v1/files/{entity.id}/download"
                data[field] = download_url
            else:
                value = getattr(entity, field, None)
                
                if isinstance(value, UUID):
                    value = str(value)
                
                if hasattr(value, "value"):
                    value = value.value
                
                data[field] = value
        
        return self.schema_class(**data)

