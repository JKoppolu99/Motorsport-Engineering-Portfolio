"""
deg_model.py
------------
Tyre degradation model — linear regression of lap time vs tyre age.
Flags stints with insufficient data for reliable estimates.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


MIN_LAPS_FOR_REGRESSION = 4   # below this, deg rate is flagged as unreliable


def calculate_deg_rates(laps: pd.DataFrame) -> pd.DataFrame:
    """
    Fit linear regression per driver per compound.
    Returns deg rate (s/lap), intercept, R², and a reliability flag.
    """
    results = []

    for (driver, compound), group in laps.groupby(['Driver', 'Compound']):
        group = group.sort_values('TyreLife')
        x = group['TyreLife'].values
        y = group['LapTimeFuelCorrected'].values
        n = len(x)

        if n < 2:
            continue

        coeffs = np.polyfit(x, y, 1)
        deg_rate   = coeffs[0]   # s/lap
        intercept  = coeffs[1]

        # R² — how well does a linear model fit?
        y_pred = np.polyval(coeffs, x)
        ss_res = np.sum((y - y_pred) ** 2)
        ss_tot = np.sum((y - y.mean()) ** 2)
        r2 = 1 - ss_res / ss_tot if ss_tot > 0 else 0

        reliable = n >= MIN_LAPS_FOR_REGRESSION

        results.append({
            'Driver':     driver,
            'Compound':   compound,
            'DegRate':    deg_rate,
            'Intercept':  intercept,
            'R2':         r2,
            'Laps':       n,
            'Reliable':   reliable,
        })

    df = pd.DataFrame(results).sort_values('DegRate')
    return df


def plot_deg_rates(deg_df: pd.DataFrame, year: int, circuit: str,
                   output_path: str = None):
    """Bar chart of degradation rates per driver, coloured by compound."""
    compound_colours = {
        'SOFT':   '#E8002D',
        'MEDIUM': '#FFF200',
        'HARD':   '#FFFFFF',
        'INTER':  '#39B54A',
        'WET':    '#0067FF',
    }

    fig, ax = plt.subplots(figsize=(14, 6))

    reliable = deg_df[deg_df['Reliable']]
    unreliable = deg_df[~deg_df['Reliable']]

    for _, row in reliable.iterrows():
        colour = compound_colours.get(row['Compound'], 'grey')
        ax.bar(f"{row['Driver']}\n{row['Compound']}",
               row['DegRate'] * 1000,   # convert to ms/lap
               color=colour,
               edgecolor='black', linewidth=0.5,
               label=row['Compound'])

    for _, row in unreliable.iterrows():
        colour = compound_colours.get(row['Compound'], 'grey')
        ax.bar(f"{row['Driver']}\n{row['Compound']}",
               row['DegRate'] * 1000,
               color=colour, alpha=0.3,
               edgecolor='black', linewidth=0.5, linestyle='--',
               label=f"{row['Compound']} (low data)")

    ax.axhline(0, color='white', linewidth=0.5)
    ax.set_ylabel('Degradation Rate (ms/lap)\nPositive = getting slower')
    ax.set_title(f'{year} {circuit} FP2 — Tyre Degradation Rates')
    ax.tick_params(axis='x', labelsize=7)

    # Deduplicate legend
    handles, labels = ax.get_legend_handles_labels()
    by_label = dict(zip(labels, handles))
    ax.legend(by_label.values(), by_label.keys())

    plt.tight_layout()

    if output_path:
        plt.savefig(output_path)
        print(f"Saved: {output_path}")
    plt.show()


def run(laps: pd.DataFrame, year: int, circuit: str,
        output_dir: str = None) -> pd.DataFrame:
    """Full degradation model pipeline."""
    print(f"\n── Degradation Model: {year} {circuit} ──────────────────────")

    deg_df = calculate_deg_rates(laps)

    print("\nDegradation rates (s/lap):")
    print(deg_df[['Driver', 'Compound', 'DegRate', 'Laps', 'Reliable', 'R2']]
          .to_string(index=False))

    unreliable_count = (~deg_df['Reliable']).sum()
    if unreliable_count > 0:
        print(f"\n  ⚠ {unreliable_count} stints flagged as unreliable "
              f"(fewer than {MIN_LAPS_FOR_REGRESSION} laps)")

    if output_dir:
        import os
        os.makedirs(output_dir, exist_ok=True)
        plot_deg_rates(deg_df, year, circuit,
                       output_path=f"{output_dir}/deg_rates.png")
        deg_df.to_csv(f"{output_dir}/deg_rates.csv", index=False)

    return deg_df
