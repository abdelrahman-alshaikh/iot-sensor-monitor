-- Tables are rebuilt on every run, so running the pipeline twice is safe.
DROP TABLE IF EXISTS readings;
DROP TABLE IF EXISTS known_failures;

CREATE TABLE readings (
    recorded_at TEXT PRIMARY KEY,   -- 'YYYY-MM-DD HH:MM:SS', one row per time
    temperature REAL NOT NULL
);

CREATE TABLE known_failures (
    window_start TEXT NOT NULL,
    window_end   TEXT NOT NULL,
    CHECK (window_start < window_end)
);
