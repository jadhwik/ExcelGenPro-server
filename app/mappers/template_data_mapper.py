from app.common.mappers.base_mapper import BaseMapper
from app.models.template_data import TemplateData
from app.schemas.template_data import TemplateDataResponse


class TemplateDataMapper(BaseMapper[TemplateData, TemplateDataResponse]):
    schema_class = TemplateDataResponse
    entity_class = TemplateData

