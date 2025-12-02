import re
from typing import Any
from pydantic import ConfigDict


def to_snake_case(name: str) -> str:
    s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', name)
    return re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1).lower()


def get_base_model_config() -> ConfigDict:
    return ConfigDict(
        alias_generator=to_snake_case,
        populate_by_name=True,
        from_attributes=True
    )

