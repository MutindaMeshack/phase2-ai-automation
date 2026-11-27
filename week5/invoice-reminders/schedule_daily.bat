@echo off
rem Creates a task that drafts invoice reminders every weekday at 08:00.
set "SCRIPT=%~dp0reminders.py"
set "PY="
for /f "delims=" %%P in ('where python 2^>nul') do if not defined PY set "PY=%%P"
if not defined PY (
    echo Python was not found. Install Python from python.org first, tick "Add python to PATH", then run this again.
    pause
    exit /b 1
)
schtasks /Create /TN "InvoiceReminders" /SC WEEKLY /D MON,TUE,WED,THU,FRI /ST 08:00 /TR "\"%PY%\" \"%SCRIPT%\"" /F
if errorlevel 1 (
    echo Could not create the task.
    pause
    exit /b 1
)
echo.
echo Done. Reminder drafts will be written every weekday at 08:00 using: %PY%
echo The computer must be on at 08:00.
pause