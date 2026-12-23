$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$url = 'https://github.com/liusihang/Veyra-LocalizationPlus/releases/download/localizationplus-db-2026.12.7/LocalizationPlus-Database-Radio-2026.12.7.zip'
if (!(Test-Path radio.zip)) {
    curl.exe --fail --location --retry 3 $url -o radio.zip
    if ($LASTEXITCODE) { throw 'Radio download failed' }
}
if ((Get-FileHash radio.zip).Hash -ne '752CBC5989043E1823670EE5F25161EB730424A6D623FFCCCD90371CB5705186') { throw 'Radio checksum mismatch' }
python -m zipfile -e radio.zip .
if ($LASTEXITCODE) { throw 'Extraction failed' }
$npcUrl = $url.Replace('Database-Radio-', 'Database-NPC-')
if (!(Test-Path npc.zip)) {
    curl.exe --fail --location --retry 3 $npcUrl -o npc.zip
    if ($LASTEXITCODE) { throw 'NPC download failed' }
}
if ((Get-FileHash npc.zip).Hash -ne '59E95A3FBC1A602AB12F02780D0C74FFCCABF9B3A3E5015F47881E62A3EFC991') { throw 'NPC checksum mismatch' }
python -m zipfile -e npc.zip .
if ($LASTEXITCODE -or !(Test-Path GameSub/npc/fingerprints.sqlite)) { throw 'NPC extraction failed' }
python test_clock.py
if ($LASTEXITCODE) { throw 'Timeline test failed' }
python -X utf8 wave_app.py --self-test
if ($LASTEXITCODE) { throw 'Source smoke test failed' }
python -m PyInstaller --noconfirm --clean --onefile --windowed --name ViceWave --add-data "Wave.html:." --add-data "GameSub/radio:GameSub/radio" --add-data "GameSub/npc:GameSub/npc" --add-data "stations:stations" --add-data "vendor/LICENSE-audfprint:vendor" --add-data "LICENSE:." --collect-all _sounddevice_data wave_app.py
if ($LASTEXITCODE) { throw 'Build failed' }
$check = Start-Process -FilePath "$PSScriptRoot/dist/ViceWave.exe" -ArgumentList '--self-test' -WindowStyle Hidden -PassThru
if (!$check.WaitForExit(90000) -or $check.ExitCode -ne 0) { throw 'Packaged smoke test failed' }
Write-Output ("EXE SHA256 " + (Get-FileHash dist/ViceWave.exe).Hash)
