import os
import django
from django.db import connection

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'manufacturing_erp.settings')
django.setup()

def check_triggers():
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT 
                t.name AS TriggerName,
                OBJECT_NAME(t.parent_id) AS TableName,
                t.is_disabled,
                m.definition
            FROM sys.triggers t
            JOIN sys.sql_modules m ON t.object_id = m.object_id
        """)
        triggers = cursor.fetchall()
        if not triggers:
            print("No triggers found in the database.")
        else:
            for row in triggers:
                print(f"Trigger: {row[0]} on Table: {row[1]} (Disabled: {row[2]})")
                print("--- Definition ---")
                print(row[3])
                print("-" * 20)

if __name__ == "__main__":
    check_triggers()
