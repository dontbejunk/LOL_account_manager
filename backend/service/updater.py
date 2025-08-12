class PlayerUpdater : 
    def __init__(self , api_client , file_loader , file_path):
        self.api_client = api_client
        self.storage = file_loader
        self.file_path = file_path

    def readplayer(self):
        data = self.storage.load_data(self.file_path)
        return data

    def delete_player(self , player_id):
        players = self.storage.load_data(self.file_path)
        updated_data = [p for p in players if p["player_id"] != player_id]
        self.storage.save_data(updated_data , self.file_path)

    def addplayer(self , player):
        players = self.storage.load_data(self.file_path)
        
        #it have to make a class
        playerinfo ={
        "player_id": player["player_id"],
        "tag_line": player["tag"],
        "note" : player["note"],
        "tier": "none",
        "rank": "0",
        "points": 0
        }

        players.append(playerinfo)

        self.storage.save_data(players , self.file_path)

    def updater_all_player(self):
        players = self.storage.load_data(self.file_path)
        valid_players = []

        for player in players:
            puuid = self.api_client.get_puuid(player['player_id'], player['tag_line'])
            if puuid is None:
                print("puuid is none")
                player['player_id'] = "wrong"
                continue
            
            tt = self.api_client.get_rank(puuid)
            print(tt)
            tier, rank, points =  self.api_client.get_rank(puuid)
            if tier is None:
                print("tier is none")
                
            print("good one")
            player['tier'] = tier
            player['rank'] = rank
            player['points'] = points

            valid_players.append(player)
        
        self.storage.save_data(valid_players , self.file_path)
            