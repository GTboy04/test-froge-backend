from fastapi import APIRouter
from app.api.v1.endpoint import (
    auth_api,
    defect_api,
    project_api,
    user_api
)


api_router = APIRouter()

api_router.include_router(auth_api.router, prefix="/auth", tags=["用户 认证"])


api_router.include_router(project_api.router, prefix="/project", tags=["测试项目"])

api_router.include_router(user_api.router, prefix="/users", tags=["用户管理"])

api_router.include_router(defect_api.router,prefix="/defect",tags=["缺陷管理"])