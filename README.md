$dir = "$env:USERPROFILE\Tools\gh"
$zip = "$env:TEMP\gh.zip"
Invoke-WebRequest 'https://github.com/cli/cli/releases/download/v2.108.0/gh_2.108.0_windows_amd64.zip' -OutFile $zip
Expand-Archive -LiteralPath $zip -DestinationPath $dir -Force
$gh = (Get-ChildItem $dir -Recurse -Filter gh.exe | Select-Object -First 1).FullName
$env:Path = (Split-Path $gh) + ";" + $env:Path

& $gh auth login -h github.com -p https -w
& $gh auth setup-git


& $gh auth status
git ls-remote https://github.com/jason6814/GNMIS.git HEAD
