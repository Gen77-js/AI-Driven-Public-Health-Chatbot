-- db/init.sql
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    external_id TEXT,
    phone TEXT,
    language TEXT,
    lat DOUBLE PRECISION,
    lon DOUBLE PRECISION
);

CREATE TABLE IF NOT EXISTS queries (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    query_text TEXT,
    lang TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- sample insert
INSERT INTO users (external_id, phone, language, lat, lon) VALUES
('user_1', '+919900000001', 'hi', 20.2961, 85.8245),
('user_2', '+919900000002', 'en', 28.7041, 77.1025);
