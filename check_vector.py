import os
from dotenv import load_dotenv
import psycopg2

load_dotenv(os.path.join(os.path.dirname(__file__), "backend", ".env"))

conn = psycopg2.connect(
    dbname="postgres",
    user="postgres",
    password=os.getenv("POSTGRES_PASSWORD", ""),
    host="localhost",
    port=5432
)
conn.autocommit = True
cur = conn.cursor()

cur.execute("SELECT * FROM pg_available_extensions WHERE name = 'vector'")
result = cur.fetchall()
print("pgvector available extensions:", result)

cur.close()
conn.close()