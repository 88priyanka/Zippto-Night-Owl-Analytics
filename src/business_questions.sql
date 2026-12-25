
-- ZIPPTO NIGHT OWL
-- M3: Business Question 1
-- Total cleaned delivered orders across all 16 weeks

SELECT
    COUNT(*) AS total_delivered_orders
FROM read_csv_auto(
    'data/cleaned/orders_analysis_attributed.csv'
)
WHERE status = 'DELIVERED'
  AND is_test = FALSE;


-- Q2: Net GMV by City Since Launch

SELECT
    analysis_city AS city,
    ROUND(SUM(gmv), 2) AS net_gmv_inr
FROM read_csv_auto(
    'data/cleaned/orders_analysis_attributed.csv'
)
WHERE is_test = FALSE
  AND analysis_since_launch = TRUE
  AND status IN ('DELIVERED', 'REFUNDED')
GROUP BY analysis_city
ORDER BY net_gmv_inr DESC;

-- Q3: Night Orders Share Since Launch

SELECT
    COUNT(*) AS total_delivered_orders,
    SUM(
        CASE
            WHEN analysis_day_type = 'Night' THEN 1
            ELSE 0
        END
    ) AS night_delivered_orders,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN analysis_day_type = 'Night' THEN 1
                ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS night_order_share_pct
FROM read_csv_auto(
    'data/cleaned/orders_analysis_attributed.csv'
)
WHERE status = 'DELIVERED'
  AND is_test = FALSE
  AND analysis_since_launch = TRUE;


-- Q4: Night vs Day AOV Since Launch

SELECT
    analysis_day_type AS day_type,
    COUNT(*) AS delivered_orders,
    ROUND(SUM(gmv), 2) AS total_gmv,
    ROUND(AVG(gmv), 2) AS average_order_value
FROM read_csv_auto(
    'data/cleaned/orders_analysis_attributed.csv'
)
WHERE status = 'DELIVERED'
  AND is_test = FALSE
  AND analysis_since_launch = TRUE
GROUP BY analysis_day_type
ORDER BY
    CASE
        WHEN analysis_day_type = 'Day' THEN 1
        ELSE 2
    END;

-- Q5: On-time Delivery Percentage
-- Night vs Day Since Launch

SELECT
    analysis_day_type AS day_type,
    COUNT(*) AS delivered_orders,

    SUM(
        CASE
            WHEN delivered_minutes <= promised_minutes
            THEN 1
            ELSE 0
        END
    ) AS on_time_orders,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN delivered_minutes <= promised_minutes
                THEN 1
                ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS on_time_percentage

FROM read_csv_auto(
    'data/cleaned/orders_analysis_attributed.csv'
)

WHERE status = 'DELIVERED'
  AND is_test = FALSE
  AND analysis_since_launch = TRUE

GROUP BY analysis_day_type
ORDER BY
    CASE
        WHEN analysis_day_type = 'Day' THEN 1
        ELSE 2
    END;


-- Q6: Contribution Margin per Order
-- Day vs Night Since Launch

WITH base AS (
    SELECT *
    FROM read_csv_auto(
        'data/cleaned/orders_analysis_attributed.csv'
    )
    WHERE is_test = FALSE
      AND analysis_since_launch = TRUE
      AND status IN ('DELIVERED', 'REFUNDED')
),

order_costs AS (
    SELECT
        analysis_day_type,

        SUM(
            0.22 * (gmv - discount) + delivery_fee
        ) AS net_revenue,

        SUM(
            CASE WHEN status = 'DELIVERED'
                 THEN CASE
                     WHEN analysis_hour_ist BETWEEN 0 AND 3
                     THEN 58
                     WHEN analysis_hour_ist IN (4, 5, 22, 23)
                     THEN 42
                     ELSE 34
                 END
                 ELSE 0
            END
        ) AS rider_cost,

        SUM(
            CASE WHEN status = 'DELIVERED'
                 THEN 7 ELSE 0 END
        ) AS packaging_cost,

        SUM(
            CASE WHEN status = 'DELIVERED'
                 THEN 1 ELSE 0 END
        ) AS delivered_orders

    FROM base
    GROUP BY analysis_day_type
),

