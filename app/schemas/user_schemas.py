from pydantic import BaseModel,Field,ConfigDict

from app.schemas.base_schemas import BaseSchemas

class LoginRequest(BaseSchemas):

    username:str

    password:str 

class RegisterRequest(BaseSchemas):

    email:str

    username:str

    password:str

    confirm_password:str


class Token(BaseSchemas):
    """返回token"""
    access_token:str

    token_type:str

    expires_in:int


class UserResponse(BaseSchemas):

    id:int | None = None

    username:str | None = None

    email:str| None = None

    nickname:str | None = None

    phone: str | None = None

    status: int | None = None

class SimpleUserResponse(BaseSchemas):

    id:int | None = None

    username:str | None = None