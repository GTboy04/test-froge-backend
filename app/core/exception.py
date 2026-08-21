from enum import Enum

from fastapi import status


class BizException(Exception):
    """
    自定义业务异常
    """
    def __init__(self,code:int,message:str,status_code:int = status.HTTP_500_INTERNAL_SERVER_ERROR ,errors:list[str] | None = None):
        self.code = code
        self.message = message
        self.errors = errors or []
        self.status_code = status_code

        super().__init__(self.message)


class BizEnum(Enum):
    """
    业务异常编码
    """
    # ---------------------------------- PROJECT --------------------------------- #
    PROJECT_NOT_FOUND = (1001,"项目不存在")
    PROJECT_EXISTS = (1002,"项目已存在")
    PROJECT_CREATE_ERROR = (1003,"项目创建异常")
    PROJECT_UPDATE_ERROR = (1004,"项目更新异常")

    # ------------------------------ PROJECT_VERSION ----------------------------- #
    PROJECT_VERSION_EXISTS = (2001,"项目版本已存在")


    # ---------------------------------- DEFECT ---------------------------------- #
    DEFECT_NOT_FOUND = (3001,"缺陷不存在")
    DEFECT_UPDATE_ERROR = (3002,"缺陷更新异常")




    def __init__(self,code:int,message:str):
        self.code = code
        self.message = message
