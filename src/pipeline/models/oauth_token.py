from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, Field


class OAuthToken(BaseModel):
    service_name: str
    access_token: str
    refresh_token: str
    expires_at: datetime
    refresh_expires_at: datetime
    payload: str
