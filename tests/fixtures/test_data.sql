CREATE EXTENSION IF NOT EXISTS postgis;

DROP TABLE IF EXISTS communes;

CREATE TABLE communes (
    id SERIAL PRIMARY KEY,
    name TEXT,
    geom GEOMETRY(POLYGON, 4326)
);

INSERT INTO communes (name, geom)
VALUES (
    'Paris',
    ST_GeomFromText(
        'POLYGON((2.2 48.8, 2.6 48.8, 2.6 49.0, 2.2 49.0, 2.2 48.8))',
        4326
    )
);