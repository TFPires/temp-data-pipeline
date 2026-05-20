from typing import Any

import httpx

from ..config.settings import auth_settings


class OAuthClient:
    def __init__(self) -> None:
        self.redirect_uri: str = str(auth_settings.redirect_uri)
        self._authorization_url = str(auth_settings.authorization_url)
        self.access_token_url = str(auth_settings.access_token_url)
        self.refresh_token_url = str(auth_settings.refresh_token_url)
        self.client_id: str = auth_settings.client_id.get_secret_value()
        self.client_secret: str = auth_settings.client_secret.get_secret_value()

        timeout = httpx.Timeout(connect=5.0, read=15.0, write=15.0, pool=5.0)
        self.client = httpx.Client(
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=timeout,
        )

    @property
    def authorization_url(self) -> str:
        url = httpx.URL(
            self._authorization_url,
            params={
                "client_id": self.client_id,
                "redirect_uri": self.redirect_uri,
                "scope": "openid",
                "response_type": "code",
            },
        )
        return str(url)

    def _request_token(self, url: str, data: dict[str, Any]):
        try:
            response: httpx.Response = self.client.post(url, data=data)
            response.raise_for_status()
            body: dict[str, Any] = response.json()
        except Exception as e:
            raise RuntimeError(f"Failed to request token: {e}")

        if "error" in body:
            description = body.get("error_description", "No description provided")
            raise RuntimeError(f"Token request error: {body['error']} - {description}")

        return body

    def exchange_code_for_token(self, code: str) -> dict[str, Any]:
        if not code:
            raise ValueError("Authorization code is required to exchange for access token")

        payload: dict[str, Any] = {
            "grant_type": "authorization_code",
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "redirect_uri": self.redirect_uri,
            "code": code,
        }

        return self._request_token(self.access_token_url, payload)

    def refresh_access_token(self, refresh_token: str) -> dict[str, Any]:
        if not refresh_token:
            raise ValueError("Refresh token is required to refresh access token")

        payload: dict[str, Any] = {
            "grant_type": "refresh_token",
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "refresh_token": refresh_token,
        }

        return self._request_token(self.refresh_token_url, payload)

    def close(self) -> None:
        self.client.close()
