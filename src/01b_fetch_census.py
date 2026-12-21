"""Fetch state housing stock and household counts from the Census ACS 1-year API and save to data/raw/.

ACS 1-year estimates exist for 2010-2019 and 2021 onward. The Census Bureau did not release
standard 2020 1-year estimates (COVID data collection problems), so 2020 is filled in later
by 02_clean.py. A CENSUS_API_KEY in .env is optional; without one the API allows a small
number of requests per day, which is enough for this script.
"""
import os
import time
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()
KEY = os.getenv("CENSUS_API_KEY")

RAW = Path("data/raw")
RAW.mkdir(parents=True, exist_ok=True)
FIRST_YEAR, LAST_YEAR = 2010, 2025

# ACS table B25001 (housing units), B25002 (occupancy), B25003 (tenure), B25004 (vacancy status)
VARIABLES = {
    "B25001_001E": "housing_units",
    "B25002_002E": "households",          # occupied housing units = households
    "B25002_003E": "vacant_units",
    "B25003_002E": "owner_households",
    "B25003_003E": "renter_households",
    "B25004_002E": "vacant_for_rent",
    "B25004_004E": "vacant_for_sale",
}

FIPS = {
    "01": "AL", "02": "AK", "04": "AZ", "05": "AR", "06": "CA", "08": "CO", "09": "CT",
    "10": "DE", "11": "DC", "12": "FL", "13": "GA", "15": "HI", "16": "ID", "17": "IL",
    "18": "IN", "19": "IA", "20": "KS", "21": "KY", "22": "LA", "23": "ME", "24": "MD",
    "25": "MA", "26": "MI", "27": "MN", "28": "MS", "29": "MO", "30": "MT", "31": "NE",
    "32": "NV", "33": "NH", "34": "NJ", "35": "NM", "36": "NY", "37": "NC", "38": "ND",
    "39": "OH", "40": "OK", "41": "OR", "42": "PA", "44": "RI", "45": "SC", "46": "SD",
    "47": "TN", "48": "TX", "49": "UT", "50": "VT", "51": "VA", "53": "WA", "54": "WV",
    "55": "WI", "56": "WY",
}


def get_year(year):
    """Fetch one ACS year for all states; return None if that year is not published."""
    params = {"get": ",".join(VARIABLES), "for": "state:*"}
    if KEY:
        params["key"] = KEY
    url = f"https://api.census.gov/data/{year}/acs/acs1"
    try:
        r = requests.get(url, params=params, timeout=60)
        r.raise_for_status()
        rows = r.json()
    except Exception as e:
        print(f" ! {year}: not available ({e})")
        return None
    df = pd.DataFrame(rows[1:], columns=rows[0])
    df = df[df["state"].isin(FIPS)].rename(columns=VARIABLES)
    df["state_code"] = df["state"].map(FIPS)
    df["year"] = year
    return df[["state_code", "year", *VARIABLES.values()]]


frames = []
for year in range(FIRST_YEAR, LAST_YEAR + 1):
    if year == 2020:
        continue  # no standard ACS 1-year release for 2020
    print(f"Fetching ACS {year}...")
    df = get_year(year)
    if df is not None:
        frames.append(df)
    time.sleep(0.3)

acs = pd.concat(frames, ignore_index=True)
acs.to_csv(RAW / "acs_housing_annual.csv", index=False)
print("Done:", len(acs), "rows,", acs["year"].nunique(), "years")
