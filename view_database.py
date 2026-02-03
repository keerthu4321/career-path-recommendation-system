import sqlite3
import sys

def view_database():
    conn = sqlite3.connect('db.sqlite3')
    cursor = conn.cursor()
    
    # Get all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    tables = cursor.fetchall()
    
    print("=" * 70)
    print("DATABASE: db.sqlite3")
    print("=" * 70)
    print(f"\nTotal Tables: {len(tables)}\n")
    
    for table in tables:
        table_name = table[0]
        print(f"\n📊 TABLE: {table_name}")
        print("-" * 70)
        
        # Get column info
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        
        print("Columns:")
        for col in columns:
            col_id, col_name, col_type, not_null, default, pk = col
            pk_marker = " [PRIMARY KEY]" if pk else ""
            null_marker = " NOT NULL" if not_null else ""
            print(f"  - {col_name}: {col_type}{pk_marker}{null_marker}")
        
        # Get row count
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        count = cursor.fetchone()[0]
        print(f"\nRow Count: {count}")
        
        # Show sample data if exists
        if count > 0:
            cursor.execute(f"SELECT * FROM {table_name} LIMIT 3")
            rows = cursor.fetchall()
            print(f"\nSample Data (first {len(rows)} rows):")
            for i, row in enumerate(rows, 1):
                print(f"  Row {i}: {row}")
    
    print("\n" + "=" * 70)
    print("✅ Database is working correctly!")
    print("=" * 70)
    
    conn.close()

if __name__ == "__main__":
    view_database()
