
CREATE TABLE agencies (
    agency VARCHAR(20) PRIMARY KEY,
    agency_name TEXT NOT NULL
);

INSERT INTO agencies
SELECT DISTINCT agency, agency_name
FROM complaints
WHERE agency IS NOT NULL;

CREATE TABLE complaint_types (
    complaint_type_id SERIAL PRIMARY KEY,
    complaint_type TEXT UNIQUE NOT NULL
);

INSERT INTO complaint_types (complaint_type)
SELECT DISTINCT complaint_type
FROM complaints
WHERE complaint_type IS NOT NULL;

CREATE TABLE boroughs (
    borough_id SERIAL PRIMARY KEY,
    borough_name TEXT UNIQUE NOT NULL
);

INSERT INTO boroughs (borough_name)
SELECT DISTINCT borough
FROM complaints
WHERE borough IS NOT NULL;

CREATE TABLE service_requests (
    unique_key BIGINT PRIMARY KEY,
    created_date TIMESTAMP,
    closed_date TIMESTAMP,
    agency VARCHAR(20) REFERENCES agencies(agency),
    complaint_type_id INTEGER REFERENCES complaint_types(complaint_type_id),
    descriptor TEXT,
    status VARCHAR(50),
    borough_id INTEGER REFERENCES boroughs(borough_id),
    incident_zip TEXT,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION
);

INSERT INTO service_requests
SELECT
    c.unique_key,
    c.created_date,
    c.closed_date,
    c.agency,
    ct.complaint_type_id,
    c.descriptor,
    c.status,
    b.borough_id,
    c.incident_zip,
    c.latitude,
    c.longitude
FROM complaints c
LEFT JOIN complaint_types ct
    ON c.complaint_type = ct.complaint_type
LEFT JOIN boroughs b
    ON c.borough = b.borough_name;

