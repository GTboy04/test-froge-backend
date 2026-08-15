

from pydantic import BaseModel, Field


class ResponseModel(BaseModel):

    code:int = Field(default=200,description="状态码")

    message:str = Field(default="操作成功",description="返回信息")

    errors: list[str] = Field(default_factory=list,description="错误消息列表")

class DataResponse[T](ResponseModel):
    data : T | None = Field(default=None,description="响应数据")


class BaseListResponse[T](ResponseModel):
    """列表数据返回结构"""
    data:list[T] = Field(default_factory=list, description="列表数据")


class PageInfo[T](BaseModel):
    """分页基础反回结构"""

    page:int = Field(default=1,ge=1,description="当前页码")

    page_size:int = Field(default=10,ge=1,le=1000,description="每页数量")

    total:int = Field(default=0,description="总数量")

class PageResponse[T](BaseListResponse[T]):
    """
    分页返回
    """
    pagination:PageInfo = Field(default_factory=PageInfo,description="分页信息")
