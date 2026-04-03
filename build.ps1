$ErrorActionPreference = "Stop"

pyinstaller `
  --noconfirm `
  --clean `
  LOLAccountManager.spec

Copy-Item ".\config.json" ".\dist\LOLAccountManager\config.json" -Force
