from flask import Flask, jsonify, request
import os
import sys
from backend.service.updater import PlayerUpdater
from backend.riot_api.riot_client import RiotAPIClient
from backend.file_utils.storage import PlayerDataStorage

app = Flask(__name__)


def api_success(message, data=None, status=200):
    return jsonify({
        "success": True,
        "message": message,
        "data": data,
    }), status


def api_error(message, error_code, status=500):
    return jsonify({
        "success": False,
        "message": message,
        "error_code": error_code,
        "data": None,
    }), status


def get_runtime_dir():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def get_resource_dir():
    if getattr(sys, 'frozen', False):
        return getattr(sys, '_MEIPASS', os.path.dirname(sys.executable))
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


RUNTIME_DIR = get_runtime_dir()
RESOURCE_DIR = get_resource_dir()
DATA_FILE = os.path.join(RUNTIME_DIR, 'player_data.json')

EXTERNAL_CONFIG_FILE = os.path.join(RUNTIME_DIR, 'config.json')
BUNDLED_CONFIG_FILE = os.path.join(RESOURCE_DIR, 'config.json')
CONFIG_FILE = EXTERNAL_CONFIG_FILE if os.path.exists(EXTERNAL_CONFIG_FILE) else BUNDLED_CONFIG_FILE

_updater = None


def get_updater():
    global _updater
    if _updater is None:
        datastorage = PlayerDataStorage()
        riot_api = RiotAPIClient(api_config=CONFIG_FILE, file_loader=datastorage)
        _updater = PlayerUpdater(
            api_client=riot_api,
            file_loader=datastorage,
            file_path=DATA_FILE,
        )
    return _updater


@app.route('/api/players', methods=['PUT'])
def update_player_data():
    try:
        updater = get_updater()
        result = updater.updater_all_player()
        message = "Player data updated with partial failures" if result["failed_players"] else "Player data updated successfully"
        return api_success(message, result)
    except Exception as e:
        return api_error(f"Failed to update player data: {str(e)}", "PLAYER_UPDATE_FAILED", 500)


@app.route('/api/players', methods=['POST'])
def add_player_data():
    try:
        updater = get_updater()
        player = request.get_json(silent=True)
        if not isinstance(player, dict):
            return api_error("Invalid request payload", "INVALID_REQUEST", 400)

        updater.addplayer(player)
        return api_success("Player data added", {"player_id": player.get("player_id")})
    except Exception as e:
        return api_error(f"Failed to add player data: {str(e)}", "PLAYER_ADD_FAILED", 500)


@app.route('/api/players', methods=['GET'])
def get_player_data():
    try:
        updater = get_updater()
        players = updater.readplayer()
        return api_success("Player data loaded", players)
    except Exception as e:
        return api_error(f"Failed to load player data: {str(e)}", "PLAYER_LOAD_FAILED", 500)


@app.route('/api/players/<player_id>', methods=['DELETE'])
def delete_player(player_id):
    try:
        updater = get_updater()
        updater.delete_player(player_id)
        return api_success("Player data deleted", {"player_id": player_id})
    except Exception as e:
        return api_error(f"Failed to delete player data: {str(e)}", "PLAYER_DELETE_FAILED", 500)


def run():
    app.run(host='127.0.0.1', port=5001, debug=False, use_reloader=False, threaded=True)


if __name__ == '__main__':
    run()
