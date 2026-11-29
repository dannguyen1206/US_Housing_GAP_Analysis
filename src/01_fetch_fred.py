""" Fetch building permits, population, and mortage rate data from FRED and save to data/raw/"""
import os
import time
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from fredapi import Fred

load_dotenv()
fred=Fred(api_key=os.getenv("FRED_API_KEY"))

RAW = Path("data/raw")
RAW.mkdir(parents=True, exist_ok=True)
START = "2010-01-01"

STATES = ["AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "DC", "FL", "GA", "HI", "ID",
    "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD", "MA", "MI", "MN", "MS", "MO",
    "MT", "NE", "NV", "NH", "NJ", "NM", "NY", "NC", "ND", "OH", "OK", "OR", "PA",
    "RI", "SC", "SD", "TN", "TX", "UT", "VT", "VA", "WA","WV", "WI","WY",
]

def get(series_id):
    """Fetch one FRED series; return None on error so the loop keeps running."""
    try:
        return fred.get_series(series_id, observation_start=START)
    except Exception as e:
        print(f" ! Error fetching {series_id}: {e}")
        return None

permit_rows, pop_rows = [], []
for st in STATES:
    print(f"Fetching {st}...")
    total = get(f"{st}BPPRIV") #total permits, monthly
    single = get(f"{st}BP1FH") # single-family(1-unit) permits, monthlu
    pop = get(f"{st}POP")  # popullation, annual, in thousands

    if total is not None and single is not None:
        df = pd.DataFrame({"total_units": total,"single_family_units": single})
        df["state_code"] = st
        permit_rows.append(df)
    if pop is not None:
        p = pop.to_frame("population_thousands")
        p["state_code"] = st
        pop_rows.append(p)
    time.sleep(0.3) #pause between states to avoid hitting the API rate limit

# Combine all states into one table each
permits = pd.concat(permit_rows).rename_axis("date").reset_index()
population = pd.concat(pop_rows).rename_axis("date").reset_index()

#National-level series: weekly 30-year mortgage rate and monthly U.S. permits
mortgage = get("MORTGAGE30US").to_frame("rate").rename_axis("date").reset_index()
national = get ("PERMIT").to_frame("permits_saar_thousands").rename_axis("date").reset_index() # 30-year fixed mortgage rate, weekly

permits.to_csv(RAW / "permits_monthly.csv", index=False)
population.to_csv(RAW / "population_annual.csv", index=False)
mortgage.to_csv(RAW / "mortgage_weekly.csv", index=False)
national.to_csv(RAW / "national_permits_monthly.csv", index=False)
print("Done:", len(permits), "permit rows,", len(population), "population rows")