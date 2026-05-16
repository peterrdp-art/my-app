# Run after: gh auth login (complete browser sign-in)
$ErrorActionPreference = "Stop"
$env:Path = "C:\Program Files\Git\cmd;C:\Program Files\Git\bin;C:\Program Files\GitHub CLI;" + $env:Path
Set-Location "C:\Users\Peter Wood\projects\my-app"

gh auth status
if ($LASTEXITCODE -ne 0) {
  Write-Host "Not logged in. Run: gh auth login --hostname github.com --git-protocol https --web"
  exit 1
}

$repo = "my-app"
$exists = gh repo view $repo 2>$null
if ($LASTEXITCODE -ne 0) {
  gh repo create $repo --public --source=. --remote=origin --description "my-app local project"
} else {
  if (-not (git remote get-url origin 2>$null)) {
    $user = (gh api user --jq .login)
    git remote add origin "https://github.com/$user/$repo.git"
  }
}

git push -u origin main
git remote -v
Write-Host "Done. Repository pushed to GitHub."
