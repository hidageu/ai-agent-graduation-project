
import sqlite3

conn = sqlite3.connect("data/agent.db")
cursor = conn.cursor()

cursor.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
    AND name NOT LIKE 'sqlite_%'
""")

tables = cursor.fetchall()

print("Danh sach bang trong database:")
for table in tables:
    print("-", table[0])

conn.close()
