PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS records (
 id TEXT PRIMARY KEY, category TEXT NOT NULL CHECK(category IN ('history','rituals','clothing','songs')),
 title TEXT NOT NULL, institution TEXT NOT NULL, source_url TEXT NOT NULL, record_type TEXT NOT NULL,
 summary TEXT NOT NULL, tribes TEXT NOT NULL CHECK(json_valid(tribes)), source_identifier TEXT,
 year TEXT, indigenous_term TEXT, text_license TEXT, media_license TEXT, notes TEXT,
 source_checked_on TEXT NOT NULL, status TEXT NOT NULL,
 publication_status TEXT NOT NULL DEFAULT 'review_required', ai_training_status TEXT NOT NULL DEFAULT 'not_cleared'
);
CREATE INDEX IF NOT EXISTS idx_category ON records(category);
CREATE TABLE IF NOT EXISTS sources (
 id TEXT PRIMARY KEY, title TEXT NOT NULL, source_url TEXT NOT NULL, download_url TEXT,
 metadata_license TEXT, notes TEXT, checked_on TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS import_candidates (
 id TEXT PRIMARY KEY, dataset_id TEXT NOT NULL REFERENCES sources(id), matched_term TEXT NOT NULL,
 source_identifier TEXT, title TEXT, source_url TEXT,
 raw_json TEXT NOT NULL CHECK(json_valid(raw_json)),
 status TEXT NOT NULL DEFAULT 'review_required',
 first_imported_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
