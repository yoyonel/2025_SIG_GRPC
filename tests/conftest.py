import logging
from pathlib import Path

import asyncpg
import grpc
import pytest

from tutorial_2025_sig_grpc.api.search_service import SearchService
from tutorial_2025_sig_grpc.api.stub import search_pb2_grpc
from tutorial_2025_sig_grpc.tools.pg.settings import PostgreSQLSettings

CURRENT_DIR = Path(__file__).resolve().parent
logger = logging.getLogger(__name__)


class RollbackException(Exception):
    """
    Exception thrown for releasing the PG connection *and* rolling back transactions
    """


@pytest.fixture
async def pg_conn():
    """Fixture qui retourne un pool asyncpg connecté au conteneur PostGIS."""
    settings = PostgreSQLSettings()
    pool = await asyncpg.create_pool(
        user=settings.user,
        password=settings.password.get_secret_value(),
        database=settings.db,
        host=settings.host,
        port=settings.port,
    )

    # Init schéma + data de test
    async with pool.acquire() as conn:
        # await conn.execute("""
        #     CREATE EXTENSION IF NOT EXISTS postgis;
        #     DROP TABLE IF EXISTS communes;
        #     CREATE TABLE communes (
        #         id SERIAL PRIMARY KEY,
        #         name TEXT,
        #         geom GEOMETRY(POLYGON, 4326)
        #     );
        #     INSERT INTO communes (name, geom)
        #     VALUES (
        #         'Paris',
        #         ST_GeomFromText(
        #             'POLYGON((2.2 48.8, 2.6 48.8, 2.6 49.0, 2.2 49.0, 2.2 48.8))',
        #             4326
        #         )
        #     );
        # """)
        # yield conn
        try:
            async with conn.transaction():
                files = [
                    "fixtures/test_data.sql",  #
                ]
                files = map(lambda f: CURRENT_DIR / Path(f), files)
                for filename in files:
                    with filename.open() as f:
                        await conn.execute(f.read())
                yield conn
                raise RollbackException()
        except RollbackException:
            logger.debug("MDM Child Connection rolled back")
    # yield pool
    await pool.close()


@pytest.fixture
async def grpc_server(pg_conn):
    server = grpc.aio.server()
    search_pb2_grpc.add_SearchServicer_to_server(SearchService(pg_conn), server)
    port = server.add_insecure_port("[::]:0")
    await server.start()
    yield server, port
    await server.stop(None)
