"""Sync gdelt_articles ke aceh_intelligence.duckdb dari parquet."""
import duckdb

DB_PATH = "data/aceh_intelligence.duckdb"
PARQUET = "data/processed/gdelt_aceh.parquet"

conn = duckdb.connect(DB_PATH)
conn.execute(f"DROP TABLE IF EXISTS gdelt_articles")
conn.execute(f"CREATE TABLE gdelt_articles AS SELECT * FROM read_parquet('{PARQUET}')")
cols = conn.execute("DESCRIBE gdelt_articles").fetchall()
print("Columns:", [c[0] for c in cols])
count = conn.execute("SELECT COUNT(*) FROM gdelt_articles").fetchone()
print("Rows:", count[0])
sample = conn.execute("SELECT title, tone FROM gdelt_articles WHERE tone != 0 LIMIT 3").fetchall()
print("Sample with tone:", sample)
conn.close()
print("Done!")
