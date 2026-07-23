import pandas as pd
import numpy as np
import json
import os
from sklearn.preprocessing import StandardScaler

def main():
    base_dir = r"c:\Users\avivt\PycharmProjects\pythonLab1\dataMining\finalProject\GDP Timeline Graph"
    input_path = os.path.join(base_dir, "filtered_wdi.csv")
    output_wide_path = os.path.join(base_dir, "preprocessed_wide.csv")
    output_norm_path = os.path.join(base_dir, "normalized_wide.csv")
    report_path = os.path.join(base_dir, "preprocessing_report.json")
    
    if not os.path.exists(input_path):
        print(f"Error: Could not find {input_path}")
        return
        
    print("Loading filtered WDI data...")
    df = pd.read_csv(input_path)
    
    # Define mapping of indicators to friendly names
    indicator_map = {
        "WB_WDI_NY_GDP_MKTP_KD": "GDP",
        "WB_WDI_NY_GDP_MKTP_KD_ZG": "GDP_growth",
        "WB_WDI_FP_CPI_TOTL_ZG": "Inflation",
        "WB_WDI_SP_POP_TOTL": "Population",
        "WB_WDI_NE_TRD_GNFS_ZS": "Trade",
        "WB_WDI_BX_KLT_DINV_WD_GD_ZS": "FDI",
        "WB_WDI_SL_UEM_TOTL_ZS": "Unemployment",
        "WB_WDI_MS_MIL_XPND_GD_ZS": "Military_Expenditure",
        "WB_WDI_NY_GDP_PCAP_KD": "GDP_per_capita",
        "WB_WDI_SP_POP_GROW": "Population_growth"
    }
    
    # Filter for the relevant indicators
    df_filtered = df[df["INDICATOR"].isin(indicator_map.keys())].copy()
    df_filtered["IndicatorName"] = df_filtered["INDICATOR"].map(indicator_map)
    
    print("Pivoting data to wide format...")
    # Pivot to wide format: Index = [Country, Year], Columns = IndicatorName
    pivot_df = df_filtered.pivot_table(
        index=["REF_AREA_LABEL", "TIME_PERIOD"],
        columns="IndicatorName",
        values="OBS_VALUE"
    ).reset_index()
    
    # Rename columns to match standard format
    pivot_df.rename(columns={"REF_AREA_LABEL": "Country", "TIME_PERIOD": "Year"}, inplace=True)
    
    # Standardize country names as requested
    country_rename = {
        "Czechia": "Czech Republic",
        "Slovak Republic": "Slovakia"
    }
    pivot_df["Country"] = pivot_df["Country"].replace(country_rename)
    
    # Define the 11 target countries
    target_countries = [
        "Hungary", "Bulgaria", "Romania", "Austria", "Greece", "Italy", "Slovenia",
        "Czech Republic", "Poland", "Slovakia", "Germany"
    ]
    
    # Filter to make sure we only have target countries and years 1980-2010
    pivot_df = pivot_df[pivot_df["Country"].isin(target_countries)]
    pivot_df = pivot_df[(pivot_df["Year"] >= 1980) & (pivot_df["Year"] <= 2010)]
    
    # Reindex to ensure every country has all 31 years (1980 to 2010)
    all_combos = pd.MultiIndex.from_product(
        [target_countries, list(range(1980, 2011))],
        names=["Country", "Year"]
    ).to_frame().reset_index(drop=True)
    
    pivot_df = pd.merge(all_combos, pivot_df, on=["Country", "Year"], how="left")
    
    # Calculate missing values before imputation
    missing_before = pivot_df.isnull().sum().to_dict()
    print("\nMissing values before imputation:")
    for col, val in missing_before.items():
        if col not in ["Country", "Year"]:
            print(f"  {col}: {val} missing ({val / len(pivot_df) * 100:.1f}%)")
            
    # Record detailed missing values by country and column
    missing_by_country = {}
    for country in target_countries:
        c_df = pivot_df[pivot_df["Country"] == country]
        missing_by_country[country] = c_df.isnull().sum().to_dict()
        del missing_by_country[country]["Country"]
        del missing_by_country[country]["Year"]
        
    print("\nApplying time-series interpolation...")
    # Apply interpolation per country
    imputed_rows = []
    for country, group in pivot_df.groupby("Country"):
        group = group.sort_values("Year")
        # 1. Linear interpolation for internal gaps
        # 2. Forward fill for trailing missing values
        # 3. Backward fill for leading missing values (such as pre-independence years and pre-1991 unemployment)
        group_imputed = group.copy()
        numeric_cols = group_imputed.select_dtypes(include=[np.number]).columns.drop("Year")
        
        # We do linear interpolation, then forward fill, then backward fill
        group_imputed[numeric_cols] = group_imputed[numeric_cols].interpolate(method="linear", limit_direction="both")
        group_imputed[numeric_cols] = group_imputed[numeric_cols].ffill().bfill()
        
        imputed_rows.append(group_imputed)
        
    pivot_df_imputed = pd.concat(imputed_rows, ignore_index=True).sort_values(["Country", "Year"]).reset_index(drop=True)
    
    # Calculate missing values after imputation
    missing_after = pivot_df_imputed.isnull().sum().to_dict()
    print("\nMissing values after imputation:")
    for col, val in missing_after.items():
        if col not in ["Country", "Year"]:
            print(f"  {col}: {val} missing")
            
    # Save the imputed dataset
    pivot_df_imputed.to_csv(output_wide_path, index=False)
    print(f"\nSaved clean preprocessed dataset to: {output_wide_path}")
    
    # Normalize numerical features using StandardScaler
    print("\nNormalizing numerical features...")
    numeric_cols = pivot_df_imputed.columns.drop(["Country", "Year"])
    
    scaler = StandardScaler()
    normalized_df = pivot_df_imputed.copy()
    normalized_df[numeric_cols] = scaler.fit_transform(pivot_df_imputed[numeric_cols])
    
    # Save normalized dataset
    normalized_df.to_csv(output_norm_path, index=False)
    print(f"Saved normalized dataset to: {output_norm_path}")
    
    # Write a preprocessing report JSON
    report = {
        "missing_before": missing_before,
        "missing_after": missing_after,
        "missing_by_country_before": missing_by_country,
        "total_records": len(pivot_df_imputed),
        "countries": target_countries,
        "years_range": [1980, 2010],
        "features": list(numeric_cols),
        "imputation_method": "Linear interpolation for internal gaps, followed by forward-fill and backward-fill to handle boundaries (such as pre-independence periods or pre-1991 unemployment data)."
    }
    
    with open(report_path, "w") as f:
        json.dump(report, f, indent=2)
    print(f"Saved preprocessing report to: {report_path}")
    print("Preprocessing completed successfully!")

if __name__ == "__main__":
    main()
