DROP TABLE IF EXISTS fact_permits_annual, fact_population, fact_mortgage_rate, dim_state;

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