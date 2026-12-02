import os
from dotenv import load_dotenv
import psycopg2

load_dotenv(os.path.join(os.path.dirname(__file__), "backend", ".env"))

conn = psycopg2.connect(
    dbname="hr_assistant",
    user="postgres",
    password=os.getenv("POSTGRES_PASSWORD", ""),
    host="localhost",
    port=5432
)
conn.autocommit = True
cur = conn.cursor()
cur.execute("SELECT 1")
print("Connection works:", cur.fetchall())
cur.close()
conn.close()