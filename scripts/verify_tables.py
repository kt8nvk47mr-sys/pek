import sqlite3
conn = sqlite3.connect('pitch_bi.db')
tables = sorted([r[0] for r in conn.execute(
    "SELECT name FROM sqlite_master WHERE type='table' AND (name LIKE '%opponent%' OR name LIKE '%negotiation%' OR name LIKE '%audio%' OR name LIKE '%transcript%' OR name LIKE '%simulation%')"
).fetchall()])
print(tables)
conn.close()
