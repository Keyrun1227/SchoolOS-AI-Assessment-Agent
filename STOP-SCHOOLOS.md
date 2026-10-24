# Stopping SchoolOS on Windows

Keep the two server windows open while using the app. To stop safely, click each window titled **SchoolOS Backend** and **SchoolOS Frontend**, then press **Ctrl+C**. Close the windows after the servers stop. Do not delete `.env`, `.venv`, `frontend/node_modules`, or `database/schoolos_manual_test.sqlite` between runs unless you intentionally want to reconfigure or reset your local demo.

## Resetting the disposable demo database

This removes local demo changes. Stop both servers first, then rename or delete `database/schoolos_manual_test.sqlite`. The next launcher run recreates it from the packaged synthetic demo database. Never do this if you want to keep your current test work.
