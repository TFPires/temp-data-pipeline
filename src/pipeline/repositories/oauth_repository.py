from datetime import datetime

from psycopg_pool import ConnectionPool

from ..db import get_pool
from ..models.oauth_token import OAuthToken


class OAuthRepository:
    def __init__(self) -> None:
        self.pool: ConnectionPool = get_pool()

    def save_token(self, token: OAuthToken):
        with self.pool.connection() as conn:
            with conn.cursor() as cur:
                query: str = """
                    INSERT INTO oauth_tokens (service_name, access_token, refresh_token, expires_at, refresh_expires_at, payload) 
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (service_name) 
                    DO UPDATE SET
                        access_token = EXCLUDED.access_token,
                        refresh_token = EXCLUDED.refresh_token,
                        expires_at = EXCLUDED.expires_at,
                        refresh_expires_at = EXCLUDED.refresh_expires_at,
                        updated_at = NOW();
                """
                cur.execute(
                    query,
                    (
                        token.service_name,
                        token.access_token,
                        token.refresh_token,
                        token.expires_at,
                        token.refresh_expires_at,
                        token.payload,
                    ),
                )

    def get_token(self, service_name: str) -> OAuthToken | None:
        with self.pool.connection() as conn:
            with conn.cursor() as cur:
                query: str = """
                    SELECT service_name, access_token, refresh_token, expires_at, refresh_expires_at, payload
                    FROM oauth_tokens
                    WHERE service_name = %s;
                """
                cur.execute(query, (service_name,))
                row: tuple[str, str, str, datetime, datetime, str] | None = cur.fetchone()
                if row:
                    return OAuthToken(
                        service_name=row[0],
                        access_token=row[1],
                        refresh_token=row[2],
                        expires_at=row[3],
                        refresh_expires_at=row[4],
                        payload=row[5],
                    )
        return None
