"""
Generate County-Level Policy Frequency Table
Shows frequency (county-weeks) of each policy in each county
"""

import pandas as pd
import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
import os
import warnings
warnings.filterwarnings('ignore')

DOWNLOADS = r'C:\Users\tenda\Downloads'
DATA_XLSX = os.path.join(DOWNLOADS, 'Aim3_Final_Restricted_MSA_MarDec2020.xlsx')
DATA_CSV = os.path.join(DOWNLOADS, 'Aim3_Final_Restricted_MSA_MarDec2020_with_RaceEthnicity.csv')

print("="*80)
print("GENERATING COUNTY-LEVEL POLICY FREQUENCY TABLE (MSA COUNTIES ONLY)")
print("="*80)

# Read MSA data
if os.path.isfile(DATA_XLSX):
    file_path = DATA_XLSX
elif os.path.isfile(DATA_CSV):
    file_path = DATA_CSV
else:
    file_path = os.path.join(DOWNLOADS, 'county_weekly_panel_lag_final.xlsx')
    print("WARNING: MSA file not found. Using full panel.")

print(f"\nReading data from: {file_path}")

try:
    if file_path.endswith('.csv'):
        df = pd.read_csv(file_path)
    else:
        df = pd.read_excel(file_path, sheet_name=0)
    print(f"Data loaded: {df.shape[0]:,} rows")
except Exception as e:
    print(f"Error: {e}")
    exit()

# If full panel, filter to study period (Mar-Dec 2020)
if 'week_start' in df.columns:
    df['week_start'] = pd.to_datetime(df['week_start'])
    if not file_path.endswith('MarDec2020.xlsx') and not file_path.endswith('RaceEthnicity.csv'):
        study_start = pd.to_datetime('2020-03-01')
        study_end = pd.to_datetime('2020-12-31')
        df = df[(df['week_start'] >= study_start) & (df['week_start'] <= study_end)].copy()
        print(f"Data filtered to study period: 2020-03-01 to 2020-12-31")
print(f"Counties: {df['county_std'].nunique()}")

# Get unique county-weeks (drop HIV group duplication)
df_unique = df.drop_duplicates(subset=['county_std', 'week_start'])

# Policy variables
policy_vars = ['emergency_decl', 'stay_home', 'any_mask_policy', 
               'gathering_limits', 'business_closure', 'school_closure']
policy_names = ['Emergency Declaration', 'Stay-at-Home', 'Mask Policy',
                'Gathering Limits', 'Business Closure', 'School Closure']

# Create output directory
output_dir = r'C:\Users\tenda\Downloads\formatted_tables'
os.makedirs(output_dir, exist_ok=True)

# Calculate policy frequency by county
print("\nCalculating policy frequencies by county...")

county_policy_freq = df_unique.groupby('county_std')[policy_vars].sum().reset_index()

# Calculate total weeks per county
county_weeks = df_unique.groupby('county_std').size().reset_index(name='Total_Weeks')
county_policy_freq = county_policy_freq.merge(county_weeks, on='county_std', how='left')

# Rename county column
county_policy_freq = county_policy_freq.rename(columns={'county_std': 'County'})

# Rename policy columns
rename_dict = dict(zip(policy_vars, policy_names))
county_policy_freq = county_policy_freq.rename(columns=rename_dict)

# Calculate percentages
for policy in policy_names:
    county_policy_freq[f'{policy}_Pct'] = (county_policy_freq[policy] / county_policy_freq['Total_Weeks']) * 100

# Sort by county name
county_policy_freq = county_policy_freq.sort_values('County').reset_index(drop=True)

print(f"Processed {len(county_policy_freq)} counties")

# Create Excel workbook
wb = Workbook()
ws = wb.active
ws.title = "County Policy Frequency"

# Styles
header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
header_font = Font(bold=True, color="FFFFFF", size=11)
title_font = Font(bold=True, size=12)
data_font = Font(size=9)
border = Border(left=Side(style='thin'), right=Side(style='thin'), 
                top=Side(style='thin'), bottom=Side(style='thin'))
center_align = Alignment(horizontal='center', vertical='center')
left_align = Alignment(horizontal='left', vertical='center')

# Title
ws.merge_cells('A1:O1')
ws['A1'] = 'Table: Policy Frequency by County (MSA Counties, County-Weeks with Policy Active)'
ws['A1'].font = Font(bold=True, size=12)
ws['A1'].alignment = center_align

