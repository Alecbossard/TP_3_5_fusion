@echo off
setlocal
pushd "%~dp0"
python scripts\lancer_tp.py %*
set "resultat=%errorlevel%"
popd
if not "%resultat%"=="0" pause
exit /b %resultat%
