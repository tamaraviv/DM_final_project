import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import json
import os

def main():
    excel_path = 'mpd2023_web.xlsx'
    sheet_name = 'Full data'
    
    if not os.path.exists(excel_path):
        print(f"Error: Could not find {excel_path} in current directory.")
        return
        
    print("Loading data from Excel...")
    df = pd.read_excel(excel_path, sheet_name=sheet_name)
    
    # Filter years 1910 to 1950
    df_filtered = df[(df['year'] >= 1910) & (df['year'] <= 1950)]
    
    # Target countries mapping
    # Key is name in Excel, Value is display name on chart
    country_mapping = {
        'United Kingdom': 'United Kingdom',
        'United States': 'United States',
        'Germany': 'Germany',
        'Poland': 'Poland',
        'Japan': 'Japan',
        'France': 'France',
        'China': 'China',
        'Turkey': 'Turkey (Ottoman Empire)',
        'Russian Federation': 'Russia'
    }
    
    # Subset to targeted countries
    df_subset = df_filtered[df_filtered['country'].isin(country_mapping.keys())].copy()
    
    # Map country names to display names
    df_subset['display_name'] = df_subset['country'].map(country_mapping)
    
    # Pivot data: Index = year, Columns = display_name, Values = gdppc
    df_pivot = df_subset.pivot(index='year', columns='display_name', values='gdppc')
    
    # Reindex to ensure we have every year from 1910 to 1950 inclusive
    all_years = list(range(1910, 1951))
    df_pivot = df_pivot.reindex(all_years)
    
    # Create the interpolated pivot table
    # Interpolate linearly per column (country), only between known points (no extrapolation)
    df_interpolated = df_pivot.interpolate(method='linear', limit_area='inside')
    
    # Prepare distinct colors for 9 countries
    colors = {
        'United States': '#38bdf8',          # Vibrant Light Blue
        'United Kingdom': '#f43f5e',         # Rose Red
        'Germany': '#fb923c',                # Orange-Brown
        'France': '#c084fc',                 # Pastel Purple
        'Japan': '#f87171',                  # Soft Red
        'Russia': '#34d399',                 # Emerald Green
        'Poland': '#fbbf24',                 # Amber Yellow
        'China': '#f472b6',                  # Light Pink
        'Turkey (Ottoman Empire)': '#22d3ee' # Cyan
    }
    
    # Setup plotting aesthetics (dark, premium theme)
    plt.rcParams['font.family'] = 'sans-serif'
    plt.rcParams['font.sans-serif'] = ['Helvetica', 'Arial', 'DejaVu Sans']
    
    # Define function to apply consistent styling to a chart
    def style_ax(ax, title):
        ax.set_facecolor('#0f172a') # Slate-900 background
        ax.set_title(title, fontsize=14, fontweight='bold', color='#f8fafc', pad=15)
        ax.set_xlabel('Year', fontsize=11, color='#94a3b8', labelpad=10)
        ax.set_ylabel('GDP per Capita (raw GDPPC in 2011$)', fontsize=11, color='#94a3b8', labelpad=10)
        ax.tick_params(colors='#94a3b8', labelsize=10)
        ax.set_xlim(1910, 1950)
        ax.set_xticks(range(1910, 1951, 5))
        ax.grid(True, which='both', color='#334155', linestyle=':', linewidth=0.5)
        
        # Add bands for WWI and WWII
        # World War I (1914 - 1918)
        ax.axvspan(1914, 1918, color='#dc2626', alpha=0.12, label='World War I')
        # World War II (1939 - 1945)
        ax.axvspan(1939, 1945, color='#dc2626', alpha=0.18, label='World War II')
        # Great Depression starts (1929)
        ax.axvline(1929, color='#eab308', linestyle='--', linewidth=1.2, alpha=0.7, label='Great Depression (1929)')
        
        # Custom legend handling to avoid duplicate labels for span bands
        handles, labels = ax.get_legend_handles_labels()
        by_label = dict(zip(labels, handles))
        
        # Order legend to show countries first, then events
        ordered_labels = [c for c in colors.keys() if c in by_label]
        event_labels = ['World War I', 'World War II', 'Great Depression (1929)']
        for el in event_labels:
            if el in by_label:
                ordered_labels.append(el)
                
        ordered_handles = [by_label[l] for l in ordered_labels]
        
        legend = ax.legend(ordered_handles, ordered_labels, loc='upper left', framealpha=0.8, 
                           facecolor='#1e293b', edgecolor='#334155', fontsize=9)
        for text in legend.get_texts():
            text.set_color('#f8fafc')

    # --- Chart 1: Raw Data with Gaps ---
    print("Generating Raw Data Chart...")
    fig_raw, ax_raw = plt.subplots(figsize=(12, 7.5), facecolor='#0f172a')
    for country in colors:
        if country in df_pivot.columns:
            ax_raw.plot(df_pivot.index, df_pivot[country], marker='o', markersize=3, 
                        linewidth=1.8, color=colors[country], label=country)
            
    style_ax(ax_raw, "GDP Timeline (1910–1950): Raw Data with Historical Gaps")
    fig_raw.tight_layout()
    fig_raw.savefig('gdp_timeline_raw.png', dpi=300, facecolor='#0f172a')
    plt.close(fig_raw)
    print("Saved gdp_timeline_raw.png")

    # --- Chart 2: Interpolated Data ---
    print("Generating Interpolated Data Chart...")
    fig_int, ax_int = plt.subplots(figsize=(12, 7.5), facecolor='#0f172a')
    for country in colors:
        if country in df_interpolated.columns:
            # We want to display the line where it is interpolated
            # To show what is interpolated and what is real, we can plot the line,
            # and draw markers ONLY on the original points! This is a great touch for transparency.
            # Plot the line (interpolated)
            ax_int.plot(df_interpolated.index, df_interpolated[country], linestyle='-',
                        linewidth=1.8, color=colors[country], label=country)
            # Plot the markers for original data points only
            original_data = df_pivot[country].dropna()
            ax_int.scatter(original_data.index, original_data.values, color=colors[country], 
                           s=12, zorder=3)
            
    style_ax(ax_int, "GDP Timeline (1910–1950): Interpolated Trends for Comparative Analysis")
    fig_int.tight_layout()
    fig_int.savefig('gdp_timeline_interpolated.png', dpi=300, facecolor='#0f172a')
    plt.close(fig_int)
    print("Saved gdp_timeline_interpolated.png")

    # --- Output JSON data for Web App ---
    print("Generating JSON data for web app...")
    json_data = {
        "years": all_years,
        "countries": list(colors.keys()),
        "colors": colors,
        "raw": {},
        "interpolated": {}
    }
    
    for country in colors:
        # Convert NaN to None for JSON compliance
        json_data["raw"][country] = [None if np.isnan(val) else float(val) for val in df_pivot[country]]
        json_data["interpolated"][country] = [None if np.isnan(val) else float(val) for val in df_interpolated[country]]
        
    with open('gdp_data.json', 'w') as f:
        json.dump(json_data, f, indent=2)
    print("Saved gdp_data.json")

    # Save as JS file for local CORS-free loading
    with open('gdp_data.js', 'w') as f:
        f.write("// Auto-generated GDP data for CORS-free local execution\n")
        f.write("window.gdpData = ")
        json.dump(json_data, f, indent=2)
        f.write(";\n")
    print("Saved gdp_data.js")
    
    print("All tasks completed successfully!")

if __name__ == '__main__':
    main()

