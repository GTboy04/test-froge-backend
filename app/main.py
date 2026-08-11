from contextlib import asynccontextmanager
from tkinter.messagebox import RETRY

from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError

from app.api.v1.api import api_router
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings

from app.utils.response import error_response

from fastapi import status

from app.core.exception import BizException

from asyncpg.exceptions import NotNullViolationError


# ==================== 初始化 ====================
@asynccontextmanager
async def lifespan(_: FastAPI):
    print("启动")
    yield
    print("关闭")


def create_app():

    app = FastAPI(
        title="TestForge",
        description="测试平台后端接口服务",
        version="0.1.0",
        lifespan=lifespan,
    )

    return app


app = create_app()

app.include_router(api_router, prefix=settings.API_PREFIX)

# ==================== 中间件 ====================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== 异常处理器 ====================
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):

    errors = exc.errors()

    return error_response(
        code=422,
        message="参数校验失败",
        errors=[errors[0]["msg"]],  # type: ignore
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
    )


@app.exception_handler(BizException)
async def biz_exception_handler(request: Request, exc: BizException):
    """
    业务异常处理器
    """
    return error_response(
        message=exc.message,
        code=exc.code,
        errors=exc.errors,
        status_code=exc.status_code,
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):

    return error_response(code=401, errors=[str(exc)], status_code=exc.status_code)


@app.exception_handler(Exception)
async def global_exception_handler(requestL: Request, exc: Exception):

    return error_response(
        "服务器内部错误",
        code=500,
        errors=[str(exc)],
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )


# 这个错误是sqlalchemy提供的数据库完整性约束异常。
@app.exception_handler(IntegrityError)
async def integrity_error_handler(request: Request, exc: IntegrityError):

    if isinstance(exc.orig, NotNullViolationError):
        return error_response(
            code=400,
            message="必填字段不能为空",
            errors=[str(exc.orig)],
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    return error_response(
        code=400,
        errors=[str(exc.orig)],
        message="数据库约束错误",
        status_code=status.HTTP_400_BAD_REQUEST,
    )

    # TODO ValidationError
    """
    {'type': 'less_than_equal', 'loc': ('page_size',), 'msg': 'Input should be less than or equal to 1', 'input': 10, 'ctx': {'le': 1}, 'url': 'https://errors.pydantic.dev/2.13/v/less_than_equal'}
    """


@app.exception_handler(ValidationError)
async def validation_error_handler(request: Request, exc: ValidationError):

    return error_response(code=400, errors=[str(error) for error in exc.errors()])
