from pydantic import Field

from app.schemas.base_schemas import BaseSchemas

class CreateProjectRequest(BaseSchemas):
    """
    创建项目 请求
    """
    name:str = Field(default=...,min_length=1, max_length=100,description="项目名称")

    description:str = Field(default="",max_length=200,description="项目描述")

    status:int = Field(default=1,ge=0,le=1,description="项目状态 1启用 0关闭")

    owner_id:int = Field(default=...,ge=0,description="负责人ID")

    code_prefix:str = Field(default="PROJ",min_length=1,max_length=20,deprecated="项目code前缀")


class ProjectResponse(BaseSchemas):

    id:int

    name:str

    code:str

    description:str | None

    status:int

    owner_id:int

    creator_id:int

    owner_name:str = Field(default="",description="负责人")

    creator_name:str = Field(default="",description="创建人")


class UpdateProjectRequest(BaseSchemas):

    name:str = Field(default="",min_length=1, max_length=100,description="项目名称")

    description:str = Field(default=...,min_length=1,max_length=200,description="项目描述")

    status:int = Field(default=1,ge=0,le=1,description="项目状态 1启用 0关闭")

    owner_id:int = Field(default=...,ge=0,description="负责人ID")

    code:str = Field(default="",min_length=1,max_length=100,description="项目编码")