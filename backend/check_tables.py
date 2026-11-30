from app.db.database import engine
from sqlalchemy import inspect, text

insp = inspect(engine)
tables = [t for t in insp.get_table_names() if not t.startswith('alembic')]

print(f"Total tables: {len(tables)}")
with engine.connect() as conn:
    for t in sorted(tables):
        cnt = conn.execute(text(f"SELECT COUNT(1) FROM {t}")).scalar()
        print(f"{t:26}: {cnt} rows")
