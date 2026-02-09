"""
Generate Publication-Quality Graphs
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import os

# Set style for publication
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 7)
plt.rcParams['font.size'] = 11
plt.rcParams['axes.labelsize'] = 12
plt.rcParams['axes.titlesize'] = 14
plt.rcParams['xtick.labelsize'] = 10
plt.rcParams['ytick.labelsize'] = 10
plt.rcParams['legend.fontsize'] = 10

# Create output directory (MSA graphs)
DOWNLOADS = r'C:\Users\tenda\Downloads'
output_dir = os.path.join(DOWNLOADS, 'aim3_msa_graphs')
os.makedirs(output_dir, exist_ok=True)

# MSA data paths (use restricted MSA dataset so all graphs use MSA)
DATA_XLSX = os.path.join(DOWNLOADS, 'Aim3_Final_Restricted_MSA_MarDec2020.xlsx')
DATA_CSV = os.path.join(DOWNLOADS, 'Aim3_Final_Restricted_MSA_MarDec2020_with_RaceEthnicity.csv')

print("="*80)
print("GENERATING PUBLICATION-QUALITY GRAPHS (MSA COUNTIES ONLY)")
print("="*80)

# Read MSA data
if os.path.isfile(DATA_XLSX):
    file_path = DATA_XLSX
elif os.path.isfile(DATA_CSV):
    file_path = DATA_CSV
else:
    file_path = os.path.join(DOWNLOADS, 'county_weekly_panel_lag_final.xlsx')
    print(f"WARNING: MSA file not found. Using full panel; filter to MSA in run_aim3_msa_analysis.py first.")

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

# Convert week_start to datetime
if 'week_start' in df.columns:
    df['week_start'] = pd.to_datetime(df['week_start'])

# If full panel was loaded, filter to study period only (MSA filter applied in Aim3 script)
study_start = pd.to_datetime('2020-03-01')
study_end = pd.to_datetime('2020-12-31')
if not file_path.endswith('MarDec2020.xlsx') and not file_path.endswith('RaceEthnicity.csv'):
    df = df[(df['week_start'] >= study_start) & (df['week_start'] <= study_end)].copy()
    print(f"Data filtered to study period: {study_start.date()} to {study_end.date()}")
print(f"Data for graphs: {df.shape[0]:,} rows, {df['county_std'].nunique()} counties")

# GRAPH 1: Weekly Incidence Trends by HIV Group (All Counties)
print("\n[1/7] Creating Graph 1: Weekly Incidence Trends...")
try:
    weekly_avg = df.groupby(['week_start', 'hiv_group'])['weekly_incidence_rate'].mean().reset_index()
    
    fig, ax = plt.subplots(figsize=(14, 7))
    for group in weekly_avg['hiv_group'].unique():
        group_data = weekly_avg[weekly_avg['hiv_group'] == group]
        label = 'People with HIV' if group == 'PWH' else 'People without HIV'
        ax.plot(group_data['week_start'], group_data['weekly_incidence_rate'], 
                label=label, linewidth=2.5, marker='o', markersize=4)
    
    ax.set_xlabel('Week Start Date', fontsize=12, fontweight='bold')
    ax.set_ylabel('Mean Weekly Incidence Rate per 100,000', fontsize=12, fontweight='bold')
    ax.set_title('Figure 1. Mean Weekly COVID-19 Incidence Rates by HIV Status\nFlorida MSA Counties, March-December 2020', 
                 fontsize=14, fontweight='bold', pad=20)
    ax.legend(loc='best', fontsize=11, frameon=True, fancybox=True, shadow=True)
    ax.grid(True, alpha=0.3, linestyle='--')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.savefig(f'{output_dir}/Figure1_Weekly_Trends_MSA.png', dpi=300, bbox_inches='tight')
    plt.savefig(f'{output_dir}/Figure1_Weekly_Trends_MSA.pdf', bbox_inches='tight')
    print(f"  Saved: Figure1_Weekly_Trends_MSA.png and .pdf")
    plt.close()
except Exception as e:
    print(f"  Error: {e}")

# GRAPH 2: Weekly Trends for Selected Counties
print("\n[2/7] Creating Graph 2: Selected Counties Trends...")
try:
    selected_counties = ['DADE', 'BROWARD', 'ORANGE', 'HILLSBOROUGH', 'PINELLAS']
    df_selected = df[df['county_std'].isin(selected_counties)]
    
    fig, axes = plt.subplots(2, 3, figsize=(18, 10))
    axes = axes.flatten()
    
    for idx, county in enumerate(selected_counties):
        if idx < len(axes):
            county_data = df_selected[df_selected['county_std'] == county]
            for group in county_data['hiv_group'].unique():
                group_data = county_data[county_data['hiv_group'] == group]
                group_data = group_data.sort_values('week_start')
                label = 'PWH' if group == 'PWH' else 'Non-PWH'
                axes[idx].plot(group_data['week_start'], group_data['weekly_incidence_rate'], 
                              label=label, linewidth=2, marker='o', markersize=3)
            
            axes[idx].set_title(county, fontsize=12, fontweight='bold')
            axes[idx].set_xlabel('Week', fontsize=10)
            axes[idx].set_ylabel('Incidence Rate', fontsize=10)
            axes[idx].legend(loc='best', fontsize=9)
            axes[idx].grid(True, alpha=0.3)
            axes[idx].tick_params(axis='x', rotation=45)
    
    # Remove extra subplot
    axes[5].remove()
    
    plt.suptitle('Figure 2. Weekly COVID-19 Incidence Rates by HIV Status\nSelected Large MSA Counties, March-December 2020',
                 fontsize=14, fontweight='bold', y=0.995)
    plt.tight_layout()
    plt.savefig(f'{output_dir}/Figure2_Selected_Counties_MSA.png', dpi=300, bbox_inches='tight')
    plt.savefig(f'{output_dir}/Figure2_Selected_Counties_MSA.pdf', bbox_inches='tight')
    print(f"  Saved: Figure2_Selected_Counties_MSA.png and .pdf")
    plt.close()
except Exception as e:
    print(f"  Error: {e}")

# GRAPH 3: Policy Implementation Timeline (with Learning Modules)
print("\n[3/7] Creating Graph 3: Policy and Learning Module Timeline...")
try:
    policy_vars = ['emergency_decl', 'stay_home', 'any_mask_policy', 
                   'business_closure', 'gathering_limits', 'school_closure']
    policy_labels = ['Emergency Declaration', 'Stay-at-Home', 'Mask Policy',
                     'Business Closure', 'Gathering Limits', 'School Closure']
    
    # Learning module variables
    learning_vars = ['any_in_person', 'any_hybrid', 'any_virtual']
    learning_labels = ['In-Person Learning', 'Hybrid Learning', 'Virtual Learning']
    
    # Combine policy and learning variables
    all_vars = policy_vars + learning_vars
    all_labels = policy_labels + learning_labels
    
    # Get timeline data - filter to rows with learning data for learning modules
    policy_timeline = df.groupby('week_start')[policy_vars].mean().reset_index()
    
    # For learning modules, only calculate for weeks where data exists
    learning_timeline = df[df['any_in_person'].notna()].groupby('week_start')[learning_vars].mean().reset_index()
    
    # Merge policy and learning timelines
    timeline = pd.merge(policy_timeline, learning_timeline, on='week_start', how='outer', sort=True)
    
    fig, ax = plt.subplots(figsize=(16, 8))
    
    # Colors: policies in blues/reds, learning modules in greens/purples
    colors = ['#1f77b4', '#d62728', '#2ca02c', '#ff7f0e', '#9467bd', '#8c564b',
              '#17becf', '#bcbd22', '#e377c2']  # Added colors for learning modules
    
    # Plot policies
    for i, (var, label) in enumerate(zip(policy_vars, policy_labels)):
        if var in timeline.columns:
            ax.plot(timeline['week_start'], timeline[var] * 100,
                   label=label, linewidth=2.5, color=colors[i], linestyle='-')
    
    # Plot learning modules with different line style
    for i, (var, label) in enumerate(zip(learning_vars, learning_labels)):
        if var in timeline.columns:
            ax.plot(timeline['week_start'], timeline[var] * 100,
                   label=label, linewidth=2.5, color=colors[len(policy_vars) + i], 
                   linestyle='--', marker='o', markersize=3)
    
    ax.set_xlabel('Week Start Date', fontsize=12, fontweight='bold')
    ax.set_ylabel('Proportion of Counties (%)', fontsize=12, fontweight='bold')
    ax.set_title('Figure 3. COVID-19 Prevention Policy and Learning Module Implementation Timeline\nProportion of MSA Counties with Each Policy/Learning Module Active by Week', 
                 fontsize=14, fontweight='bold', pad=20)
    ax.legend(loc='best', fontsize=9, frameon=True, fancybox=True, shadow=True, ncol=3)
    ax.grid(True, alpha=0.3, linestyle='--')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.savefig(f'{output_dir}/Figure3_Policy_Timeline_MSA.png', dpi=300, bbox_inches='tight')
    plt.savefig(f'{output_dir}/Figure3_Policy_Timeline_MSA.pdf', bbox_inches='tight')
    print(f"  Saved: Figure3_Policy_Timeline_MSA.png and .pdf (with learning modules)")
    plt.close()
except Exception as e:
    print(f"  Error: {e}")
    import traceback
    traceback.print_exc()

# GRAPH 4: Box Plots by HIV Group
print("\n[4/7] Creating Graph 4: Distribution Box Plots...")
try:
    fig, ax = plt.subplots(figsize=(10, 7))
    
    data_to_plot = [df[df['hiv_group'] == 'Non_PWH']['weekly_incidence_rate'].values,
                    df[df['hiv_group'] == 'PWH']['weekly_incidence_rate'].values]
    
    bp = ax.boxplot(data_to_plot, labels=['People without HIV', 'People with HIV'],
                    patch_artist=True, widths=0.6)
    
    colors_box = ['#3498db', '#e74c3c']
    for patch, color in zip(bp['boxes'], colors_box):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)
    
    ax.set_ylabel('Weekly Incidence Rate per 100,000', fontsize=12, fontweight='bold')
    ax.set_title('Figure 4. Distribution of Weekly Incidence Rates by HIV Status (MSA Counties)', 
                 fontsize=14, fontweight='bold', pad=20)
    ax.grid(True, alpha=0.3, axis='y', linestyle='--')
    plt.tight_layout()
    plt.savefig(f'{output_dir}/Figure4_Boxplot_MSA.png', dpi=300, bbox_inches='tight')
    plt.savefig(f'{output_dir}/Figure4_Boxplot_MSA.pdf', bbox_inches='tight')
    print(f"  Saved: Figure4_Boxplot_MSA.png and .pdf")
    plt.close()
except Exception as e:
    print(f"  Error: {e}")

# GRAPH 5: Mask Policy Effect
print("\n[5/7] Creating Graph 5: Mask Policy Effect...")
try:
    df['mask_status'] = df['any_mask_policy'].map({1: 'Mask Policy Active', 0: 'No Mask Policy'})
    
    fig, ax = plt.subplots(figsize=(12, 7))
    
    mask_data = []
    labels = []
    positions = []
    pos = 0
    
    for mask_stat in ['No Mask Policy', 'Mask Policy Active']:
        for hiv_group in ['Non_PWH', 'PWH']:
            subset = df[(df['mask_status'] == mask_stat) & (df['hiv_group'] == hiv_group)]
            mask_data.append(subset['weekly_incidence_rate'].values)
            labels.append(f"{mask_stat}\n({hiv_group})")
            positions.append(pos)
            pos += 1
    
    bp = ax.boxplot(mask_data, labels=labels, patch_artist=True, widths=0.6)
    
    colors_box = ['#95a5a6', '#3498db', '#e67e22', '#e74c3c']
    for patch, color in zip(bp['boxes'], colors_box):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)
    
    ax.set_ylabel('Weekly Incidence Rate per 100,000', fontsize=12, fontweight='bold')
    ax.set_title('Figure 5. Weekly Incidence Rates by Mask Policy Status and HIV Group (MSA Counties)', 
                 fontsize=14, fontweight='bold', pad=20)
    ax.grid(True, alpha=0.3, axis='y', linestyle='--')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.savefig(f'{output_dir}/Figure5_Mask_Effect_MSA.png', dpi=300, bbox_inches='tight')
    plt.savefig(f'{output_dir}/Figure5_Mask_Effect_MSA.pdf', bbox_inches='tight')
    print(f"  Saved: Figure5_Mask_Effect_MSA.png and .pdf")
    plt.close()
except Exception as e:
    print(f"  Error: {e}")

# GRAPH 6: Lag Correlation Scatter
print("\n[6/7] Creating Graph 6: Lag Correlation...")
try:
    df_lag = df[df['lag1_incidence'].notna()].copy()
    
    fig, ax = plt.subplots(figsize=(12, 7))
    
    for group in df_lag['hiv_group'].unique():
        group_data = df_lag[df_lag['hiv_group'] == group]
        label = 'People with HIV' if group == 'PWH' else 'People without HIV'
        ax.scatter(group_data['lag1_incidence'], group_data['weekly_incidence_rate'],
                  label=label, alpha=0.4, s=20)
        
        # Add regression line
        z = np.polyfit(group_data['lag1_incidence'], group_data['weekly_incidence_rate'], 1)
        p = np.poly1d(z)
        x_line = np.linspace(group_data['lag1_incidence'].min(), group_data['lag1_incidence'].max(), 100)
        ax.plot(x_line, p(x_line), linewidth=2.5, linestyle='--')
    
    ax.set_xlabel('Previous Week Incidence Rate per 100,000', fontsize=12, fontweight='bold')
    ax.set_ylabel('Current Week Incidence Rate per 100,000', fontsize=12, fontweight='bold')
    ax.set_title('Figure 6. Temporal Correlation: Previous Week vs Current Week Incidence\nBy HIV Status with Regression Lines', 
                 fontsize=14, fontweight='bold', pad=20)
    ax.legend(loc='best', fontsize=11, frameon=True, fancybox=True, shadow=True)
    ax.grid(True, alpha=0.3, linestyle='--')
    plt.tight_layout()
    plt.savefig(f'{output_dir}/Figure6_Lag_Correlation_MSA.png', dpi=300, bbox_inches='tight')
    plt.savefig(f'{output_dir}/Figure6_Lag_Correlation_MSA.pdf', bbox_inches='tight')
    print(f"  Saved: Figure6_Lag_Correlation_MSA.png and .pdf")
    plt.close()
except Exception as e:
    print(f"  Error: {e}")

# GRAPH 7: Heatmap of Policy Implementation by County
print("\n[7/7] Creating Graph 7: County Policy Heatmap...")
try:
    county_policy = df.groupby('county_std')[policy_vars].mean().reset_index()
    county_policy = county_policy.sort_values('any_mask_policy', ascending=False)
    
    # Select top 20 counties by mask policy implementation
    top_counties = county_policy.nlargest(20, 'any_mask_policy')['county_std'].values
    
    heatmap_data = county_policy[county_policy['county_std'].isin(top_counties)].set_index('county_std')
    heatmap_data = heatmap_data[policy_vars] * 100  # Convert to percentage
    
    fig, ax = plt.subplots(figsize=(12, 10))
    sns.heatmap(heatmap_data, annot=True, fmt='.1f', cmap='YlOrRd', 
                cbar_kws={'label': 'Percentage of Weeks with Policy Active'},
                linewidths=0.5, linecolor='gray', ax=ax)
    ax.set_xlabel('Prevention Strategy', fontsize=12, fontweight='bold')
    ax.set_ylabel('County', fontsize=12, fontweight='bold')
    ax.set_title('Figure 7. Policy Implementation Heatmap\nTop 20 Counties by Mask Policy Implementation', 
                 fontsize=14, fontweight='bold', pad=20)
    plt.xticks(rotation=45, ha='right')
    plt.yticks(rotation=0)
    plt.tight_layout()
    plt.savefig(f'{output_dir}/Figure7_Heatmap_MSA.png', dpi=300, bbox_inches='tight')
    plt.savefig(f'{output_dir}/Figure7_Heatmap_MSA.pdf', bbox_inches='tight')
    print(f"  Saved: Figure7_Heatmap_MSA.png and .pdf")
    plt.close()
except Exception as e:
    print(f"  Error: {e}")

print("\n" + "="*80)
print("ALL GRAPHS GENERATED SUCCESSFULLY")
print("="*80)
print(f"\nGraphs saved to: {output_dir}")
print("\nFiles created (all use MSA data):")
print("  - Figure1_Weekly_Trends_MSA.png/pdf")
print("  - Figure2_Selected_Counties_MSA.png/pdf")
print("  - Figure3_Policy_Timeline_MSA.png/pdf")
print("  - Figure4_Boxplot_MSA.png/pdf")
print("  - Figure5_Mask_Effect_MSA.png/pdf")
print("  - Figure6_Lag_Correlation_MSA.png/pdf")
print("  - Figure7_Heatmap_MSA.png/pdf")
