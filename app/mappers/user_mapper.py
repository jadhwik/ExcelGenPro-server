from app.common.mappers.base_mapper import BaseMapper
from app.models.user import User
from app.schemas.user import UserResponse


class UserMapper(BaseMapper[User, UserResponse]):
    schema_class = UserResponse
    entity_class = User

