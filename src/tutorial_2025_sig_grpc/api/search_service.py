from asyncpg import Connection

from tutorial_2025_sig_grpc.api.stub import search_pb2, search_pb2_grpc


# https://grpc.github.io/grpc/python/grpc_asyncio.html#
class SearchService(search_pb2_grpc.SearchServicer):
    def __init__(self, conn: Connection):
        self.conn = conn

    async def search_commune(self, request, context):
        rows = await self.conn.fetch(
            """
            SELECT name
            FROM communes
            WHERE ST_Contains(
                geom,
                ST_SetSRID(ST_MakePoint($1, $2), $3)
            )
            """,
            request.lng,
            request.lat,
            request.srid,
        )
        responses = [search_pb2.SearchResponse(response=row["name"]) for row in rows]
        return search_pb2.SearchResponses(responses=responses)
