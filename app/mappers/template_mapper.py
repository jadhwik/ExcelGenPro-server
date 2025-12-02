from app.common.mappers.base_mapper import BaseMapper
from app.models.template import Template
from app.schemas.template import TemplateResponse


class TemplateMapper(BaseMapper[Template, TemplateResponse]):
    schema_class = TemplateResponse
    entity_class = Template

