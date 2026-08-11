
from sqlalchemy import select
from app.models.user_models import User
from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends, HTTPException,status
from jose import JWTError
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.security import decode_access_token
from app.core.database import get_db

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token")


async def get_current_user(token:str = Depends(oauth2_scheme),db:AsyncSession = Depends(get_db)):

    credentials_exception = HTTPException(
        status_code= status.HTTP_401_UNAUTHORIZED,
        detail="无效的认证凭据",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = decode_access_token(token=token)
        if payload is None:
            raise credentials_exception
        
        username = payload.get("sub")
        token_version = payload.get("token_version")

        if token_version is None:
            raise credentials_exception
        
        if username is None:
            raise credentials_exception

    except JWTError:
        raise credentials_exception

    result = await db.execute(select(User).where(User.username==username))

    user = result.scalar_one_or_none()

    if user is None:
        raise credentials_exception

    if user.token_version != token_version:
        raise credentials_exception

    return user
    
    