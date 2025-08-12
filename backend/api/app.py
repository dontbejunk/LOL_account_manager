from flask import Flask, jsonify, request
import os 
from backend.service.updater import PlayerUpdater
from backend.riot_api.riot_client import RiotAPIClient
from backend.file_utils.storage import PlayerDataStorage

app = Flask(__name__)

# user edits it
DATA_FILE = os.path.join(os.getcwd(), 'player_data.json')
CONFIG_FILE = os.path.join(os.getcwd(), 'config.json')

datastorage = PlayerDataStorage()
riot_api = RiotAPIClient(api_config=CONFIG_FILE , file_loader=datastorage)
updater = PlayerUpdater(api_client = riot_api , file_loader = datastorage , file_path=DATA_FILE)

# api (CRUD)
@app.route('/api/players', methods=['PUT'])
def update_player_data():
    updater.updater_all_player()
    return jsonify({"message": "Player data updated successfully"})

@app.route('/api/players', methods=['POST'])
def add_player_data():
    player = request.get_json()
    updater.addplayer(player)

    return jsonify({"message": "Player data added"})

@app.route('/api/players', methods=['GET'])
def get_player_data():
    try:
        players = updater.readplayer()
        return jsonify(players), 200
    except Exception as e:
        return jsonify({"error": "Failed to load player data"}), 500
        

@app.route('/api/players/<player_id>', methods=['DELETE'])
def delete_player(player_id):
    try:
        updater.delete_player(player_id)
        return jsonify({"message": "Player data deleted"}), 200
    except Exception as e:
        return jsonify({"error": "Failed to delete player data"}), 500

def run():
    app.run(host='::1',port=5000)

if __name__ == '__main__':
    app.run(host='::1', debug=False, port=5000)
