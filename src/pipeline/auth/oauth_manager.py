import json
from datetime import UTC, datetime, timedelta
from typing import Any

from ..models.oauth_token import OAuthToken
from ..repositories.oauth_repository import OAuthRepository
from .oauth_client import OAuthClient


class OAuthManager:
    def __init__(self, service_name: str, client: OAuthClient, repository: OAuthRepository) -> None:
        self.service_name: str = service_name
        self.oauth_client: OAuthClient = client
        self.oauth_repository: OAuthRepository = repository

        self.authorization_url: str = self.oauth_client.authorization_url

    def exchange_code_for_token(self, code: str) -> None:
        token_data: dict[str, Any] = self.oauth_client.exchange_code_for_token(code)
        now: datetime = datetime.now(UTC)

        oauth_token: OAuthToken = OAuthToken(
            service_name=self.service_name,
            access_token=token_data["access_token"],
            refresh_token=token_data["refresh_token"],
            expires_at=now + timedelta(seconds=token_data["expires_in"]),
            refresh_expires_at=now + timedelta(seconds=token_data["refresh_expires_in"]),
            payload=json.dumps(token_data),
        )

        self.oauth_repository.save_token(oauth_token)
