from sqlalchemy.ext.asyncio import create_async_engine,AsyncSession,async_sessionmaker
from app.core.config import settings


engine = create_async_engine(
    settings.DATABASE_URL,
    echo=True,
    pool_pre_ping = True,
)


AsyncSessionLocal = async_sessionmaker(engine,
                                       expire_on_commit=False, # 重要：防止提交后对象过期，导致延迟加载问题
                                       class_=AsyncSession )

async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()