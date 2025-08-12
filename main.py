from frontend import LoLPlayerGUI

from backend.api import app
import threading

def start_gui():
    app = LoLPlayerGUI()
    app.run()

if (__name__ == '__main__'):
    api_search = threading.Thread(target=app.run)
    api_search.daemon = True
    api_search.start()

    
    start_gui()
