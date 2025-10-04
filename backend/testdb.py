import sqlite3

conn = sqlite3.connect("expenses.db")
cursor = conn.cursor()

cursor.execute("SELECT * FROM approvals")
rows = cursor.fetchall()
print(rows)

conn.close()
