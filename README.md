# F1 Dashboard
 
[![Tests](https://github.com/shyndry/f1-dashboard/actions/workflows/tests.yml/badge.svg)](https://github.com/shyndry/f1-dashboard/actions/workflows/tests.yml)
 
![Dashboard demo](docs/images/demo.gif)

An interactive dashboard to explore Formula 1 lap times, stints and telemetry. Pick a season, Grand Prix and session, compare drivers, filter laps and export the data.
 
Built with Python, FastF1, pandas, matplotlib and Streamlit.
 
Status: in development (phase 3: Streamlit dashboard).
 
## Features
 
**Session selection**
- Seasons from 2018 to the current year.
- Grand Prix list based on the selected season.
- Session types based on the selected Grand Prix.
 
**Lap analysis**
- Compare the lap times of several drivers on the same chart.
- Filter by accurate laps only, tyre compound (multiple selection) and lap range (bounds included).
- Lap data shown as a table and a chart.
- Key stats for each driver on the filtered laps: best lap, number of laps and median lap time.
- Stint summary with compound, first lap, last lap and lap count. It uses the filtered laps, so it may show only part of a stint.
- Download each driver's filtered laps as CSV.
 
**Telemetry**
- Compare the fastest laps of two drivers, with speed, throttle and brake plotted against distance.
 
## Preview
 
Monza 2024, with the accurate-laps filter turned off.
 
![Lap time comparison between LEC and HAM](docs/images/confronto-piloti.png)
 
![Driver details](docs/images/dettaglio-pilota.png)
 
![Speed telemetry for two drivers](docs/images/telemetria-1.png)
 
![Throttle comparison](docs/images/telemetria-2.png)
 
![Brake comparison](docs/images/telemetria-3.png)
 
## Installation
 
Tested on Windows with PowerShell and Python 3.13. From the project folder:
 
Create a virtual environment in `.venv`:
 
```powershell
py -3.13 -m venv .venv
```
 
Activate it:
 
```powershell
.\.venv\Scripts\Activate.ps1
```
 
Install the dependencies:
 
```powershell
python -m pip install -r requirements.txt
```
 
Create the cache folder:
 
```powershell
New-Item -ItemType Directory -Force data/cache
```
 
Log in with an F1 account to download session data:
 
```powershell
python -m fastf1 auth f1tv --authenticate
```
 
Start the app:
 
```powershell
python -m streamlit run app.py
```
 
## Tests
 
The tests use synthetic data and need neither authentication nor downloaded F1 data. From the project folder, with the virtual environment active:
 
```powershell
python -m pytest
```
 
Tests also run automatically on every push through GitHub Actions.
 
## Current limitations
 
- Downloading session data requires logging in with an F1 account through FastF1. In testing, new sessions could be downloaded without an active F1 TV subscription, but access has not been verified for every session.
- A session listed in the schedule is not guaranteed to have data. The app blocks sessions that have not started yet.
- The `data/cache` folder is excluded from the repository. Session data is downloaded on first load and reused afterwards.
 