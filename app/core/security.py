from datetime import UTC, datetime, timedelta

from fastapi import HTTPException
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import status

from app.core.config import settings

pwd_context = CryptContext(
    schemes=["bcrypt"], # 指定使用的加密算法
    deprecated="auto"   # 自动处理过时算法
)

# ======================
# 密码处理
# ======================

def hash_password(password:str):

    return pwd_context.hash(password)

def verify_password(plain_password:str,hashed_password:str):

    return pwd_context.verify(plain_password,hashed_password)


# ======================
# JWT
# ======================

def create_access_token(data:dict,expires_delta:timedelta | None=None):

    to_encode = data.copy()

    if expires_delta:

        expire = datetime.now(UTC)+expires_delta

    else:

        expire =datetime.now(UTC) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update(
        {
            "exp":expire
        }
    )

    encode_jwt = jwt.encode(
        to_encode,
        settings.JWT_SECRET_KEY,
        settings.JWT_ALGORITHM
    )

    return encode_jwt

def decode_access_token(token:str):

    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[
                settings.JWT_ALGORITHM
            ]
        )

        return payload

    except JWTError as e:

        print(f"decode error: {e}")

        raise HTTPException(detail="token 过期",status_code=status.HTTP_401_UNAUTHORIZED)