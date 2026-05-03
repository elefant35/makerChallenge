from typing import Any

from app.database import Database


DEFAULT_MEDIUMS = ("paint", "clay", "glass", "game development")


class MediumRepository:
    """Manage medium records in Postgres."""

    def __init__(self, database: Database) -> None:
        self.database = database

    def create_table(self) -> None:
        with self.database.connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS mediums (
                    id BIGSERIAL PRIMARY KEY,
                    name TEXT NOT NULL UNIQUE,
                    CONSTRAINT mediums_name_not_blank CHECK (length(trim(name)) > 0)
                )
                """
            )

    def seed_default_mediums(self) -> list[dict[str, Any]]:
        return self.add_mediums(list(DEFAULT_MEDIUMS))

    def add_mediums(self, names: list[str]) -> list[dict[str, Any]]:
        stored_mediums: list[dict[str, Any]] = []

        with self.database.connection() as connection:
            with connection.cursor() as cursor:
                for name in names:
                    cursor.execute(
                        """
                        INSERT INTO mediums (name)
                        VALUES (%s)
                        ON CONFLICT (name) DO UPDATE SET name = EXCLUDED.name
                        RETURNING id, name
                        """,
                        (name,),
                    )
                    stored_mediums.append(dict(cursor.fetchone()))

        return stored_mediums
