import requests

class RiotAPIClient :
    def __init__(self , api_config , file_loader):
        self.apis = file_loader.load_data(api_config)
    
    def get_puuid(self , player_id, tag_line):
        try:
            url = f"{self.apis["riot_api"]["puuid_api"]}/{player_id}/{tag_line}?api_key={self.apis["api_key"]}"
            response = requests.get(url)
            if response.status_code == 200:
                data = response.json()
                print("puuiding")
                return data.get("puuid")  # get puuid
            else:
                print("API error", response.status_code)
                return "error"
        except Exception as e:
            print(f"request fail : {str(e)}")
            return "error"

    def get_rank(self , encrypid):
        try:
            url = f"{self.apis["riot_api"]["rank_api"]}/{encrypid}?api_key={self.apis["api_key"]}"
            response = requests.get(url)
            if response.status_code == 200:
                print("ranking")
                datas = response.json()
                if datas:
                    for data in datas:
                        if (data["queueType"] == "RANKED_SOLO_5x5"):
                            rank_data = data 

                            return rank_data.get("tier"), rank_data.get("rank"), rank_data.get("leaguePoints")
                return None, None, None
            else:
                print("API error", response.status_code)
                return "error"
            
        except Exception as e:
            print(f"request fail: {str(e)}")
            return "error"