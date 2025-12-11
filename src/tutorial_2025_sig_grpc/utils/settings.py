import urllib.parse as parse
from typing import Optional

from pydantic.types import SecretStr
from pydantic_settings import BaseSettings


def passworded_url(url: str, password: SecretStr, username: Optional[str] = None) -> str:
    parsed_url = parse.urlparse(url)

    port_part = f":{parsed_url.port}" if parsed_url.port else ""
    replaced = parsed_url._replace(
        netloc="{}:{}@{}{}".format(
            parsed_url.username or username, password.get_secret_value(), parsed_url.hostname, port_part
        )
    )
    return replaced.geturl()


class HashableSecretStr(SecretStr):
    def __hash__(self):
        return hash(self.get_secret_value())


class HashableDict(dict):
    def __hash__(self):
        return hash(frozenset(self.items()))


class HashableSettings(BaseSettings):
    def __hash__(self):
        return hash((type(self),) + tuple(self.__dict__.values()))

    def __eq__(self, o: object) -> bool:
        return isinstance(o, self.__class__) and self.dict() == o.dict()
