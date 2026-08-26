from email.policy import default
from operator import le
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user_models import User
from app.schemas.response import DataResponse
from app.schemas.user_schemas import LoginRequest, RegisterRequest, Token, UserResponse
from app.services.user_service import UserServices
from app.utils.response import error_response, pagination_response, success_response


router = APIRouter()

oauth2_shceme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token")

async def get_login_form(request:Request) -> LoginRequest:
    content_type = request.headers.get("Content-Type","")

    if "application/json" in content_type:
        data=await request.json()
        return LoginRequest.model_validate(data)

    if "application/x-www-form-urlencoded" in content_type:
        form=await request.form()

        return LoginRequest(
            username=str(form.get("username")),
            password=str(form.get("password"))
        )

    raise ValueError("不支持的请求类型")


@router.post("/token")
async def token(form:Annotated[OAuth2PasswordRequestForm,Depends()],db:AsyncSession=Depends(get_db)):
    user_service = UserServices()

    user = await user_service.authenticate(form.username,form.password,db=db)
    token = await user_service.generate_token(user=user)

    return token

@router.post("/login",response_model=DataResponse[Token])
async def login(login_form:Annotated[LoginRequest,Depends(get_login_form)],db:AsyncSession=Depends(get_db)): 
    user_service = UserServices()

    try:
        user = await user_service.authenticate(login_form.username,login_form.password,db=db)
        token = await user_service.generate_token(user=user)
        return success_response(token)
    except ValueError as exc:
        return error_response(str(exc),code=400,status_code=status.HTTP_400_BAD_REQUEST)



@router.post("/register",response_model=DataResponse[UserResponse])
async def register(register:RegisterRequest,db:AsyncSession = Depends(get_db)):

    try:
        user_service = UserServices()
        user = await user_service.register(register=register,db=db)
        return success_response(data=UserResponse(id=user.id,username=user.username,email=user.email,nickname=user.nickname,phone=user.phone,status=user.status))
    except ValueError as exc:
        return error_response(message=str(exc),code=400,status_code=status.HTTP_400_BAD_REQUEST)
    except Exception as exc:
        return error_response(message="注册失败",code=500,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,errors=[str(exc)])


@router.post("/refresh",response_model=DataResponse[Token])
async def refresh_token():
    pass


@router.get("/current_user",response_model=DataResponse[UserResponse])
async def current_user(current_user:Annotated[User,Depends(get_current_user)]):
    return success_response(UserResponse().model_validate(current_user))

