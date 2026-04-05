import os
import sqlite3

from app.backend.domain.errors import DuplicatePlayerError, InvalidPlayerDataError
from app.backend.domain.player import Player


class SQLitePlayerRepository:
    def __init__(self, db_path):
        self.db_path = db_path

    def initialize(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS players (
                    player_id TEXT NOT NULL,
                    tag_line TEXT NOT NULL,
                    note TEXT NOT NULL DEFAULT '',
                    tier TEXT NULL,
                    rank TEXT NULL,
                    points INTEGER NULL,
                    PRIMARY KEY (player_id, tag_line)
                )
                """
            )
            connection.commit()

    def list_players(self):
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT player_id, tag_line, note, tier, rank, points
                FROM players
                ORDER BY rowid ASC
                """
            ).fetchall()

        return [self._row_to_player(row) for row in rows]

    def player_exists(self, player_id, tag_line):
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT 1
                FROM players
                WHERE player_id = ? AND tag_line = ?
                LIMIT 1
                """,
                (player_id, tag_line),
            ).fetchone()

        return row is not None

    def add_player(self, player):
        try:
            with self._connect() as connection:
                connection.execute(
                    """
                    INSERT INTO players (player_id, tag_line, note, tier, rank, points)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        player.player_id,
                        player.tag_line,
                        player.note,
                        player.tier,
                        player.rank,
                        player.points,
                    ),
                )
                connection.commit()
        except sqlite3.IntegrityError as exc:
            raise DuplicatePlayerError("Player already exists") from exc

    def delete_player(self, player_id, tag_line):
        with self._connect() as connection:
            cursor = connection.execute(
                """
                DELETE FROM players
                WHERE player_id = ? AND tag_line = ?
                """,
                (player_id, tag_line),
            )
            connection.commit()

        return cursor.rowcount > 0

    def update_player_rank(self, player_id, tag_line, tier, rank, points):
        with self._connect() as connection:
            connection.execute(
                """
                UPDATE players
                SET tier = ?, rank = ?, points = ?
                WHERE player_id = ? AND tag_line = ?
                """,
                (tier, rank, points, player_id, tag_line),
            )
            connection.commit()

    def _connect(self):
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _row_to_player(self, row):
        player = Player.from_db_row(row)

        if not isinstance(player.note, str):
            raise InvalidPlayerDataError("Stored note must be a string")
        if player.tier is not None and not isinstance(player.tier, str):
            raise InvalidPlayerDataError("Stored tier must be a string or null")
        if player.rank is not None and not isinstance(player.rank, str):
            raise InvalidPlayerDataError("Stored rank must be a string or null")
        if player.points is not None and not isinstance(player.points, int):
            raise InvalidPlayerDataError("Stored points must be an integer or null")

        return player
