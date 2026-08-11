from sqlalchemy.orm import DeclarativeBase,Mapped,mapped_column
from sqlalchemy import Integer,DateTime
from datetime import datetime,timezone, UTC


def utc_now():
    """
    获取UTC时间
    """
    return datetime.now(UTC)

class Base(DeclarativeBase):
    """
    SQLAlchemy ORM 基础类
    """
    pass


class IDMixin:
    """
    主键
    """
    id:Mapped[int] = mapped_column(Integer,primary_key=True,autoincrement=True, index=True,comment="主键")

class TimeMixin:
    """
    时间
    """
    created_at:Mapped[datetime] = mapped_column(DateTime(timezone=True),default=utc_now,comment="创建时间",nullable=False,)
    updated_at:Mapped[datetime] = mapped_column(DateTime(timezone=True),default=utc_now,onupdate=utc_now,comment="创建时间",nullable=False,)

class SoftDeleteMixin:
    """
    软删除
    """
    is_deleted:Mapped[bool] = mapped_column(default=False,nullable=False,comment="是否删除")

class BaseModel(Base,IDMixin,TimeMixin):
    # __abstract__ = True 的作用就是标记该类为抽象模板，让 SQLAlchemy 不在数据库中为其创建表，仅用于让子类继承公共字段。
    __abstract__ = True


    