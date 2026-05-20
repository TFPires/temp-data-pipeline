from pathlib import Path

from psycopg_pool import ConnectionPool
from rich import print

from .connection import get_pool


class MigrationRunner:
    def __init__(self) -> None:
        self.pool: ConnectionPool = get_pool()
        self.base_dir: Path = Path(__file__).resolve().parents[3]
        self.migrations_dir: Path = self.base_dir / "sql" / "migrations"
        self.migration_files: list[Path] = sorted(self.migrations_dir.glob("*.sql"))

    def _ensure_migrations_table(self) -> None:
        with self.pool.connection() as conn:
            with conn.cursor() as cur:
                query: str = """
                    CREATE TABLE IF NOT EXISTS public.schema_migrations (
                        version VARCHAR(255) PRIMARY KEY,
                        executed_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                    );
                """
                cur.execute(query)

    def _get_executed_versions(self) -> set[str]:
        with self.pool.connection() as conn:
            with conn.cursor() as cur:
                query = "SELECT version FROM public.schema_migrations;"
                cur.execute(query)
                return {row[0] for row in cur.fetchall()}

    def run(self) -> None:
        self._ensure_migrations_table()
        executed_migrations: set[str] = self._get_executed_versions()

        with self.pool.connection() as conn:
            for file in self.migration_files:
                version: str = file.name
                if version in executed_migrations:
                    continue

                with conn.cursor() as cur:
                    sql: str = file.read_text(encoding="utf-8")
                    cur.execute(sql)  # type: ignore
                    cur.execute(
                        "INSERT INTO public.schema_migrations (version) VALUES (%s);",
                        (version,),
                    )
                    print(f"Executed migration: {version}")
