from flask import Flask, jsonify, request

from app.backend.application.player_service import PlayerService
from app.backend.domain.errors import (
    DuplicatePlayerError,
    InvalidPlayerDataError,
    InvalidPlayerInputError,
    PlayerNotFoundError,
)
from app.backend.infrastructure.config.runtime_paths import get_config_file, get_db_file
from app.backend.infrastructure.repositories.sqlite_player_repository import SQLitePlayerRepository
from app.backend.infrastructure.riot.riot_client import RiotAPIClient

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


_player_service = None


def get_player_service():
    global _player_service
    if _player_service is None:
        riot_api = RiotAPIClient(api_config=get_config_file())
        repository = SQLitePlayerRepository(get_db_file())
        repository.initialize()
        _player_service = PlayerService(repository=repository, api_client=riot_api)
    return _player_service


@app.route('/api/players', methods=['PUT'])
def update_player_data():
    try:
        player_service = get_player_service()
        result = player_service.refresh_players()
        message = "Player data updated with partial failures" if result["failed_players"] else "Player data updated successfully"
        return api_success(message, result)
    except InvalidPlayerDataError as e:
        return api_error(str(e), "PLAYER_DATA_INVALID", 500)
    except Exception as e:
        return api_error(f"Failed to update player data: {str(e)}", "PLAYER_UPDATE_FAILED", 500)


@app.route('/api/players', methods=['POST'])
def add_player_data():
    try:
        player_service = get_player_service()
        player = request.get_json(silent=True)
        if not isinstance(player, dict):
            return api_error("Invalid request payload", "INVALID_REQUEST", 400)

        result = player_service.add_player(player)
        return api_success("Player data added", result)
    except DuplicatePlayerError as e:
        return api_error(str(e), "PLAYER_ALREADY_EXISTS", 409)
    except InvalidPlayerInputError as e:
        return api_error(str(e), "INVALID_REQUEST", 400)
    except InvalidPlayerDataError as e:
        return api_error(str(e), "PLAYER_DATA_INVALID", 500)
    except Exception as e:
        return api_error(f"Failed to add player data: {str(e)}", "PLAYER_ADD_FAILED", 500)


@app.route('/api/players', methods=['GET'])
def get_player_data():
    try:
        player_service = get_player_service()
        players = player_service.list_players()
        return api_success("Player data loaded", players)
    except InvalidPlayerDataError as e:
        return api_error(str(e), "PLAYER_DATA_INVALID", 500)
    except Exception as e:
        return api_error(f"Failed to load player data: {str(e)}", "PLAYER_LOAD_FAILED", 500)


@app.route('/api/players', methods=['DELETE'])
def delete_player():
    try:
        player_service = get_player_service()
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return api_error("Invalid request payload", "INVALID_REQUEST", 400)

        result = player_service.delete_player(payload.get("player_id"), payload.get("tag_line"))
        return api_success("Player data deleted", result)
    except InvalidPlayerInputError as e:
        return api_error(str(e), "INVALID_REQUEST", 400)
    except PlayerNotFoundError as e:
        return api_error(str(e), "PLAYER_NOT_FOUND", 404)
    except InvalidPlayerDataError as e:
        return api_error(str(e), "PLAYER_DATA_INVALID", 500)
    except Exception as e:
        return api_error(f"Failed to delete player data: {str(e)}", "PLAYER_DELETE_FAILED", 500)


def run():
    app.run(host='127.0.0.1', port=5001, debug=False, use_reloader=False, threaded=True)


if __name__ == '__main__':
    run()
