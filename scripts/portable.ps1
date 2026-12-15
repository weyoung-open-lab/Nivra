param([ValidateSet('2B-Offline','4B','9B','Studio')] [string]$Edition='4B')
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force cache/wheels | Out-Null
python -m pip download --only-binary=:all: --platform win_amd64 --python-version 312 --implementation cp --abi cp312 --require-hashes --no-deps -r windows/requirements.txt -d cache/wheels
if ($LASTEXITCODE) { throw 'Wheel download failed' }
go install github.com/akavel/rsrc@v0.10.2
if ($LASTEXITCODE) { throw 'Icon tool build failed' }
Copy-Item "$(go env GOROOT)/LICENSE" cache/LICENSE-Go
Push-Location windows
& "$(go env GOPATH)/bin/rsrc.exe" -arch amd64 -ico ../assets/nivra.ico -o icon.syso
if ($LASTEXITCODE) { throw 'Resource build failed' }
$env:CGO_ENABLED = "0"
go build -trimpath -buildvcs=false -ldflags "-s -w -H=windowsgui" -o ../cache/Nivra.exe .
if ($LASTEXITCODE) { throw 'Launcher build failed' }
Pop-Location
python scripts/assemble.py
if ($LASTEXITCODE) { throw 'Assembly failed' }
python scripts/assemble.py --pack $Edition
if ($LASTEXITCODE) { throw 'Packaging failed' }
$archive = "dist/Nivra-1.1.0-Windows-x64-$Edition.zip"
Get-FileHash $archive
# Validate only the unpacked release with no machine Python or global site packages.
Expand-Archive -LiteralPath $archive -DestinationPath 'dist/test'
$root = Resolve-Path 'dist/test/Nivra'
& "$root/python/python.exe" -I -B -X utf8 "$root/windows/smoke.py"
if ($LASTEXITCODE) { throw 'Offline model smoke tests failed' }
$proc=Start-Process "$root/Nivra.exe" -ArgumentList '--self-test' -Wait -PassThru
if ($proc.ExitCode -ne 0) { throw 'Windows GUI launcher failed its self-test' }
