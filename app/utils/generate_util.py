from datetime import UTC, datetime


def generate_project_code(code_prefix:str):

    return f"{code_prefix}-{datetime.now(tz=UTC).strftime("%Y%m%d%H%M%S")}"