final_result AS (
    SELECT
        analysis_day_type,
        net_revenue,
        rider_cost,
        packaging_cost,
        delivered_orders,

        CASE
            WHEN analysis_day_type = 'Night'
            THEN 2060800
            ELSE 0
        END AS night_store_cost

    FROM order_costs
)

SELECT
    analysis_day_type AS day_type,
    delivered_orders,
    ROUND(net_revenue, 2) AS net_revenue,
    ROUND(rider_cost, 2) AS rider_cost,
    ROUND(packaging_cost, 2) AS packaging_cost,
    night_store_cost,

    ROUND(
        (
            net_revenue
            - rider_cost
            - packaging_cost
            - night_store_cost
        ) / delivered_orders,
        2
    ) AS contribution_per_order

FROM final_result
ORDER BY
    CASE WHEN analysis_day_type = 'Day'
         THEN 1 ELSE 2 END;

-- Q7: City with the Most Negative Night Contribution per Order

WITH base AS (
    SELECT *
    FROM read_csv_auto(
        'data/cleaned/orders_analysis_attributed.csv'
    )
    WHERE is_test = FALSE
      AND analysis_since_launch = TRUE
      AND analysis_day_type = 'Night'
      AND status IN ('DELIVERED', 'REFUNDED')
),

city_variable_cost AS (
    SELECT
        analysis_city AS city,

        SUM(
            0.22 * (gmv - discount) + delivery_fee
        ) AS net_revenue,

        SUM(
            CASE WHEN status = 'DELIVERED'
                THEN 58
                ELSE 0
            END
        ) AS rider_cost,

        SUM(
            CASE WHEN status = 'DELIVERED'
                THEN 7
                ELSE 0
            END
        ) AS packaging_cost,

        SUM(
            CASE WHEN status = 'DELIVERED'
                THEN 1
                ELSE 0
            END
        ) AS delivered_orders

    FROM base
    GROUP BY analysis_city
),

store_cost AS (
    SELECT
        city,
        COUNT(*) * 2300 * 56 AS night_store_cost
    FROM read_csv_auto('data/raw/stores.csv')
    WHERE night_enabled = TRUE
    GROUP BY city
)

SELECT
    v.city,
    v.delivered_orders,
    ROUND(v.net_revenue, 2) AS net_revenue,
    ROUND(v.rider_cost, 2) AS rider_cost,
    ROUND(v.packaging_cost, 2) AS packaging_cost,
    s.night_store_cost,

    ROUND(
        (
            v.net_revenue
            - v.rider_cost
            - v.packaging_cost
            - s.night_store_cost
        ) / v.delivered_orders,
        2
    ) AS contribution_per_night_order

FROM city_variable_cost v
JOIN store_cost s
    ON v.city = s.city

ORDER BY contribution_per_night_order ASC;

-- Q8: Night Customer Repeat Rate Since Launch

WITH customer_night_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_order_count
    FROM read_csv_auto(
        'data/cleaned/orders_analysis_attributed.csv'
    )
    WHERE status = 'DELIVERED'
      AND is_test = FALSE
      AND analysis_since_launch = TRUE
      AND analysis_day_type = 'Night'
    GROUP BY customer_id
)

SELECT
    COUNT(*) AS customers_with_night_orders,

    SUM(
        CASE
            WHEN night_order_count >= 2 THEN 1
            ELSE 0
        END
    ) AS repeat_night_customers,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN night_order_count >= 2 THEN 1
                ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS night_repeat_rate_pct

FROM customer_night_orders;

-- Q9: Refund Rate - Night vs Day

