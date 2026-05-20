from psycopg_pool import ConnectionPool
from psycopg.conninfo import make_conninfo

from ..config.settings import postgres_settings


_pool: ConnectionPool | None = None


def _build_conninfo() -> str:
    return make_conninfo(
        user=postgres_settings.user,
        password=postgres_settings.password.get_secret_value(),
        host=postgres_settings.host,
        port=postgres_settings.port,
        dbname=postgres_settings.db_name,
    )


def get_pool() -> ConnectionPool:
    global _pool

    if _pool is None:
        conninfo: str = _build_conninfo()
        _pool = ConnectionPool(conninfo, open=True)

    return _pool


def close_pool() -> None:
    global _pool

    if _pool is not None:
        _pool.close()
        _pool = None
