from pydantic import Field

from tutorial_2025_sig_grpc.tools.pg.settings import PostgreSQLSettings
from tutorial_2025_sig_grpc.utils.settings import HashableSettings


class GRPCServerSettings(HashableSettings):
    host: str = "[::]"
    port: int = 50051


class ServerGRPCSettings(HashableSettings):
    pg: PostgreSQLSettings = Field(default_factory=PostgreSQLSettings)
