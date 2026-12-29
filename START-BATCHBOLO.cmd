@echo off
cd /d "%~dp0"
echo BatchBolo - enter your key privately, or leave blank for practice.
powershell -NoProfile -Command "$k = Read-Host 'Sarvam API key (hidden)' -AsSecureString; $env:SARVAM_API_KEY = [System.Net.NetworkCredential]::new('', $k).Password; try { py app.py --open } finally { Remove-Item Env:SARVAM_API_KEY -ErrorAction SilentlyContinue; Remove-Variable k -ErrorAction SilentlyContinue }"
pause
