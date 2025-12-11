from enum import Enum
from typing import Optional

from pydantic import PostgresDsn
from pydantic.networks import AnyUrl

from tutorial_2025_sig_grpc.utils.settings import HashableDict, HashableSecretStr, HashableSettings, passworded_url


class SSLMode(str, Enum):
    disable = "disable"
    prefer = "prefer"
    allow = "allow"
    require = "require"
    verify_ca = "verify-ca"
    verify_full = "verify-full"


class PostgreSQLSettings(HashableSettings):
    """PostgreSQL settings"""

    __settings_name__ = "db"

    host: str = "localhost"
    port: int = 5432
    user: str = "gis"
    db: str = "gisdb"
    password: Optional[HashableSecretStr] = None
    min_pool_size: int = 1
    max_pool_size: int = 10
    ssl: Optional[SSLMode] = None
    server_settings: Optional[HashableDict] = None

    url: Optional[PostgresDsn] = None

    class Config:
        env_prefix = "POSTGRES_"
        env_file = ".env.test"
        env_file_encoding = "utf-8"

    @property
    def full_url(self) -> str | AnyUrl:
        assert self.password is not None
        if self.url is not None:
            return passworded_url(self.url, self.password)
        else:
            return AnyUrl.build(
                scheme="postgres",
                username=self.user,
                password=self.password.get_secret_value(),
                host=self.host,
                port=self.port,
                path=self.db,
            )
