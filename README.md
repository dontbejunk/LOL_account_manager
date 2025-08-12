# LOL_account_manager

A desktop application for recording multiple League of Legends (LOL) player accounts, built with Python.

## Motivation

I developed this tool because I wanted to duo queue with friends but needed an account with a matching rank. This application makes it easier to manage and update multiple accounts efficiently.

You can use it to check your friend's tires or your own.

## 🎬 Demo

![👉 Watch the demo video here](example_video.gif)

## Features

- User-friendly GUI built with Python Tkinter to add, delete, update player accounts and display notes  
- Backend RESTful API built with Python Flask for CRUD operations on player data  
- Player data stored locally in `player.json` in JSON format  
- Uses Riot API to fetch and update player information  
- **Currently supports only the Taiwan (TW) region**  

## Technologies

- Python  
- Tkinter (Desktop GUI)  
- Flask (RESTful API)  
- Riot API  
- JSON (Local data storage)  

## Installation

1. Clone the repository:  
   ```bash
   git clone https://github.com/yourusername/lol-account-manager.git
   cd lol-account-manager
2. 
   ```bash
   pip install -r requirements.txt
3. Riot API key
   Go to the `Riot Developer Portal`(riot web) to obtain your API key.
   Enter the key into config_example.json and rename the file to config.json.
4. Run main.py 
