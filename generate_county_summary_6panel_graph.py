"""
Generate a county summary panel graph with 6 selected panels (one per county).
Each panel: weekly COVID-19 incidence rate by HIV group (PWH vs Non-PWH) for that county.
Uses MSA data only. Output: aim3_msa_graphs/Figure_County_Summary_6Panels_MSA.png and .pdf
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

DOWNLOADS = r'C:\Users\tenda\Downloads'
GRAPH_DIR = os.path.join(DOWNLOADS, 'aim3_msa_graphs')
DATA_XLSX = os.path.join(DOWNLOADS, 'Aim3_Final_Restricted_MSA_MarDec2020.xlsx')
DATA_CSV = os.path.join(DOWNLOADS, 'Aim3_Final_Restricted_MSA_MarDec2020_with_RaceEthnicity.csv')
OUT_PNG = os.path.join(GRAPH_DIR, 'Figure_County_Summary_6Panels_MSA.png')
OUT_PDF = os.path.join(GRAPH_DIR, 'Figure_County_Summary_6Panels_MSA.pdf')

# 6 selected MSA counties (large and diverse)
SELECTED_COUNTIES = ['DADE', 'BROWARD', 'ORANGE', 'HILLSBOROUGH', 'PINELLAS', 'PALM BEACH']


def load_msa_data():
    if os.path.isfile(DATA_XLSX):
        df = pd.read_excel(DATA_XLSX, sheet_name=0)
    elif os.path.isfile(DATA_CSV):
        df = pd.read_csv(DATA_CSV)
    else:
        raise FileNotFoundError(f"MSA data not found: {DATA_XLSX} or {DATA_CSV}")
    df['week_start'] = pd.to_datetime(df['week_start'])
    return df


def main():
    df = load_msa_data()
    # Use only counties that exist in the data; if fewer than 6, take top 6 by row count
    available = df['county_std'].value_counts()
    selected = [c for c in SELECTED_COUNTIES if c in df['county_std'].values]
    if len(selected) < 6:
        top6 = available.head(6).index.tolist()
        selected = list(dict.fromkeys(selected + [c for c in top6 if c not in selected]))[:6]
    df_sel = df[df['county_std'].isin(selected)]

    fig, axes = plt.subplots(2, 3, figsize=(16, 10))
    axes = axes.flatten()

    for idx, county in enumerate(selected):
        if idx >= 6:
            break
        ax = axes[idx]
        county_data = df_sel[df_sel['county_std'] == county].sort_values('week_start')
        for group in ['Non_PWH', 'PWH']:
            g = county_data[county_data['hiv_group'] == group]
            if len(g) > 0:
                label = 'PWH' if group == 'PWH' else 'Non-PWH'
                ax.plot(g['week_start'], g['weekly_incidence_rate'], label=label, linewidth=2, marker='o', markersize=3)
        ax.set_title(county, fontsize=12, fontweight='bold')
        ax.set_xlabel('Week', fontsize=10)
        ax.set_ylabel('Incidence per 100,000', fontsize=10)
        ax.legend(loc='best', fontsize=9)
        ax.grid(True, alpha=0.3)
        ax.tick_params(axis='x', rotation=45)

    # Hide any unused subplots (if fewer than 6 counties)
    for j in range(len(selected), 6):
        axes[j].set_visible(False)

    plt.suptitle('County Summary: Weekly COVID-19 Incidence Rates by HIV Status\nFlorida MSA Counties, March-December 2020',
                 fontsize=14, fontweight='bold', y=1.02)
    plt.tight_layout()
    os.makedirs(GRAPH_DIR, exist_ok=True)
    plt.savefig(OUT_PNG, dpi=300, bbox_inches='tight')
    plt.savefig(OUT_PDF, bbox_inches='tight')
    plt.close()
    print(f"Saved: {OUT_PNG}")
    print(f"Saved: {OUT_PDF}")


if __name__ == '__main__':
    main()
