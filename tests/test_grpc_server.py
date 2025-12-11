# tests/test_server.py
import math

import grpc
import pytest

from tutorial_2025_sig_grpc.api.stub import search_pb2, search_pb2_grpc


def point_matches(args, lng, lat, srid, tol=1e-4):
    """
    Compare args (lng, lat, srid) avec une tolérance pour les floats.
    """
    if len(args) < 3:
        return False
    a_lng, a_lat, a_srid = args
    return a_srid == srid and math.isclose(a_lng, lng, abs_tol=tol) and math.isclose(a_lat, lat, abs_tol=tol)


@pytest.mark.asyncio
async def test_search_commune_found(grpc_server):
    server, port = grpc_server
    async with grpc.aio.insecure_channel(f"localhost:{port}") as channel:
        stub = search_pb2_grpc.SearchStub(channel)
        request = search_pb2.SearchRequest(lat=48.8566, lng=2.3522, srid=4326)
        reply = await stub.search_commune(request)
        assert len(reply.responses) == 1
        assert reply.responses[0].response == "Paris"


@pytest.mark.asyncio
async def test_search_commune_not_found(grpc_server):
    server, port = grpc_server
    async with grpc.aio.insecure_channel(f"localhost:{port}") as channel:
        stub = search_pb2_grpc.SearchStub(channel)
        request = search_pb2.SearchRequest(lat=0, lng=0, srid=4326)
        reply = await stub.search_commune(request)
        assert len(reply.responses) == 0
