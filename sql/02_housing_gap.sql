-- Housing gap by state and year: units needed vs units permitted.
--
--   units_needed  = growth in households (from last year)
--                 + replacement of old units lost to demolition, disaster or conversion
--                   (assumed 0.25% of last year's housing stock)
--   annual_gap    = units_needed - units_permitted   (positive = shortfall)
--   cumulative_gap = running sum of annual_gap since the first year with a prior year
--
-- Notes:
--   * Permits are a proxy for new supply; some permitted units are never built,
--     and completions lag permits by about a year.
--   * ACS 1-year household counts are survey estimates, so single-year growth is noisy,
--     especially in small states. The cumulative gap is more reliable because the
--     noise in yearly growth largely cancels out.

CREATE OR REPLACE VIEW v_housing_gap AS
WITH base AS (
    SELECT
        h.state_code,
        h.year,
        h.households,
        h.housing_units,
        h.households - LAG(h.households) OVER w           AS household_growth,
        ROUND(0.0025 * LAG(h.housing_units) OVER w)        AS replacement_need,
        ROUND(100.0 * h.vacant_for_rent
              / NULLIF(h.renter_households + h.vacant_for_rent, 0), 2) AS rental_vacancy_pct,
        ROUND(100.0 * h.vacant_for_sale
              / NULLIF(h.owner_households + h.vacant_for_sale, 0), 2)  AS homeowner_vacancy_pct,
        h.is_interpolated
    FROM fact_housing_stock h
    WINDOW w AS (PARTITION BY h.state_code ORDER BY h.year)
),
gap AS (
    SELECT
        b.*,
        b.household_growth + b.replacement_need            AS units_needed,
        p.total_units                                      AS units_permitted,
        b.household_growth + b.replacement_need - p.total_units AS annual_gap
    FROM base b
    JOIN fact_permits_annual p USING (state_code, year)
    WHERE b.household_growth IS NOT NULL
)
SELECT
    g.state_code,
    s.state_name,
    s.region,
    g.year,
    g.households,
    g.housing_units,
    g.household_growth,
    g.replacement_need,
    g.units_needed,
    g.units_permitted,
    g.annual_gap,
    SUM(g.annual_gap) OVER (PARTITION BY g.state_code ORDER BY g.year) AS cumulative_gap,
    ROUND(1000.0 * SUM(g.annual_gap) OVER (PARTITION BY g.state_code ORDER BY g.year)
          / g.households, 1)                               AS cumulative_gap_per_1k_households,
    g.rental_vacancy_pct,
    g.homeowner_vacancy_pct,
    g.is_interpolated
FROM gap g
JOIN dim_state s USING (state_code);
