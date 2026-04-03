class PlayerUpdater:
    def __init__(self, api_client, file_loader, file_path):
        self.api_client = api_client
        self.storage = file_loader
        self.file_path = file_path

    def readplayer(self):
        data = self.storage.load_data(self.file_path)
        return data

    def delete_player(self, player_id):
        players = self.storage.load_data(self.file_path)
        updated_data = [p for p in players if p["player_id"] != player_id]
        self.storage.save_data(updated_data, self.file_path)

    def addplayer(self, player):
        players = self.storage.load_data(self.file_path)

        playerinfo = {
            "player_id": player["player_id"],
            "tag_line": player["tag"],
            "note": player["note"],
            "tier": "none",
            "rank": "0",
            "points": 0,
        }

        players.append(playerinfo)
        self.storage.save_data(players, self.file_path)

    def updater_all_player(self):
        players = self.storage.load_data(self.file_path)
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
            
