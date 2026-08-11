
from typing import Any

from fastapi import status
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from pydantic import Field

from app.schemas.response import DataResponse, PageInfo, PageResponse


def success_response(
        data:Any = None,
        message:str = "操作成功",
        code:int = 200,
        status_code:int = status.HTTP_200_OK
):
    if isinstance(data,list):
        pass
    else:
        response = DataResponse(code=code,message=message,data=data)

    return JSONResponse(status_code=status_code,content=jsonable_encoder(response.model_dump()))

def error_response(
    message:str = "操作失败",
    code:int = 500,
    errors:list[str] | None = None,
    status_code:int = status.HTTP_500_INTERNAL_SERVER_ERROR
) -> JSONResponse:

    response = DataResponse(code=code,errors=errors or [],message=message)
    return JSONResponse(status_code=status_code,content=jsonable_encoder(response.model_dump()))    

def pagination_response[T](
        data:list[T], 
        total:int,
        page:int,
        page_size:int,
        message:str = "操作成功",
        code:int = 200,
        status_code:int = status.HTTP_200_OK
) -> JSONResponse:
    print("参数：",page,)
    pagination = PageInfo(page=page,page_size=page_size,total=total)
    response = PageResponse(code=code,message=message,data=data,pagination=pagination)

    return JSONResponse(status_code=status_code,content=jsonable_encoder(response.model_dump()))