import os
from dotenv import load_dotenv
import psycopg2
from psycopg2.extras import RealDictCursor

# Load backend/.env explicitly
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))

def get_conn():
    # Read fresh each time (avoids stale cached values)
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise ValueError("DATABASE_URL is missing. Check backend/.env file.")
    return psycopg2.connect(database_url, cursor_factory=RealDictCursor)

