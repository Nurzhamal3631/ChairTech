import subprocess
with open('db_schema.py', 'wb') as f:
    subprocess.call([r"venv\Scripts\python.exe", "manage.py", "inspectdb"], stdout=f)
