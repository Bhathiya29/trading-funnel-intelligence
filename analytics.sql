-- Analytics model: Trading funnel
-- Grain: one row per funnel stage.
-- Source: raw_events

WITH funnel_counts AS (

    SELECT
        COUNT(DISTINCT visitor_id) AS visitors,

        COUNT(DISTINCT CASE
            WHEN event_name = 'registration'
            THEN client_id
        END) AS registrations,

        COUNT(DISTINCT CASE
            WHEN event_name = 'verification'
            THEN client_id
        END) AS verified,

        COUNT(DISTINCT CASE
            WHEN event_name = 'funding'
            THEN client_id
        END) AS funded

    FROM raw_events

),

funnel_stages AS (

    SELECT
        1 AS stage_order,
        'Visitors' AS stage,
        visitors AS clients
    FROM funnel_counts

    UNION ALL

    SELECT
        2,
        'Registrations',
        registrations
    FROM funnel_counts

    UNION ALL

    SELECT
        3,
        'Verified',
        verified
    FROM funnel_counts

    UNION ALL

    SELECT
        4,
        'Funded',
        funded
    FROM funnel_counts

)

SELECT
    stage_order,
    stage,
    clients,

    ROUND(
        100.0 * clients /
        NULLIF(
            (SELECT visitors FROM funnel_counts),
            0
        ),
        2
    ) AS conversion_from_visitor_pct

FROM funnel_stages
ORDER BY stage_order;