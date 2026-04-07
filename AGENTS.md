# AGENTS.md

## Project Overview

- Project name: `LOL_account_manager`
- Type: Python desktop application
- Stack:
  - Tkinter GUI
  - Flask local API server
  - Riot API integration
  - Local SQLite storage
- Primary purpose: manage multiple League of Legends accounts and refresh ranked data.

## Runtime Architecture

The app runs as a local desktop program with two parts inside the same process group:

1. `main.py`
   - Starts the Flask backend in a background thread
   - Waits for the backend health path to respond
   - Starts the Tkinter GUI
2. `app/backend/api/app.py`
   - Exposes local endpoints on `http://127.0.0.1:5001`
3. `app/ui/gui.py`
   - Calls the local Flask API through `app/ui/api_client.py`
   - Renders account data and user actions in Tkinter

## Important Paths

- `main.py`: desktop entrypoint
- `app/ui/gui.py`: Tkinter UI
- `app/ui/api_client.py`: local API client for the desktop UI
- `app/backend/api/app.py`: Flask API routes
- `app/backend/application/player_service.py`: player CRUD and bulk refresh logic
- `app/backend/infrastructure/repositories/sqlite_player_repository.py`: SQLite persistence
- `app/backend/infrastructure/riot/riot_client.py`: Riot API client
- `app/backend/infrastructure/config/runtime_paths.py`: packaged/local runtime path resolution
- `assets/`: icon and tier images
- `data/player_data.db`: persisted player data
- `config.example.json`: sample Riot API config
- `config.json`: local Riot API config used at runtime
- `build.ps1`: packaging helper
- `LOLAccountManager.spec`: PyInstaller spec

## Data Flow

1. User interacts with Tkinter in `app/ui/gui.py`
2. GUI sends HTTP requests to local Flask endpoints
3. Flask routes call `PlayerService`
4. `PlayerService` reads and writes `data/player_data.db` via `SQLitePlayerRepository`
5. For refresh operations, `RiotAPIClient` calls Riot APIs using values from `config.json`

## Local Commands

Install dependencies:

```powershell
pip install -r requirements.txt
```

Run the app locally:

```powershell
python main.py
```

Run the backend only:

```powershell
python -m app.backend.api.app
```

Build packaged executable:

```powershell
.\build.ps1
```

## Configuration Notes

- `config.json` is expected at runtime and contains the Riot API key and endpoint templates.
- `app/backend/infrastructure/config/runtime_paths.py` prefers an external `config.json` beside the executable, then falls back to the bundled copy.
- `data/player_data.db` is written under the runtime `data/` directory in both packaged mode and local development.

## Editing Guidance

- Preserve the current local-desktop architecture unless explicitly asked to refactor it.
- When changing API shapes, update both `app/ui/gui.py` or `app/ui/api_client.py` and `app/backend/api/app.py` together.
- When changing player record fields, keep `app/ui/gui.py`, `app/backend/application/player_service.py`, and `app/backend/infrastructure/repositories/sqlite_player_repository.py` aligned.
- Be careful with packaged-mode path handling in `app/backend/infrastructure/config/runtime_paths.py` and `app/ui/gui.py`; the app supports both source execution and PyInstaller execution.
- This repo currently has no formal test suite. Prefer validating changes by running `python main.py` or targeted module execution when possible.

## Known Project Constraints

- Region support appears focused on Taiwan-region Riot endpoints/config.
- The GUI text currently contains mojibake or encoding issues in several labels and messages. Do not mass-rewrite UI text unless that is the task.
- The repo may contain generated artifacts such as `build/`, `data/*.db`, and `__pycache__/`; avoid editing generated outputs directly.

## Agent Expectations

- Make minimal, targeted changes.
- Before making any code or file change, first present a short plan to the user.
- That pre-change plan must list the files expected to be modified and describe the intended changes for each file, including what will be added, updated, or removed.
- Do not commit secrets or real API keys.
- Do not edit `build/` artifacts unless the task is explicitly about packaging output.
- Prefer fixing source files rather than generated files.
- Before larger refactors, verify how the GUI, local API, and SQLite storage interact end to end.
