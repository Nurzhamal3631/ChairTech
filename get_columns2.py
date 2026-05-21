import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'manufacturing_erp.settings')
django.setup()
from django.db import connection

with connection.cursor() as c:
    c.execute("SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_TYPE='BASE TABLE'")
    tables = [row[0] for row in c.fetchall()]
    for t in ['factory_salarypayment', 'factory_loanpayment', 'RawMaterials', 'Employees', 'Positions']:
        if t in tables:
            c.execute(f"SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME='{t}'")
            print(f"{t}: {[row[0] for row in c.fetchall()]}")
        else:
            print(f"{t}: NOT FOUND")
