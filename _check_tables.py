import sqlite3
conn = sqlite3.connect("pitch_bi.db")
tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
print("\n".join(sorted(tables)))
conn.close()
