
from app.database import engine

try:
    with engine.connect() as connection:
        print("MySQL Connected Successfully!")
except Exception as e:
    print("Database Connection Failed:", e)
