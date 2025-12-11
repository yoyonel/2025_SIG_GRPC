import asyncio
import logging
import signal

import asyncpg
import grpc
from rich.logging import RichHandler
from typer import Typer

from tutorial_2025_sig_grpc import __version__
from tutorial_2025_sig_grpc.api.search_service import SearchService
from tutorial_2025_sig_grpc.api.stub import search_pb2_grpc
from tutorial_2025_sig_grpc.tools.pg.settings import PostgreSQLSettings

FORMAT = "[%(name)s] [%(threadName)s] %(message)s"
logging.basicConfig(level="DEBUG", format=FORMAT, datefmt="[%X]", handlers=[RichHandler()])
logger = logging.getLogger("tutorial_2025_sig_grpc/server")

app = Typer()


@app.command()
def serve():
    logger.info(f"Search service, version={__version__}")
    asyncio.run(serve_async())


async def serve_async():
    settings = PostgreSQLSettings()
    pool = await asyncpg.create_pool(
        host=settings.host,
        port=settings.port,
        user=settings.user,
        password=settings.password.get_secret_value(),
        database=settings.db,
    )

    async with pool.acquire() as conn:
        # create an instance of asynchronous gRPC server
        server = grpc.aio.server()
        search_pb2_grpc.add_SearchServicer_to_server(SearchService(conn), server)
        # configure asynchronous gRPC server with host/port
        host = "[::]:50051"
        server.add_insecure_port(host)

        shutdown_event = asyncio.Event()

        def handle_signal(_sig):
            logger.info(f"🛑 Received {_sig.name}, shutting down...")
            shutdown_event.set()

        loop = asyncio.get_running_loop()
        for sig in (signal.SIGINT, signal.SIGTERM):
            loop.add_signal_handler(signal.SIGINT, lambda: handle_signal(sig))

        await server.start()
        logger.info(f"✅ gRPC async server started on {host}")

        # Attendre jusqu’au signal
        await shutdown_event.wait()

        # Arrêt avec délai de grâce pour terminer les requêtes
        await server.stop(grace=5)
        logger.info("✅ gRPC async server stopped")
