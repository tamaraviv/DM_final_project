import sys
import io
import pandas as pd
import numpy as np
import os

if sys.stdout and hasattr(sys.stdout, 'buffer'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

local_dir = os.path.join(os.getcwd(), "ניתוח מאגרי מידע בלימודים")
desktop_dir = os.path.join(r"C:\Users\gitma\Desktop\hw", "ניתוח מאגרי מידע בלימודים")
file_path = os.path.join(desktop_dir, "cleaned_economic_wars_dataset.csv")
if not os.path.exists(file_path):
    file_path = os.path.join(local_dir, "cleaned_economic_wars_dataset.csv")

print(f"--- Data QA Health Check on: {file_path} ---")
df = pd.read_csv(file_path)

# Check 1: Missing Values
null_counts = df.isnull().sum().sum()
print(f"\nTotal NaN / Null values across entire dataset: {null_counts}")
if null_counts == 0:
    print("[PASSED] Absolutely zero missing values found.")
else:
    print("[FAILED] Missing values detected!")

# Check 2: Numeric integrity check
numeric_cols = ['Start_Year', 'End_Year', 'Casualties', 'Pre_War_GDP_Trend', 'Post_War_Impact', 'Recovery_Trend']
print("\n--- Numeric Column Purity Inspection ---")
all_numeric = True
for col in numeric_cols:
    is_num = pd.api.types.is_numeric_dtype(df[col])
    try:
        pd.to_numeric(df[col], errors='raise')
    except Exception as e:
        is_num = False
        print(f"Non-numeric anomaly found in {col}: {e}")
    print(f"Column '{col}' -> Is Purely Numeric: {is_num} (Dtype: {df[col].dtype})")
    if not is_num:
        all_numeric = False

if all_numeric:
    print("[PASSED] All numeric columns are 100% pure with zero hidden string contamination.")
else:
    print("[FAILED] Non-numeric strings found in numeric columns!")

# Check 3: Summary statistics and outlier checks
print("\n--- df.describe() Output ---")
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)
print(df.describe().to_string())

# Check for impossible extreme outliers
gdp_cols = ['Pre_War_GDP_Trend', 'Post_War_Impact', 'Recovery_Trend']
print("\n--- Outlier & Anomaly Inspection ---")
for col in gdp_cols:
    min_val = df[col].min()
    max_val = df[col].max()
    print(f"{col}: Min = {min_val}%, Max = {max_val}%")
    # A drop > 100% in annual GDP growth is mathematically unusual unless severe deflation/currency rebasing occurred
    if min_val < -80 or max_val > 150:
        print(f"[NOTE] Extreme macro fluctuation observed in {col} (Min: {min_val}, Max: {max_val})")
    else:
        print(f"[PASSED] {col} is bounded within standard macroeconomic limits (-80% to +150%).")
