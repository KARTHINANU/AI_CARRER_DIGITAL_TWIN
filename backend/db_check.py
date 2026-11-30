import sys
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from app.core.config import settings

def check_and_create_db():
    db_url = settings.database_url
    if not db_url.startswith("postgresql"):
        print("Not using postgresql, skipping check")
        sys.exit(0)
    
    # Parse url manually since we don't want to use sqlalchemy's engine if db doesn't exist
    # format: postgresql://user:password@host:port/dbname
    try:
        parts = db_url.split("://")[1]
        user_pass, host_port_db = parts.split("@")
        user, password = user_pass.split(":")
        host_port, dbname = host_port_db.split("/")
        host, port = host_port.split(":")
    except Exception as e:
        print("Error parsing DATABASE_URL")
        sys.exit(1)

    try:
        # Connect to default postgres db
        conn = psycopg2.connect(
            dbname='postgres',
            user=user,
            password=password,
            host=host,
            port=port
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        # Check if target db exists
        cursor.execute(f"SELECT 1 FROM pg_catalog.pg_database WHERE datname = '{dbname}'")
        exists = cursor.fetchone()
        
        if not exists:
            print(f"Creating database {dbname}...")
            cursor.execute(f"CREATE DATABASE {dbname}")
            print("Database created.")
        else:
            print("Database already exists.")
            
        cursor.close()
        conn.close()
        sys.exit(0)
    except psycopg2.OperationalError as e:
        print("PostgreSQL is not running or credentials are wrong")
        sys.exit(2)
    except Exception as e:
        print(f"Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    check_and_create_db()
