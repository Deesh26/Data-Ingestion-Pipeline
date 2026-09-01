SELECT
    run_id,
    source,
    records_read,
    records_valid,
    records_invalid,
    records_duplicate,
    records_loaded,
    ROUND(100.0 * records_invalid / NULLIF(records_read, 0), 2) AS invalid_pct,
    ROUND(100.0 * records_duplicate / NULLIF(records_read, 0), 2) AS duplicate_pct,
    duration_ms,
    status,
    started_at
FROM pipeline_runs
ORDER BY run_id DESC;

SELECT
    market,
    event_type,
    COUNT(*) AS event_count,
    ROUND(SUM(COALESCE(amount, 0)), 2) AS total_amount
FROM events
GROUP BY market, event_type
ORDER BY event_count DESC;
