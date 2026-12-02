"""Build a new local SQLite database from the versioned source indexes."""
import argparse
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RECORD_FIELDS = ("id", "category", "title", "institution", "source_url", "record_type",
                 "summary", "tribes", "source_identifier", "year", "indigenous_term",
                 "text_license", "media_license", "notes", "source_checked_on", "status",
                 "publication_status", "ai_training_status")
SOURCE_FIELDS = ("id", "title", "source_url", "download_url", "metadata_license",
                 "notes", "checked_on")

def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))

def insert(db, table, fields, entries):
    cols = ",".join(fields)
    params = ",".join("?" for _ in fields)
    values = []
    for entry in entries:
        if set(entry) != set(fields):
            raise ValueError(f"Unexpected schema: {entry.get('id')}")
        values.append(tuple(json.dumps(entry[k], ensure_ascii=False) if k == "tribes"
                            else entry[k] for k in fields))
    db.executemany(f"INSERT INTO {table} ({cols}) VALUES ({params})", values)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=ROOT / "pinuyumayan.sqlite3")
    args = parser.parse_args()
    records, sources = load("records.json"), load("sources.json")
    for record in records:
        if not isinstance(record["tribes"], list) or not record["source_url"].startswith("https://"):
            raise ValueError(f"Invalid source or tribe field: {record['id']}")
    # Reserve a new file without overwriting a previous review queue.
    with args.db.open("xb"):
        pass
    try:
        db = sqlite3.connect(args.db)
        try:
            db.executescript((ROOT / "schema.sql").read_text(encoding="utf-8"))
            with db:
                insert(db, "sources", SOURCE_FIELDS, sources)
                insert(db, "records", RECORD_FIELDS, records)
                if db.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                    raise RuntimeError("SQLite integrity check failed")
                if db.execute("PRAGMA foreign_key_check").fetchall():
                    raise RuntimeError("Foreign key validation failed")
            counts = dict(db.execute("SELECT category, COUNT(*) FROM records GROUP BY category"))
            print(json.dumps({"records": counts, "sources": len(sources), "integrity": "ok"}, ensure_ascii=False))
        finally:
            db.close()
    except Exception:
        args.db.unlink(missing_ok=True)
        raise

if __name__ == "__main__":
    main()
