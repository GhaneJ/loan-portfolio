"""Load the three source files into PostgreSQL without changing unchanged rows."""
import argparse
import csv
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAYOUT = json.loads((ROOT / "scripts/source_layout.json").read_text())


def read_sources():
    sources = {}
    for table, layout in LAYOUT.items():
        path = ROOT / "data/raw" / layout["file"]
        with path.open(encoding="utf-8-sig", newline="") as file:
            reader = csv.reader(file, delimiter=";", strict=True)
            columns = next(reader)
            if columns != layout["columns"]:
                raise ValueError(f"Unexpected header in {path.name}")
            rows = []
            keys = set()
            for row in reader:
                if len(row) != len(columns):
                    raise ValueError(f"Invalid column count: {path.name}, line {reader.line_num}")
                key = row[0]
                if not key.isascii() or not key.isdigit() or key != str(int(key)) or key in keys:
                    raise ValueError(f"Invalid or duplicate key: {path.name}, line {reader.line_num}")
                keys.add(key)
                rows.append(tuple(row))
            sources[table] = (columns, rows)
    return sources


def load(sources):
    import psycopg2
    from psycopg2 import sql
    from psycopg2.extras import execute_values

    settings = dict(host=os.getenv("PGHOST", "localhost"),
                    port=os.getenv("PGPORT", "5432"),
                    user=os.getenv("PGUSER", "postgres"),
                    password=os.environ["PGPASSWORD"], dbname=os.getenv("LOAN_PORTFOLIO_DATABASE", "loan_portfolio"))
    # One transaction covers all three sources. Any failure rolls back the load.
    conn = psycopg2.connect(**settings)
    results = []
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute("CREATE SCHEMA IF NOT EXISTS raw")
                for name, (columns, rows) in sources.items():
                    table = sql.Identifier("raw", name)
                    key = sql.Identifier(columns[0])
                    fields = sql.SQL(", ").join(map(sql.Identifier, columns))
                    definitions = sql.SQL(", ").join(
                        sql.SQL("{} text NOT NULL{}").format(sql.Identifier(c),
                            sql.SQL(" PRIMARY KEY" if i == 0 else ""))
                        for i, c in enumerate(columns))
                    cur.execute(sql.SQL("CREATE TABLE IF NOT EXISTS {} ({})").format(table, definitions))
                    # Reject an incompatible existing raw table rather than silently loading into it.
                    cur.execute("SELECT column_name, data_type FROM information_schema.columns WHERE table_schema = %s AND table_name = %s ORDER BY ordinal_position", ("raw", name))
                    if cur.fetchall() != [(c, "text") for c in columns]:
                        raise ValueError(f"Unexpected existing schema: raw.{name}")
                    assignments = sql.SQL(", ").join(sql.SQL("{} = EXCLUDED.{}").format(sql.Identifier(c), sql.Identifier(c)) for c in columns[1:])
                    differences = sql.SQL(" OR ").join(sql.SQL("target.{} IS DISTINCT FROM EXCLUDED.{}").format(sql.Identifier(c), sql.Identifier(c)) for c in columns[1:])
                    query = sql.SQL("INSERT INTO {} AS target ({}) VALUES %s ON CONFLICT ({}) DO UPDATE SET {} WHERE {} RETURNING 1").format(table, fields, key, assignments, differences)
                    # A set-based upsert preserves existing records absent from a later file.
                    changed = len(execute_values(cur, query.as_string(cur), rows, page_size=1000, fetch=True)) if rows else 0
                    cur.execute(sql.SQL("SELECT count(*) FROM {}").format(table))
                    results.append((name, len(rows), changed, cur.fetchone()[0]))
    finally:
        conn.close()
    for name, incoming, changed, total in results:
        print(f"raw.{name}: input={incoming}, inserted/updated={changed}, stored={total}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--validate-only", action="store_true", help="Check CSV structure and keys without connecting to PostgreSQL")
    args = parser.parse_args()
    sources = read_sources()
    if args.validate_only:
        for name, (columns, rows) in sources.items():
            print(f"{name}: {len(rows)} rows, {len(columns)} columns, unique source keys")
    else:
        load(sources)
