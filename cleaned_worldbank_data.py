import pandas as pd

# 1. Load your original dataset (update the filename if needed)
df = pd.read_csv('cpi_and_inr_exchange_rate_option3.csv')

# 2. Sort chronologically by country and year before creating lagged features
df = df.sort_values(by=['Foreign_Country', 'Year']).reset_index(drop=True)

# 3. Engineer leakage-free features
# Inflation spread (India CPI minus Foreign CPI)
df['CPI_Spread'] = df['India_CPI'] - df['Foreign_CPI']

df['Prev_Year_FX_Rate'] = df.groupby('Foreign_Country')[
    'INR_per_Foreign_Currency'
].shift(1)
df['Prev_Year_FX_Pct_Change'] = df.groupby('Foreign_Country')[
    'Annual_FX_Pct_Change'
].shift(1)

# print('--- STEP 2: ADDED CPI_SPREAD & PREVIOUS YEAR FEATURES ---')
# print(f'Shape: {df.shape[0]} rows, {df.shape[1]} columns')
# print(df.head(3), '\n')

# 4. Drop first year (1991) rows with NaN values
df = df.dropna().reset_index(drop=True)
# print('--- STEP 3: DROPPED 1991 ROWS (MISSING PRIOR YEAR) ---')
# print(f'Remaining rows: {df.shape[0]}\n')

# 5. Drop leaky columns & reorder target column to the end
leaky_columns = ['Annual_FX_Pct_Change', 'INR_per_Foreign_Currency', 'Year']
df_clean = df.drop(columns=leaky_columns)

cols = [c for c in df_clean.columns if c != 'Exchange_Rate_Status'] + [
    'Exchange_Rate_Status'
]
df_clean = df_clean[cols]

print('--- STEP 4: FINAL CLEANED DATA (LEAKY COLUMNS REMOVED) ---')
print(f'Final Shape: {df_clean.shape[0]} rows, {df_clean.shape[1]} columns')
print(df_clean.head(5), '\n')

# 6. Save to CSV
df_clean.to_csv(r"C:\Users\LENOVO\Desktop\books\cpi_and_inrrr_exchange_rate_cleaned_.csv", index=False)
print('SUCCESS: Saved to cleaned_exchange_rate_data.csv1!')
