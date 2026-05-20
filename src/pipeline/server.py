from typing import Any

import uvicorn
from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from pipeline.auth import OAuthClient, OAuthManager
from pipeline.repositories.oauth_repository import OAuthRepository

app = FastAPI()

oauth_repository = OAuthRepository()
oauth_client = OAuthClient()
oauth_manager = OAuthManager("Olist ERP API v3", oauth_client, oauth_repository)


@app.get("/olist")
def auth_olist() -> RedirectResponse:
    return RedirectResponse(url=oauth_manager.authorization_url)


@app.get("/auth/olist")
def auth_olist_callback(code: str) -> dict[str, str]:
    oauth_manager.exchange_code_for_token(code)
    return {"message": "OAuth token exchanged successfully"}


def run(**kwargs: Any) -> None:
    uvicorn.run(app, **kwargs)
