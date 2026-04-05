import json

import requests


class RiotAPIClient:
    def __init__(self, api_config):
        with open(api_config, "r", encoding="utf-8") as config_file:
            self.apis = json.load(config_file)

    def get_puuid(self, player_id, tag_line):
        try:
            url = f'{self.apis["riot_api"]["puuid_api"]}/{player_id}/{tag_line}?api_key={self.apis["api_key"]}'
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                return data.get("puuid")

            print("API error", response.status_code, response.text)
            return None
        except Exception as e:
            print(f"request fail : {str(e)}")
            return None

    def get_rank(self, encrypted_id):
        try:
            url = f'{self.apis["riot_api"]["rank_api"]}/{encrypted_id}?api_key={self.apis["api_key"]}'
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                datas = response.json()
                if datas:
                    for data in datas:
                        if data["queueType"] == "RANKED_SOLO_5x5":
                            return data.get("tier"), data.get("rank"), data.get("leaguePoints")
                return None, None, None

            print("API error", response.status_code, response.text)
            return None, None, None
        except Exception as e:
            print(f"request fail: {str(e)}")
            return None, None, None
