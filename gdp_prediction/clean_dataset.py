import sys
import io
import pandas as pd
import numpy as np
import re
import os

# Ensure clean UTF-8 printing in terminal
if sys.stdout and hasattr(sys.stdout, 'buffer'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# Locate and load Base Data
folder_name = "ניתוח מאגרי מידע בלימודים"
local_dir = os.path.join(os.getcwd(), folder_name)
desktop_dir = os.path.join(r"C:\Users\gitma\Desktop\hw", folder_name)

input_file = os.path.join(local_dir, "final_economic_wars_dataset.csv")
if not os.path.exists(input_file):
    input_file = os.path.join(desktop_dir, "final_economic_wars_dataset.csv")

print(f"Loading dataset from: {input_file}")
df = pd.read_csv(input_file)
print(f"Initial row count: {len(df)}")

# Step 1: Remove Missing Values
df = df.dropna().copy()
print(f"Row count after dropping NaNs: {len(df)}")

# Step 2: Clean Text Columns (War_Name and Country)
def clean_text(text):
    if pd.isna(text):
        return ""
    val = str(text).strip()
    # Remove multiple consecutive spaces and trailing filler spaces
    val = re.sub(r'\s+', ' ', val)
    # Fix wide spacing around hyphens (e.g., 'Indonesian-                       Malaysian' -> 'Indonesian-Malaysian')
    val = re.sub(r'\s*-\s*', '-', val)
    # Correct obvious typos like leading 'y ' before capitalized words (e.g., 'y Vietnam War' -> 'Vietnam War', 'y Cuban Revolution' -> 'Cuban Revolution')
    val = re.sub(r'^y\s+([A-Z])', r'\1', val)
    val = re.sub(r'^y\s+([A-Za-z])', r'\1', val)
    return val.strip()

df['War_Name'] = df['War_Name'].apply(clean_text)
df['Country'] = df['Country'].apply(clean_text)
df['War_Type'] = df['War_Type'].apply(clean_text)

# Deduplicate in case string cleanup resulted in completely identical records
df = df.drop_duplicates().reset_index(drop=True)

# Step 3: Verify and Enforce Data Types
df['Pre_War_GDP_Trend'] = pd.to_numeric(df['Pre_War_GDP_Trend'], errors='coerce').astype(float)
df['Post_War_Impact'] = pd.to_numeric(df['Post_War_Impact'], errors='coerce').astype(float)
df['Recovery_Trend'] = pd.to_numeric(df['Recovery_Trend'], errors='coerce').astype(float)
df['Casualties'] = pd.to_numeric(df['Casualties'], errors='coerce').astype(int)
df['Start_Year'] = pd.to_numeric(df['Start_Year'], errors='coerce').astype(int)
df['End_Year'] = pd.to_numeric(df['End_Year'], errors='coerce').astype(int)
df['War_on_Own_Soil'] = df['War_on_Own_Soil'].astype(bool)

# Drop any newly generated NaNs from type coercion if any occurred
df = df.dropna().reset_index(drop=True)

# Step 4: Save the cleaned DataFrame
os.makedirs(local_dir, exist_ok=True)
output_local = os.path.join(local_dir, "cleaned_economic_wars_dataset.csv")
output_desktop = os.path.join(desktop_dir, "cleaned_economic_wars_dataset.csv")

df.to_csv(output_local, index=False, encoding='utf-8-sig')
print(f"\nSaved cleaned dataset to local workspace: {output_local}")

try:
    os.makedirs(desktop_dir, exist_ok=True)
    df.to_csv(output_desktop, index=False, encoding='utf-8-sig')
    print(f"Saved cleaned dataset to study folder: {output_desktop}")
except PermissionError:
    print(f"Notice: Could not save to {output_desktop} because the file is currently open in Excel or another application.")

print("\n--- df.info() Output ---")
df.info()

print("\n--- First 5 Rows of Cleaned DataFrame ---")
print(df.head(5).to_string(index=False))
