from datetime import UTC, datetime


def generate_project_code(code_prefix:str) -> str:
    """
    生成项目编号
    """
    return f"{code_prefix}-{datetime.now(tz=UTC).strftime("%Y%m%d%H%M%S")}"

def generate_defect_code(project_prefix:str,count:int) -> str:
    """
    生成缺陷编号 项目前缀+BUG+序号
    """

    return f"{project_prefix}-BUG-{count}"