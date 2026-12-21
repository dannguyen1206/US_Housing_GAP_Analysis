DROP VIEW IF EXISTS v_housing_gap;
DROP TABLE IF EXISTS fact_permits_annual, fact_population, fact_mortgage_rate, fact_housing_stock, dim_state;

-- Dimension table
CREATE TABLE dim_state (
    state_code  CHAR(2) PRIMARY KEY,
    state_name  TEXT NOT NULL,
    region      TEXT NOT NULL
);

-- Fact table: annual building permits by state
CREATE TABLE fact_permits_annual (
    state_code           CHAR(2) REFERENCES dim_state(state_code),
    year                 INT,
    total_units          INT NOT NULL,
    single_family_units  INT NOT NULL,
    multi_family_units   INT NOT NULL,
    PRIMARY KEY (state_code, year)
);

-- Fact table: annual population by state
CREATE TABLE fact_population (
    state_code  CHAR(2) REFERENCES dim_state(state_code),
    year        INT,
    population  BIGINT NOT NULL,
    PRIMARY KEY (state_code, year)
);

-- Fact table: national average 30-year mortgage rate by year
CREATE TABLE fact_mortgage_rate (
    year           INT PRIMARY KEY,
    avg_30yr_rate  NUMERIC(5, 2) NOT NULL
);

-- Fact table: housing stock, households and vacancy by state (Census ACS 1-year)
CREATE TABLE fact_housing_stock (
    state_code         CHAR(2) REFERENCES dim_state(state_code),
    year               INT,
    housing_units      BIGINT NOT NULL,
    households         BIGINT NOT NULL,
    vacant_units       BIGINT NOT NULL,
    owner_households   BIGINT NOT NULL,
    renter_households  BIGINT NOT NULL,
    vacant_for_rent    BIGINT NOT NULL,
    vacant_for_sale    BIGINT NOT NULL,
    is_interpolated    BOOLEAN NOT NULL,  -- TRUE for 2020, which has no ACS 1-year release
    PRIMARY KEY (state_code, year)
);
