from fastapi import status


class BizException(Exception):

    def __init__(self,code:int,message:str,status_code:int = status.HTTP_500_INTERNAL_SERVER_ERROR ,errors:list[str] = []):
        self.code = code
        self.message = message
        self.errors = errors
        self.status_code = status_code


