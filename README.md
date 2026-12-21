# US_Housing_GAP_Analysis

## How to run

Run every script from the repository root. Put `FRED_API_KEY` and `DATABASE_URL` in `.env`
(for example `DATABASE_URL=postgresql+psycopg2://user:password@localhost/housing`).
`CENSUS_API_KEY` is optional.

1. `python src/01_fetch_fred.py`: permits, population and mortgage rates from FRED
2. `python src/01b_fetch_census.py`: housing units, households and vacancy from the Census ACS 1-year API
3. `python src/02_clean.py`: annual tables in `data/processed/`
4. `python src/03_load_db.py`: loads PostgreSQL and creates the `v_housing_gap` view

## How the housing gap is defined

For each state and year (`sql/02_housing_gap.sql`):

- **units needed** = growth in households since last year + replacement of 0.25% of last year's housing stock
- **annual gap** = units needed − units permitted (positive means a shortfall)
- **cumulative gap** = running total of the annual gap, also shown per 1,000 households

ACS has no standard 1-year release for 2020, so 2020 stock and households are interpolated
between 2019 and 2021 (`is_interpolated = TRUE`). Yearly household growth from the survey is
noisy, especially in small states, so the cumulative gap is the more reliable number.
Permits stand in for new supply: some permitted units are never built, and completions lag
permits by about a year.
