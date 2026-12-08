
-- CIS 422 Project
-- NYC 311 Service Requests
-- Analytical SQL Queries

-- 1. Number of service requests by borough
SELECT
    b.borough_name,
    COUNT(*) AS total_requests
FROM service_requests sr
JOIN boroughs b
    ON sr.borough_id = b.borough_id
GROUP BY b.borough_name
ORDER BY total_requests DESC;

-- 2. Number of service requests by agency
SELECT
    a.agency,
    a.agency_name,
    COUNT(*) AS total_requests
FROM service_requests sr
JOIN agencies a
    ON sr.agency = a.agency
GROUP BY a.agency, a.agency_name
ORDER BY total_requests DESC;

-- 3. Most common complaint types
SELECT
    ct.complaint_type,
    COUNT(*) AS total_requests
FROM service_requests sr
JOIN complaint_types ct
    ON sr.complaint_type_id = ct.complaint_type_id
GROUP BY ct.complaint_type
ORDER BY total_requests DESC
LIMIT 10;

-- 4. Daily service request trends
SELECT
    DATE(created_date) AS request_date,
    COUNT(*) AS total_requests
FROM service_requests
GROUP BY DATE(created_date)
ORDER BY request_date;

-- 5. Top 10 ZIP codes by service request volume
SELECT
    REGEXP_REPLACE(incident_zip, '\.0$', '') AS zip_code,
    COUNT(*) AS total_requests
FROM service_requests
WHERE incident_zip IS NOT NULL
GROUP BY REGEXP_REPLACE(incident_zip, '\.0$', '')
ORDER BY total_requests DESC
LIMIT 10;
