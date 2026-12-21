# Run RupeeShield locally

The bundled model was serialized with scikit-learn 1.2.2. Use Python 3.11 so the model can load with the included ML dependencies.

## First-time setup

Open PowerShell in this folder and run:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe manage.py migrate
```

If `py -3.11` is unavailable, install Python 3.11 and reopen PowerShell.

## Start the app

Double-click `run_local.bat`, or run:

```powershell
.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

Open http://127.0.0.1:8000. Keep the terminal open while using the app; press Ctrl+C to stop the server.