WITH refund_summary AS (
    SELECT
        analysis_day_type,

        SUM(
            CASE
                WHEN status = 'DELIVERED' THEN gmv
                ELSE 0
            END
        ) AS delivered_gmv,

        SUM(
            CASE
                WHEN status = 'REFUNDED' THEN ABS(gmv)
                ELSE 0
            END
        ) AS refunded_gmv,

        COUNT(
            CASE
                WHEN status = 'DELIVERED' THEN 1
            END
        ) AS delivered_orders,

        COUNT(
            CASE
                WHEN status = 'REFUNDED' THEN 1
            END
        ) AS refund_records

    FROM read_csv_auto(
        'data/cleaned/orders_analysis_attributed.csv'
    )

    WHERE is_test = FALSE
      AND analysis_since_launch = TRUE
      AND status IN ('DELIVERED', 'REFUNDED')

    GROUP BY analysis_day_type
)

SELECT
    analysis_day_type AS day_type,
    delivered_orders,
    refund_records,
    ROUND(delivered_gmv, 2) AS delivered_gmv,
    ROUND(refunded_gmv, 2) AS refunded_gmv,

    ROUND(
        100.0 * refunded_gmv / NULLIF(delivered_gmv, 0),
        2
    ) AS refund_rate_pct

FROM refund_summary
ORDER BY
    CASE
        WHEN analysis_day_type = 'Day' THEN 1
        ELSE 2
    END;

-- Q10: Duplicate Rows Removed

SELECT
    (
        SELECT COUNT(*)
        FROM read_csv_auto('data/raw/orders.csv')
    ) AS raw_rows,

    (
        SELECT COUNT(*)
        FROM read_csv_auto(
            'data/cleaned/orders_deduplicated.csv'
        )
    ) AS cleaned_rows,

    (
        SELECT COUNT(*)
        FROM read_csv_auto('data/raw/orders.csv')
    )
    -
    (
        SELECT COUNT(*)
        FROM read_csv_auto(
            'data/cleaned/orders_deduplicated.csv'
        )
    ) AS duplicate_rows_removed;


-- Q11: Raw Rows with UTC Timestamps

SELECT
    COUNT(*) AS total_raw_rows,

    COUNT(*) FILTER (
        WHERE CAST(created_at AS VARCHAR) LIKE '%Z'
    ) AS utc_timestamp_rows,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE CAST(created_at AS VARCHAR) LIKE '%Z'
        ) / COUNT(*),
        2
    ) AS utc_timestamp_percentage

FROM read_csv(
    'data/raw/orders.csv',
    all_varchar = TRUE
);

-- Q12: Free Delivery Experiment Analysis

WITH night_orders AS (

    SELECT
        customer_id,
        COUNT(*) AS night_order_count

    FROM read_csv_auto(
        'data/cleaned/orders_analysis_attributed.csv'
    )

    WHERE status = 'DELIVERED'
      AND is_test = FALSE
      AND analysis_since_launch = TRUE
      AND analysis_day_type = 'Night'

    GROUP BY customer_id
),

user_metrics AS (

    SELECT
        a.customer_id,
        a.experiment_group,

        COALESCE(
            n.night_order_count,
            0
        ) AS night_order_count

    FROM read_csv_auto(
        'data/raw/experiment_assignment.csv'
    ) a

    LEFT JOIN night_orders n
        ON a.customer_id = n.customer_id
),

group_summary AS (

    SELECT
        experiment_group,

        COUNT(*) AS assigned_users,

        SUM(night_order_count) AS total_night_orders,

        ROUND(
            AVG(night_order_count),
            4
        ) AS avg_night_orders_per_user

    FROM user_metrics

    GROUP BY experiment_group
)

SELECT
    experiment_group,
    assigned_users,
    total_night_orders,
    avg_night_orders_per_user

FROM group_summary

ORDER BY experiment_group;
