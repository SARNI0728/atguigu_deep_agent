import asyncio

from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine, AsyncSession, async_sessionmaker
from app.conf.app_config import app_config, DBConfig
from sqlalchemy import text

class MysqlClientManager:
    # 作用是提供mysql的客户端
    def __init__(self, db_config : DBConfig):
        self.db_config = db_config
        self.engine : AsyncEngine | None = None
        self.session_factory = None

    def _get_url(self):
        return (f'mysql+asyncmy://{self.db_config.user}:{self.db_config.password}@{self.db_config.host}'
                f':{self.db_config.port}/{self.db_config.database}')

    def init(self):
        self.engine : AsyncEngine = create_async_engine(
            self._get_url(),
            pool_size= 10,
            pool_pre_ping=True
        )
        self.session_factory = async_sessionmaker(
            bind= self.engine,
            autoflush= False,
            expire_on_commit= False
        )

    async def close(self):
        await self.engine.dispose()

dw_mysql_client_manager = MysqlClientManager(app_config.db_dw)
meta_mysql_client_manager = MysqlClientManager(app_config.db_meta)

if __name__ == '__main__':
    dw_mysql_client_manager.init()
    async def test():
        async with AsyncSession(dw_mysql_client_manager.engine) as session:
            res = await session.execute(text("select * from fact_order limit 10"))
            rows = res.fetchall()
            print(rows)
    asyncio.run(test())
