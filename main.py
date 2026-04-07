import threading
import time

import requests

from app.ui.gui import LoLPlayerGUI


def start_backend():
    from app.backend.api import app as backend_app

    backend_app.run()


def wait_for_backend(timeout=8):
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            response = requests.get("http://127.0.0.1:5001/api/players", timeout=0.5)
            if response.ok:
                return True
        except requests.RequestException:
            time.sleep(0.1)
    return False


def start_gui():
    gui = LoLPlayerGUI()
    gui.run()


if __name__ == '__main__':
    api_search = threading.Thread(target=start_backend)
    api_search.daemon = True
    api_search.start()

    wait_for_backend()
    start_gui()
