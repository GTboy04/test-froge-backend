import re

from pydantic import Field, field_validator

from app.schemas.base_schemas import BaseSchemas

class CreateProjectRequest(BaseSchemas):
    """
    创建项目请求
    """
    name:str = Field(default=...,min_length=1, max_length=100,description="项目名称")

    description:str = Field(default="",max_length=200,description="项目描述")

    status:int = Field(default=1,ge=0,le=1,description="项目状态 1启用 0关闭")

    owner_id:int = Field(default=...,ge=0,description="负责人ID")

    code_prefix:str = Field(default="PROJ",min_length=1,max_length=20,deprecated="项目code前缀")


class ProjectResponse(BaseSchemas):
    """
    创建/更新项目返回
    """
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

    """
    更新项目请求
    """
    name:str = Field(default="",min_length=1, max_length=100,description="项目名称")

    description:str = Field(default=...,min_length=1,max_length=200,description="项目描述")

    status:int = Field(default=1,ge=0,le=1,description="项目状态 1启用 0关闭")

    owner_id:int = Field(default=...,ge=0,description="负责人ID")

    code:str = Field(default="",min_length=1,max_length=100,description="项目编码")


class CreateProjectVersionRquest(BaseSchemas):
    """
    创建项目版本请求体结构
    """

    project_id:int = Field(default=...,ge=1,description="所属项目ID")

    name:str = Field(default=...,min_length=1,max_length=100,description="版本名称")

    code:str = Field(default=...,min_length=1,max_length=100,description="版本编码")

    description:str = Field(default="",max_length=200,description="版本描述")

    status:int = Field(default=1,ge=0,le=1,description="版本状态 1启用 0关闭")

    @field_validator("code")
    @classmethod
    def validate_code(cls,value:str) -> str:
        pattern = r"^V\s+\d+\.\d+\.\d+$"
        is_match = re.match(pattern,value)
        if is_match is None:
            raise ValueError("版本编码格式不正确 例: V 1.0.0")
        return value

class ProjectVersionResponse(BaseSchemas):
    """
    项目版本 响应结构体
    """

    id:int = Field(default=...,ge=1,description="版本ID")

    project_id:int = Field(default=...,ge=1,description="所属项目ID")

    name:str = Field(default=...,min_length=1,max_length=100,description="版本名称")

    code:str = Field(default=...,min_length=1,max_length=100,description="版本编码")

    description:str | None = Field(default="",max_length=200,description="版本描述")

    status:int = Field(default=1,ge=0,le=1,description="版本状态 1启用 0关闭")