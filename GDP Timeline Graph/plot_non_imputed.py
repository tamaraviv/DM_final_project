import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Check both standard and subfolder paths for the dataset
    input_path = os.path.join(base_dir, "datasets", "filtered_wdi.csv")
    if not os.path.exists(input_path):
        input_path = os.path.join(base_dir, "filtered_wdi.csv")
        
    if not os.path.exists(input_path):
        print(f"Error: Could not find filtered_wdi.csv in {base_dir} or its datasets/ folder.")
        return
        
    print(f"Loading raw filtered WDI data from: {input_path}")
    df = pd.read_csv(input_path)
    
    # Filter for GDP growth indicator only
    gdp_growth_indicator = "WB_WDI_NY_GDP_MKTP_KD_ZG"
    df_filtered = df[df["INDICATOR"] == gdp_growth_indicator].copy()
    
    # Select and rename columns
    df_filtered = df_filtered[["REF_AREA_LABEL", "TIME_PERIOD", "OBS_VALUE"]]
    df_filtered.rename(columns={"REF_AREA_LABEL": "Country", "TIME_PERIOD": "Year", "OBS_VALUE": "GDP_growth"}, inplace=True)
    
    # Standardize country names
    country_rename = {
        "Czechia": "Czech Republic",
        "Slovak Republic": "Slovakia"
    }
    df_filtered["Country"] = df_filtered["Country"].replace(country_rename)
    
    # Define target countries and years
    target_countries = [
        "Hungary", "Bulgaria", "Romania", "Austria", "Greece", "Italy", "Slovenia",
        "Czech Republic", "Poland", "Slovakia", "Germany"
    ]
    
    df_filtered = df_filtered[df_filtered["Country"].isin(target_countries)]
    df_filtered = df_filtered[(df_filtered["Year"] >= 1980) & (df_filtered["Year"] <= 2010)]
    
    # Premium dark theme styling
    plt.style.use('dark_background')
    plt.rcParams.update({
        'figure.facecolor': '#0f172a',
        'axes.facecolor': '#1e293b',
        'axes.edgecolor': '#334155',
        'grid.color': '#334155',
        'text.color': '#f8fafc',
        'axes.labelcolor': '#94a3b8',
        'xtick.color': '#94a3b8',
        'ytick.color': '#94a3b8',
        'font.family': 'sans-serif',
        'font.sans-serif': ['Helvetica', 'Arial', 'DejaVu Sans']
    })
    
    country_colors = {
        'Austria': '#38bdf8',         # Sky Blue
        'Bulgaria': '#f43f5e',        # Rose Red
        'Hungary': '#34d399',         # Emerald Green
        'Greece': '#fbbf24',          # Amber Yellow
        'Italy': '#c084fc',           # Light Purple
        'Romania': '#22d3ee',         # Cyan
        'Slovenia': '#a7f3d0',        # Teal
        'Czech Republic': '#f472b6',   # Pink
        'Germany': '#fb923c',         # Orange
        'Poland': '#94a3b8',          # Slate Grey
        'Slovakia': '#fca5a5'         # Light Red
    }
    
    fig, ax = plt.subplots(figsize=(12, 6.5), facecolor='#0f172a')
    ax.set_facecolor('#1e293b')
    
    for country in target_countries:
        country_df = df_filtered[df_filtered["Country"] == country].sort_values("Year")
        # Matplotlib naturally leaves gaps if years are missing, or starts late
        # We will plot using the clean sorted years
        ax.plot(country_df["Year"], country_df["GDP_growth"], marker='o', markersize=3.5,
                linewidth=1.8, color=country_colors[country], label=country)
                
    # Add vertical markers for Yugoslavia conflicts
    ax.axvline(1991, color='#ef4444', linestyle='--', linewidth=1.5, alpha=0.9, label='1991: Dissolution Begins')
    ax.axvline(1995, color='#f97316', linestyle='-.', linewidth=1.5, alpha=0.9, label='1995: Peak Conflict')
    ax.axvline(2001, color='#ef4444', linestyle=':', linewidth=1.5, alpha=0.9, label='2001: End of Conflicts')
    
    ax.set_title("GDP Growth Time Series (1980–2010) - Real Data (Non-Imputed)", fontsize=14, fontweight='bold', pad=15)
    ax.set_xlabel("Year", fontsize=11, labelpad=8)
    ax.set_ylabel("GDP Growth (%)", fontsize=11, labelpad=8)
    ax.grid(True, linestyle=':', alpha=0.5)
    ax.set_xlim(1980, 2010)
    ax.set_xticks(range(1980, 2011, 2))
    
    legend = ax.legend(loc='upper right', bbox_to_anchor=(1.0, 1.0), framealpha=0.8, facecolor='#1e293b', edgecolor='#334155')
    for text in legend.get_texts():
        text.set_color('#f8fafc')
        
    plt.tight_layout()
    
    # Save to both paths
    output_png_main = os.path.join(base_dir, "v1_gdp_growth_non_imputed.png")
    output_png_graphs = os.path.join(base_dir, "graphs", "gdp_growth_timeseries_non_imputed.png")
    
    fig.savefig(output_png_main, dpi=300, facecolor='#0f172a')
    
    # Create graphs directory if it doesn't exist
    os.makedirs(os.path.dirname(output_png_graphs), exist_ok=True)
    fig.savefig(output_png_graphs, dpi=300, facecolor='#0f172a')
    
    plt.close(fig)
    print(f"Successfully saved non-imputed plots to:\n  - {output_png_main}\n  - {output_png_graphs}")

if __name__ == "__main__":
    main()
