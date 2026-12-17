@echo off
rem Start here  -  the onboarding kit, Part 2, Windows.
rem Double-click it once, in the AI-land account, where the setup script left it:
rem C:\Users\Public\Handoff. It makes the AI-base folder in this account's home
rem folder, moves the kit's files from Handoff into it and the guide onto the
rem Desktop, makes a Local Models folder
rem beside it, pins AI-base and Handoff to Quick access, gets the Claude app for
rem this account if it is not there, and removes itself. It changes nothing else.
setlocal
title Start here

set "HERE=%~dp0"
if /I not "%HERE%"=="%PUBLIC%\Handoff\" (
  echo This file does its work later, in the new account.
  echo The setup script copies it to the Handoff folder; you run it from there
  echo after you switch to the new account. Nothing was changed.
  echo.
  pause
  exit /b 1
)
whoami /groups | find "S-1-5-32-544" >nul
if not errorlevel 1 (
  echo This account is an administrator of this computer, so it is not the new
  echo account. Switch to the new account, and run this file there.
  echo Nothing was changed.
  echo.
  pause
  exit /b 1
)

set "BASE=%USERPROFILE%\AI-base"
set "MODELS=%USERPROFILE%\Local Models"
if not exist "%BASE%" mkdir "%BASE%"
if not exist "%MODELS%" mkdir "%MODELS%"

rem The guide is for the person, not for Claude: it goes on the Desktop,
rem wherever Windows keeps the Desktop in this account.
powershell -NoProfile -Command "Get-ChildItem -LiteralPath $env:HERE -Filter *.pdf | Move-Item -Destination ([Environment]::GetFolderPath('Desktop')) -Force"

for %%F in ("%HERE%*") do (
  if /I not "%%~nxF"=="%~nx0" move /Y "%%F" "%BASE%\" >nul
)

powershell -NoProfile -Command "$s = New-Object -ComObject Shell.Application; foreach ($p in $env:BASE, $env:HERE.TrimEnd('\')) { try { $s.Namespace($p).Self.InvokeVerb('pintohome') } catch { } }"

rem The Claude app is installed per account. If this account does not have it yet,
rem get it from the Microsoft Store (Claude, by Anthropic, id 9P6K58THS811).
powershell -NoProfile -Command "if (Get-AppxPackage -Name Claude) { exit 0 } else { exit 1 }"
if errorlevel 1 (
  echo Getting the Claude app for this account from the Microsoft Store...
  winget install --id 9P6K58THS811 --source msstore --accept-package-agreements --accept-source-agreements
  if errorlevel 1 echo The Claude app could not be installed from here. Get it from the Microsoft Store yourself, as in step 1 of the guide.
)

echo.
echo Done. AI-base is in your home folder and holds:
dir /b "%BASE%"
echo.
echo The guide is on your Desktop.
echo AI-base and Handoff are pinned in the panel on the left of File Explorer.
echo Go back to the guide.
echo.
explorer "%BASE%"
pause
(goto) 2>nul & del "%~f0"
