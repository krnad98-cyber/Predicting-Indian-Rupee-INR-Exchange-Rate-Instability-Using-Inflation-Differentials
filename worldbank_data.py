import numpy as np
import pandas as pd
import wbgapi as wb

# 1. Define countries (India + foreign countries) and years
countries = ["IND", "USA", "GBR", "JPN", "CHE"]
years = range(1990, 2026)
indicators = {
    "FP.CPI.TOTL.ZG": "CPI_Inflation",
    "PA.NUS.FCRF": "LCU_per_USD",
}

# 2. Download and reshape World Bank data
raw_df = wb.data.DataFrame(
    list(indicators.keys()), economy=countries, time=years
).reset_index()
long_df = raw_df.melt(
    id_vars=["economy", "series"], var_name="Year", value_name="Value"
)
long_df["Year"] = long_df["Year"].str.replace("YR", "").astype(int)
long_df["series"] = long_df["series"].map(indicators)

panel_df = long_df.pivot(
    index=["economy", "Year"], columns="series", values="Value"
).reset_index()

# 3. Separate India and Foreign Countries, then merge on Year
india_df = panel_df[panel_df["economy"] == "IND"][
    ["Year", "CPI_Inflation", "LCU_per_USD"]
].rename(
    columns={"CPI_Inflation": "India_CPI", "LCU_per_USD": "INR_per_USD"}
)

foreign_df = panel_df[panel_df["economy"] != "IND"].rename(
    columns={
        "economy": "Foreign_Country",
        "CPI_Inflation": "Foreign_CPI",
        "LCU_per_USD": "Foreign_per_USD",
    }
)

df = pd.merge(foreign_df, india_df, on="Year").sort_values(
    by=["Foreign_Country", "Year"]
)

# 4. Calculate INR Exchange Rate against each foreign currency
df["INR_per_Foreign_Currency"] = (
    df["INR_per_USD"] / df["Foreign_per_USD"]
).round(4)

# 5. OPTION 3: Calculate annual % change and compare against each country's median % change
df["Annual_FX_Pct_Change"] = (
    df.groupby("Foreign_Country")["INR_per_Foreign_Currency"].pct_change() * 100
).round(2)

# Find the historical median % change separately for each foreign currency
country_medians = df.groupby("Foreign_Country")[
    "Annual_FX_Pct_Change"
].transform("median")

df["Exchange_Rate_Status"] = np.where(
    df["Annual_FX_Pct_Change"] > country_medians, "High", "Low"
)

# 6. Keep clean columns and drop rows with missing values
final_df = df.dropna(
    subset=["Annual_FX_Pct_Change", "India_CPI", "Foreign_CPI"]
)[
    [
        "Foreign_Country",
        "Year",
        "India_CPI",
        "Foreign_CPI",
        "INR_per_Foreign_Currency",
        "Annual_FX_Pct_Change",
        "Exchange_Rate_Status",
    ]
]

# 7. Print preview, verify the 50/50 High vs. Low balance, and save to CSV
print(final_df.head(10))
print("\n--- High vs. Low Count per Country ---")
print(
    pd.crosstab(
        final_df["Foreign_Country"], final_df["Exchange_Rate_Status"]
    )
)

final_df.to_csv(
    r"C:\Users\LENOVO\Desktop\books\cpi_and_inr_exchange_rate_option3.csv",
    index=False,
)
print("\nSaved successfully as cpi_and_inr_exchange_rate_option3.csv!")
