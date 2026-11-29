"""Clean raw FRED data, aggregate to annual figures, and save to data/processed/"""
from pathlib import Path

import pandas as pd

RAW, OUT = Path("data/raw"), Path("data/processed")
OUT.mkdir(parents=True, exist_ok=True)
LAST_FULL_YEAR = 2025 # last year with all 12 months of permits and a population estimate

#U.S. Census Bureau regions
REGIONS = {
    "Northeast": ["CT", "ME", "MA", "NH", "RI", "VT", "NJ", "NY", "PA"],
    "Midwest": ["IL", "IN", "MI", "OH", "WI", "IA", "KS", "MN", "MO", "NE", "ND", "SD"],
    "South": ["DE", "DC", "FL", "GA", "MD", "NC", "SC", "VA", "WV", "AL", "KY", "MS",
              "TN", "AR", "LA", "OK", "TX"],
    "West": ["AZ", "CO", "ID", "MT", "NV", "NM", "UT", "WY", "AK", "CA", "HI", "OR", "WA"],
}
NAMES = {
    "AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas", "CA": "California",
    "CO": "Colorado", "CT": "Connecticut", "DE": "Delaware", "DC": "District of Columbia",
    "FL": "Florida", "GA": "Georgia", "HI": "Hawaii", "ID": "Idaho", "IL": "Illinois",
    "IN": "Indiana", "IA": "Iowa", "KS": "Kansas", "KY": "Kentucky", "LA": "Louisiana",
    "ME": "Maine", "MD": "Maryland", "MA": "Massachusetts", "MI": "Michigan",
    "MN": "Minnesota", "MS": "Mississippi", "MO": "Missouri", "MT": "Montana",
    "NE": "Nebraska", "NV": "Nevada", "NH": "New Hampshire", "NJ": "New Jersey",
    "NM": "New Mexico", "NY": "New York", "NC": "North Carolina", "ND": "North Dakota",
    "OH": "Ohio", "OK": "Oklahoma", "OR": "Oregon", "PA": "Pennsylvania",
    "RI": "Rhode Island", "SC": "South Carolina", "SD": "South Dakota", "TN": "Tennessee",
    "TX": "Texas", "UT": "Utah", "VT": "Vermont", "VA": "Virginia", "WA": "Washington",
    "WV": "West Virginia", "WI": "Wisconsin", "WY": "Wyoming",
}

#1. State dimensions table
dim_state = pd.DataFrame(
    [(code, NAMES[code], region) for region, codes in REGIONS.items() for code in codes],
    columns=["state_code", "state_name", "regions"],
)

#2. Permits: monthly -> annual
permits = pd.read_csv(RAW / "permits_monthly.csv", parse_dates=["date"])
permits["year"] = permits["date"].dt.year

#Data check: which state-years have fewer than 12 months?
months = permits.groupby(["state_code", "year"])["date"].count()
print("State-years with missing months:\n", months[months<12])

annual = (
    permits[permits["year"]<= LAST_FULL_YEAR]
    .groupby(["state_code", "year"], as_index=False)[["total_units", "single_family_units"]]
    .sum()
)
annual["multi_family_units"] = annual["total_units"] - annual["single_family_units"]
assert (annual["multi_family_units"] >= 0).all(), "Single-family excees total: check the data"

#3. Population: thousands -> persons
pop = pd.read_csv(RAW / "population_annual.csv", parse_dates=["date"])
pop["year"] = pop["date"].dt.year
pop["population"] = (pop["population_thousands"] * 1000).round().astype("int64")
pop = pop.loc[pop["year"] <= LAST_FULL_YEAR, ["state_code", "year", "population"]]

#4. Mortgage rate: weekly -> annual average and monthly average
mort = pd.read_csv(RAW / "mortgage_weekly.csv", parse_dates=["date"]).dropna()
mort_year = (
    mort.assign(year=mort["date"].dt.year)
    .query("year <= @LAST_FULL_YEAR")
    .groupby("year", as_index=False)["rate"].mean()
    .rename(columns={"rate": "avg_30yr_rate"})
)
mort_month = mort.set_index("date")["rate"].resample("MS").mean().rename("avg_30yr_rate")

# 5. National monthly table for the statistical analysis (Step 5)
national = pd.read_csv(RAW / "national_permits_monthly.csv", parse_dates=["date"])
national = national.set_index("date").join(mort_month, how="inner").dropna().reset_index()

# 6. Validation checks before saving
for name, df in {"annual": annual, "pop": pop}.items():
    assert df.isna().sum().sum() == 0, f"{name} has missing values"
    assert not df.duplicated(["state_code", "year"]).any(), f"{name} has duplicate rows"

dim_state.to_csv(OUT / "dim_state.csv", index=False)
annual.to_csv(OUT / "permits_annual.csv", index=False)
pop.to_csv(OUT / "population.csv", index=False)
mort_year.to_csv(OUT / "mortgage_annual.csv", index=False)
national.to_csv(OUT / "national_monthly.csv", index=False)
print("Saved", len(annual), "annual permit rows for", dim_state.shape[0], "states")
