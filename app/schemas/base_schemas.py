
from pydantic import BaseModel
from pydantic import ConfigDict


class BaseSchemas(BaseModel):
        model_config = ConfigDict(
        from_attributes = True
    )  