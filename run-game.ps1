$py = "$env:LocalAppData\Programs\Python\Python312\python.exe"
if (-not (Test-Path $py)) { $py = "python" }
Set-Location $PSScriptRoot
& $py -m pip install -r requirements.txt -q
& $py -m mario_game.main
