import requests


class APIClientError(Exception):
    def __init__(self, message, error_code="API_ERROR", status_code=None):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.status_code = status_code


class LocalAPIClient:
    def __init__(self, base_url="http://127.0.0.1:5001/api"):
        self.base_url = base_url.rstrip("/")

    def get_players(self):
        payload = self._request("GET", "/players", timeout=10)
        return payload.get("data") or []

    def add_player(self, player_id, tag, note):
        payload = self._request(
            "POST",
            "/players",
            json={
                "player_id": player_id,
                "tag": tag,
                "note": note,
            },
            timeout=15,
        )
        return payload.get("data") or {}

    def delete_player(self, player_id, tag_line):
        payload = self._request(
            "DELETE",
            "/players",
            json={
                "player_id": player_id,
                "tag_line": tag_line,
            },
            timeout=10,
        )
        return payload.get("data") or {}

    def refresh_players(self):
        payload = self._request("PUT", "/players", timeout=30)
        return payload.get("data") or {}

    def _request(self, method, path, timeout, **kwargs):
        url = f"{self.base_url}{path}"

        try:
            response = requests.request(method, url, timeout=timeout, **kwargs)
        except requests.exceptions.ConnectionError as exc:
            raise APIClientError("無法連接到伺服器，請確認後端是否運行", "CONNECTION_ERROR") from exc
        except requests.exceptions.Timeout as exc:
            raise APIClientError("請求超時", "TIMEOUT") from exc
        except requests.RequestException as exc:
            raise APIClientError(f"請求失敗: {exc}", "REQUEST_ERROR") from exc

        return self._parse_response(response)

    def _parse_response(self, response):
        try:
            payload = response.json()
        except ValueError as exc:
            raise APIClientError("伺服器回傳了無效的 JSON", "INVALID_RESPONSE", response.status_code) from exc

        if not isinstance(payload, dict):
            raise APIClientError("伺服器回傳格式不正確", "INVALID_RESPONSE", response.status_code)

        success = payload.get("success")
        message = payload.get("message") or f"API 回傳錯誤: {response.status_code}"
        error_code = payload.get("error_code") or "API_ERROR"

        if response.ok and success is True:
            return payload

        raise APIClientError(message, error_code, response.status_code)
