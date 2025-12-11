import logging
from contextlib import AbstractAsyncContextManager, AsyncExitStack, asynccontextmanager
from types import TracebackType
from typing import AsyncIterator, Optional, Type

from asyncpg import Connection, create_pool
from asyncpg.pool import Pool

from tutorial_2025_sig_grpc.tools.pg.settings import PostgreSQLSettings

log = logging.getLogger(__name__)


class PostgreSQLClient(AbstractAsyncContextManager):
    settings: PostgreSQLSettings
    _exit_stack: AsyncExitStack
    _pool: Optional[Pool]

    def __init__(self, settings: PostgreSQLSettings) -> None:
        self.settings = settings
        self._exit_stack = AsyncExitStack()
        self._pool = None

    async def __aenter__(self) -> "PostgreSQLClient":
        if self._pool is None:
            pool = create_pool(
                self.settings.full_url.unicode_string(),
                min_size=self.settings.min_pool_size,
                max_size=self.settings.max_pool_size,
                ssl=self.settings.ssl,
                server_settings=self.settings.server_settings,
            )
            try:
                self._pool = await self._exit_stack.enter_async_context(pool)
            except Exception as e:  # pragma: no cover
                log.error(f"Exception while creating pool: {e}")
                raise
        return self

    async def __aexit__(
        self,
        exc_type: Optional[Type[BaseException]],
        exc_value: Optional[BaseException],
        traceback: Optional[TracebackType],
    ) -> None:
        assert self._pool is not None
        await self._exit_stack.__aexit__(exc_type, exc_value, traceback)
        self._pool = None

    async def acquire(self) -> Connection:
        assert self._pool is not None
        return await self._pool.acquire()

    async def mangle_connection(self, conn: Connection) -> Connection:
        return conn

    @asynccontextmanager
    async def pop(self, existing: Optional[Connection] = None) -> AsyncIterator[Connection]:
        assert self._pool is not None
        if existing:
            yield existing
        else:
            async with self._pool.acquire() as conn:
                yield await self.mangle_connection(conn)

    async def release(self, connection: Connection):
        assert self._pool is not None
        return await self._pool.release(connection)

    @property
    def pool(self) -> Pool:
        assert self._pool is not None
        return self._pool
