import sqlite3

conn = sqlite3.connect('db.sqlite3')
cursor = conn.cursor()
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()

print("Tables in db.sqlite3:")
print("=" * 50)
for table in tables:
    print(f"  - {table[0]}")
    
print("\n" + "=" * 50)
print(f"Total tables: {len(tables)}")

conn.close()
