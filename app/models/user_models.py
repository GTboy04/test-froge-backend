
from sqlalchemy import Boolean, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel


class User(BaseModel):
    __tablename__ = "user"

    username: Mapped[str] = mapped_column(
        String(50), nullable=False, unique=True, comment="用户名"
    )

    password_hash: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="加密 密码"
    )

    email: Mapped[str | None] = mapped_column(String(50), nullable=True, comment="邮箱")

    phone: Mapped[str | None] = mapped_column(
        String(20), nullable=True, comment="手机号"
    )

    nickname: Mapped[str | None] = mapped_column(
        String(50), nullable=True, comment="昵称"
    )

    avatar: Mapped[str | None] = mapped_column(
        String(255), nullable=True, comment="头像"
    )

    status: Mapped[int] = mapped_column(default=1, comment="状态")

    is_superuser: Mapped[bool] = mapped_column(
        Boolean, default=False, comment="超级管理员"
    )

    token_version: Mapped[int] = mapped_column(default=1, comment="token版本")
