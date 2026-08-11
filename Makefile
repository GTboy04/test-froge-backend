# 启动

run:
	uv run uvicorn app.main:app --host 0.0.0.0 --port 8081 --reload

alembic:
	uv run alembic revision --autogenerate -m "create user table"
	uv run alembic upgrade head