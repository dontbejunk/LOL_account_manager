from app.backend.domain.errors import (
    DuplicatePlayerError,
    InvalidPlayerInputError,
    PlayerNotFoundError,
)
from app.backend.domain.player import Player


class PlayerService:
    def __init__(self, repository, api_client):
        self.repository = repository
        self.api_client = api_client

    def list_players(self):
        return [player.to_dict() for player in self.repository.list_players()]

    def add_player(self, payload):
        if not isinstance(payload, dict):
            raise InvalidPlayerInputError("Player payload must be an object")

        player = self._normalize_new_player(payload)
        if self.repository.player_exists(player.player_id, player.tag_line):
            raise DuplicatePlayerError("Player already exists")

        self.repository.add_player(player)
        return {"player_id": player.player_id}

    def delete_player(self, player_id, tag_line):
        player_id = self._require_non_empty_string(player_id, "player_id")
        tag_line = self._require_non_empty_string(tag_line, "tag_line")

        if not self.repository.delete_player(player_id, tag_line):
            raise PlayerNotFoundError("Player not found")

        return {"player_id": player_id, "tag_line": tag_line}

    def refresh_players(self):
        players = self.repository.list_players()
        failed_players = []
        updated_count = 0

        for player in players:
            puuid = self.api_client.get_puuid(player.player_id, player.tag_line)
            if not puuid:
                failed_players.append(player.display_name())
                continue

            tier, rank, points = self.api_client.get_rank(puuid)
            self.repository.update_player_rank(
                player.player_id,
                player.tag_line,
                tier,
                rank,
                points,
            )
            updated_count += 1

        return {
            "updated_count": updated_count,
            "failed_players": failed_players,
        }

    def _normalize_new_player(self, payload):
        player_id = self._require_non_empty_string(payload.get("player_id"), "player_id")
        tag_line = self._require_non_empty_string(payload.get("tag"), "tag")
        note = payload.get("note", "")

        if note is None:
            note = ""
        if not isinstance(note, str):
            raise InvalidPlayerInputError("note must be a string")

        return Player(
            player_id=player_id,
            tag_line=tag_line,
            note=note,
            tier=None,
            rank=None,
            points=None,
        )

    def _require_non_empty_string(self, value, field_name):
        if not isinstance(value, str) or not value.strip():
            raise InvalidPlayerInputError(f"{field_name} is required")
        return value.strip()
