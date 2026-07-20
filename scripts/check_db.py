import sqlite3
conn = sqlite3.connect('pitch_bi.db')
cur = conn.cursor()
tables = cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
print(f"Таблиц: {len(tables)}")
total = 0
for t in tables:
    count = cur.execute(f"SELECT COUNT(*) FROM {t[0]}").fetchone()[0]
    total += count
    print(f"  {t[0]}: {count} строк")
print(f"ИТОГО: {total} строк")
conn.close()
