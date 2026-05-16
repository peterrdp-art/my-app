# my-app

Super Mario-style 2D platformer built with **pygame**.

## Run the game

```powershell
cd "C:\Users\Peter Wood\projects\my-app"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m mario_game.main
```

## Controls

| Key | Action |
|-----|--------|
| ← → / A D | Move |
| Space / W / ↑ | Jump (hold for higher jump) |
| R | Restart after win or game over |
| Esc | Quit |

## Goal

- Collect coins (+50)
- Stomp Goombas (+100)
- Reach the flag at the end of the level to win
- You have 3 lives
