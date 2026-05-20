from typing import Annotated

from pydantic import Field, HttpUrl, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class AuthSettings(BaseSettings):
    model_config = SettingsConfigDict(
        extra="ignore", env_prefix="olist_", env_file=".env", env_file_encoding="utf-8"
    )

    base_url: HttpUrl
    redirect_uri: HttpUrl
    authorization_url: HttpUrl
    access_token_url: HttpUrl
    refresh_token_url: HttpUrl
    client_id: Annotated[SecretStr, Field(min_length=60, max_length=60)]
    client_secret: Annotated[SecretStr, Field(min_length=32, max_length=32)]


class PostgresSettings(BaseSettings):
    model_config = SettingsConfigDict(
        extra="ignore", env_prefix="psql_", env_file=".env", env_file_encoding="utf-8"
    )

    user: str
    password: SecretStr
    host: str
    port: Annotated[int, Field(gt=0, lt=65536)]
    db_name: str


auth_settings = AuthSettings()  # type: ignore
postgres_settings = PostgresSettings()  # type: ignore