# Headers
headers = ['County', 'Total Weeks'] + [f'{p}\n(n)' for p in policy_names] + [f'{p}\n(%)' for p in policy_names]
for col_idx, header in enumerate(headers, 1):
    cell = ws.cell(row=3, column=col_idx)
    cell.value = header
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = center_align
    cell.border = border

# Data rows
row = 4
for idx, county_row in county_policy_freq.iterrows():
    col = 1
    ws.cell(row=row, column=col).value = county_row['County']
    ws.cell(row=row, column=col).alignment = left_align
    ws.cell(row=row, column=col).border = border
    ws.cell(row=row, column=col).font = data_font
    
    col += 1
    ws.cell(row=row, column=col).value = int(county_row['Total_Weeks'])
    ws.cell(row=row, column=col).alignment = center_align
    ws.cell(row=row, column=col).border = border
    ws.cell(row=row, column=col).font = data_font
    
    # Policy counts
    for policy in policy_names:
        col += 1
        ws.cell(row=row, column=col).value = int(county_row[policy])
        ws.cell(row=row, column=col).alignment = center_align
        ws.cell(row=row, column=col).border = border
        ws.cell(row=row, column=col).font = data_font
    
    # Policy percentages
    for policy in policy_names:
        col += 1
        ws.cell(row=row, column=col).value = f"{county_row[f'{policy}_Pct']:.1f}%"
        ws.cell(row=row, column=col).alignment = center_align
        ws.cell(row=row, column=col).border = border
        ws.cell(row=row, column=col).font = data_font
    
    row += 1

# Add summary row
row += 1
ws.cell(row=row, column=1).value = "TOTAL/MEAN"
ws.cell(row=row, column=1).font = Font(bold=True)
ws.cell(row=row, column=1).alignment = left_align
ws.cell(row=row, column=1).border = border

col = 2
ws.cell(row=row, column=col).value = int(county_policy_freq['Total_Weeks'].sum())
ws.cell(row=row, column=col).font = Font(bold=True)
ws.cell(row=row, column=col).alignment = center_align
ws.cell(row=row, column=col).border = border

for policy in policy_names:
    col += 1
    ws.cell(row=row, column=col).value = int(county_policy_freq[policy].sum())
    ws.cell(row=row, column=col).font = Font(bold=True)
    ws.cell(row=row, column=col).alignment = center_align
    ws.cell(row=row, column=col).border = border

for policy in policy_names:
    col += 1
    total_weeks = county_policy_freq['Total_Weeks'].sum()
    total_policy = county_policy_freq[policy].sum()
    overall_pct = (total_policy / total_weeks) * 100
    ws.cell(row=row, column=col).value = f"{overall_pct:.1f}%"
    ws.cell(row=row, column=col).font = Font(bold=True)
    ws.cell(row=row, column=col).alignment = center_align
    ws.cell(row=row, column=col).border = border

# Adjust column widths
ws.column_dimensions['A'].width = 20  # County
ws.column_dimensions['B'].width = 12  # Total Weeks
for i in range(3, 15):
    ws.column_dimensions[chr(64 + i)].width = 18  # Policy columns

# Freeze panes
ws.freeze_panes = 'C4'

wb.save(f'{output_dir}/County_Policy_Frequency_Table.xlsx')
print(f"\nSaved: County_Policy_Frequency_Table.xlsx")

# Also create a CSV version for easy viewing
county_policy_freq.to_csv(f'{output_dir}/County_Policy_Frequency_Table.csv', index=False)
print(f"Saved: County_Policy_Frequency_Table.csv")

# Print summary
print("\n" + "="*80)
print("SUMMARY STATISTICS")
print("="*80)
print(f"\nTotal counties: {len(county_policy_freq)}")
print(f"\nPolicy frequency across all counties:")
for policy in policy_names:
    total = int(county_policy_freq[policy].sum())
    total_weeks = county_policy_freq['Total_Weeks'].sum()
    pct = (total / total_weeks) * 100
    counties_with = (county_policy_freq[policy] > 0).sum()
    print(f"  {policy}:")
    print(f"    Total county-weeks: {total:,}")
    print(f"    Percentage: {pct:.1f}%")
    print(f"    Counties with policy: {counties_with}/{len(county_policy_freq)}")

print("\n" + "="*80)
print("COUNTY POLICY FREQUENCY TABLE GENERATED")
print("="*80)
print(f"\nFiles saved to: {output_dir}")
print("  - County_Policy_Frequency_Table.xlsx")
print("  - County_Policy_Frequency_Table.csv")
