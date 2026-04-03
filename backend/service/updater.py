# TODO: Better exception info about code , details for log ...
class PlayerDataError(Exception):
    pass


class InvalidPlayerInputError(PlayerDataError):
    pass


class DuplicatePlayerError(PlayerDataError):
    pass


class PlayerNotFoundError(PlayerDataError):
    pass


class InvalidPlayerDataError(PlayerDataError):
    pass


class PlayerUpdater:
    def __init__(self, api_client, file_loader, file_path):
        self.api_client = api_client
        self.storage = file_loader
        self.file_path = file_path

    def readplayer(self):
        players = self.storage.load_data(self.file_path)
        if not isinstance(players, list):
            raise InvalidPlayerDataError("Stored player data must be a list")
        return [self._normalize_stored_player(player) for player in players]

    def delete_player(self, player_id, tag_line):
        player_id = self._require_non_empty_string(player_id, "player_id")
        tag_line = self._require_non_empty_string(tag_line, "tag_line")

        players = self.readplayer()
        updated_data = [
            player for player in players
            if not self._is_same_player(player, player_id, tag_line)
        ]

        if len(updated_data) == len(players):
            raise PlayerNotFoundError("Player not found")

        self.storage.save_data(updated_data, self.file_path)

    # first find players
    def addplayer(self, player):
        if not isinstance(player, dict):
            raise InvalidPlayerInputError("Player payload must be an object")

        players = self.readplayer()
        playerinfo = self._normalize_new_player(player)

        if any(self._is_same_player(existing_player, playerinfo["player_id"], playerinfo["tag_line"]) for existing_player in players):
            raise DuplicatePlayerError("Player already exists")

        players.append(playerinfo)
        self.storage.save_data(players, self.file_path)

    def updater_all_player(self):
        players = self.readplayer()
        updated_players = []
        failed_players = []

        for player in players:
            player_name = player.get("player_id", "")
            tag_line = player.get("tag_line", "")

            puuid = self.api_client.get_puuid(player_name, tag_line)
            if not puuid or puuid == "error":
                failed_players.append(f"{player_name}#{tag_line}")
                updated_players.append(player)
                continue

            rank_result = self.api_client.get_rank(puuid)
            if rank_result == "error":
                failed_players.append(f"{player_name}#{tag_line}")
                updated_players.append(player)
                continue

            tier, rank, points = rank_result
            player["tier"] = tier
            player["rank"] = rank
            player["points"] = points
            updated_players.append(player)

        self.storage.save_data(updated_players, self.file_path)

        return {
            "updated_count": len(updated_players) - len(failed_players),
            "failed_players": failed_players,
        }

    def _normalize_new_player(self, player):
        player_id = self._require_non_empty_string(player.get("player_id"), "player_id")
        tag_line = self._require_non_empty_string(player.get("tag"), "tag")
        note = player.get("note", "")
        if note is None:
            note = ""
        if not isinstance(note, str):
            raise InvalidPlayerInputError("note must be a string")

        return {
            "player_id": player_id,
            "tag_line": tag_line,
            "note": note,
            "tier": None,
            "rank": None,
            "points": None,
        }

    def _normalize_stored_player(self, player):
        if not isinstance(player, dict):
            raise InvalidPlayerDataError("Stored player data must be an object")

        required_fields = {"player_id", "tag_line", "note", "tier", "rank", "points"}
        missing_fields = [field for field in required_fields if field not in player]
        if missing_fields:
            raise InvalidPlayerDataError(f"Stored player data missing fields: {', '.join(sorted(missing_fields))}")

        normalized_player = {
            "player_id": self._require_non_empty_string(player["player_id"], "player_id", InvalidPlayerDataError),
            "tag_line": self._require_non_empty_string(player["tag_line"], "tag_line", InvalidPlayerDataError),
            "note": player["note"],
            "tier": player["tier"],
            "rank": player["rank"],
            "points": player["points"],
        }

        if normalized_player["note"] is None:
            normalized_player["note"] = ""
        if not isinstance(normalized_player["note"], str):
            raise InvalidPlayerDataError("Stored note must be a string")

        for field in ("tier", "rank"):
            value = normalized_player[field]
            if value is not None and not isinstance(value, str):
                raise InvalidPlayerDataError(f"Stored {field} must be a string or null")

        points = normalized_player["points"]
        if points is not None and not isinstance(points, int):
            raise InvalidPlayerDataError("Stored points must be an integer or null")

        return normalized_player

    def _require_non_empty_string(self, value, field_name, error_cls=InvalidPlayerInputError):
        if not isinstance(value, str) or not value.strip():
            raise error_cls(f"{field_name} is required")
        return value.strip()

    def _is_same_player(self, player, player_id, tag_line):
        return player["player_id"] == player_id and player["tag_line"] == tag_line
