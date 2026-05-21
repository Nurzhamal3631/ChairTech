import pyodbc

def get_columns():
    conn = pyodbc.connect('Driver={ODBC Driver 17 for SQL Server};Server=DESKTOP-91K5AHS\\SQLEXPRESS;Database=OfficeChairProductionDB;Trusted_Connection=yes;')
    cursor = conn.cursor()
    cursor.execute("SELECT TABLE_NAME, COLUMN_NAME, DATA_TYPE FROM INFORMATION_SCHEMA.COLUMNS ORDER BY TABLE_NAME, ORDINAL_POSITION")
    
    current_table = ""
    for row in cursor.fetchall():
        if row.TABLE_NAME != current_table:
            print(f"\n--- {row.TABLE_NAME} ---")
            current_table = row.TABLE_NAME
        print(f"  {row.COLUMN_NAME} ({row.DATA_TYPE})")

if __name__ == '__main__':
    get_columns()
