"""
long_run.py
-----------
Extract and clean FP2 long run pace data.

Corrections applied:
  1. Remove out-laps, in-laps, SC/VSC/red flag laps
  2. Track evolution correction — removes grip build-up over the session
  3. Fuel load correction — accounts for different fuel masses across stints
"""

import fastf1
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


# ── Constants ─────────────────────────────────────────────────
FUEL_EFFECT_PER_KG = 0.03   # s/kg — standard F1 approximation
RACE_FUEL_LOAD_KG  = 110    # kg — approximate full fuel load
MIN_STINT_LENGTH   = 5      # laps — minimum to be considered a long run


def load_fp2(year: int, circuit: str) -> pd.DataFrame:
    """Load FP2 session and return cleaned lap dataframe."""
    session = fastf1.get_session(year, circuit, 'FP2')
    session.load(telemetry=False, weather=False)

    laps = session.laps.copy()

    # Keep only columns we need
    cols = ['Driver', 'LapTime', 'LapNumber', 'Compound', 'TyreLife',
            'PitOutTime', 'PitInTime', 'TrackStatus', 'Time']
    laps = laps[cols].copy()

    # Convert lap time to seconds
    laps['LapTimeSeconds'] = laps['LapTime'].dt.total_seconds()

    # Drop rows with no lap time
    laps = laps.dropna(subset=['LapTimeSeconds'])

    # Remove out-laps and in-laps
    laps = laps[laps['PitOutTime'].isna()]
    laps = laps[laps['PitInTime'].isna()]

    # Remove laps under yellow / safety car / red flag
    # TrackStatus '1' = green, anything else is a flag condition
    laps = laps[laps['TrackStatus'] == '1']

    # Remove obviously slow laps (>115s covers almost any F1 circuit)
    laps = laps[laps['LapTimeSeconds'] < 115]
    laps = laps[laps['LapTimeSeconds'] > 70]

    # Lap time in seconds since session start — used for track evolution fit
    laps['SessionTime_s'] = laps['Time'].dt.total_seconds()

    return laps.reset_index(drop=True)


def apply_track_evolution_correction(laps: pd.DataFrame) -> pd.DataFrame:
    """
    Fit a linear trend of lap time vs session time across all drivers.
    Subtract that trend from each lap to remove grip build-up effect.
    """
    laps = laps.copy()

    # Fit linear trend: lap_time = a * session_time + b
    x = laps['SessionTime_s'].values
    y = laps['LapTimeSeconds'].values
    coeffs = np.polyfit(x, y, 1)

    # Evolution correction: how much faster was this lap vs session start?
    laps['EvolutionCorrection'] = coeffs[0] * (x - x.min())
    laps['LapTimeCorrected'] = laps['LapTimeSeconds'] - laps['EvolutionCorrection']

    print(f"Track evolution: {coeffs[0]*1000:.1f} ms per second of session time "
          f"({coeffs[0]*3600:.2f} s/hour)")

    return laps


def apply_fuel_correction(laps: pd.DataFrame) -> pd.DataFrame:
    """
    Estimate fuel load at each lap and apply a time correction.
    Assumes teams start a long run on a known fuel load.
    Correction is relative — removes within-stint fuel effect.
    """
    laps = laps.copy()

    # Assign stint numbers per driver
    laps['Stint'] = (laps.groupby('Driver')['TyreLife']
                     .transform(lambda x: (x.diff() < 0).cumsum() + 1))

    # Fuel correction: each lap of tyre life burns ~1.5kg
    # Effect: 1.5kg * 0.03s/kg = 0.045s per lap of fuel burn
    FUEL_BURN_PER_LAP = 1.5   # kg
    laps['FuelCorrection'] = laps['TyreLife'] * FUEL_BURN_PER_LAP * FUEL_EFFECT_PER_KG
    laps['LapTimeFuelCorrected'] = laps['LapTimeCorrected'] - laps['FuelCorrection']

    return laps


def extract_long_runs(laps: pd.DataFrame) -> pd.DataFrame:
    """Keep only stints with at least MIN_STINT_LENGTH laps."""
    laps = laps.copy()

    # Count laps per driver per stint
    stint_lengths = laps.groupby(['Driver', 'Stint'])['LapNumber'].count()
    long_stints = stint_lengths[stint_lengths >= MIN_STINT_LENGTH].reset_index()
    long_stints.columns = ['Driver', 'Stint', 'StintLength']

    laps = laps.merge(long_stints[['Driver', 'Stint']], on=['Driver', 'Stint'])

    return laps


def summarise_pace(laps: pd.DataFrame) -> pd.DataFrame:
    """Return median corrected race pace per driver."""
    summary = (laps.groupby(['Driver', 'Compound'])
               .agg(
                   MedianPace=('LapTimeFuelCorrected', 'median'),
                   Laps=('LapTimeFuelCorrected', 'count'),
                   DegRate=('LapTimeFuelCorrected', lambda x:
                             np.polyfit(range(len(x)), x, 1)[0])
               )
               .reset_index()
               .sort_values('MedianPace'))
    return summary


def plot_long_runs(laps: pd.DataFrame, year: int, circuit: str,
                   output_path: str = None):
    """Plot corrected long run pace per driver."""
    fig, ax = plt.subplots(figsize=(14, 6))

    drivers = laps['Driver'].unique()
    colours = plt.cm.tab20(np.linspace(0, 1, len(drivers)))

    for driver, colour in zip(drivers, colours):
        d = laps[laps['Driver'] == driver].sort_values('TyreLife')
        ax.scatter(d['TyreLife'], d['LapTimeFuelCorrected'],
                   color=colour, alpha=0.5, s=25, label=driver)

    ax.set_xlabel('Tyre Life (laps)')
    ax.set_ylabel('Corrected Lap Time (s)')
    ax.set_title(f'{year} {circuit} FP2 — Long Run Pace (fuel + evolution corrected)')
    ax.legend(bbox_to_anchor=(1.01, 1), loc='upper left', fontsize=8)
    ax.invert_yaxis()
    plt.tight_layout()

    if output_path:
        plt.savefig(output_path)
        print(f"Saved: {output_path}")
    plt.show()


def run(year: int, circuit: str, output_dir: str = None):
    """Full long run extraction pipeline. Returns summary and cleaned laps."""
    print(f"\n── Long Run Extraction: {year} {circuit} FP2 ──────────────")

    laps = load_fp2(year, circuit)
    print(f"Clean laps loaded: {len(laps)}")

    laps = apply_track_evolution_correction(laps)
    laps = apply_fuel_correction(laps)
    laps = extract_long_runs(laps)
    print(f"Long run laps: {len(laps)} across {laps['Driver'].nunique()} drivers")

    summary = summarise_pace(laps)
    print("\nRace pace summary (corrected):")
    print(summary.to_string(index=False))

    if output_dir:
        import os
        os.makedirs(output_dir, exist_ok=True)
        plot_long_runs(laps, year, circuit,
                       output_path=f"{output_dir}/long_run.png")
        summary.to_csv(f"{output_dir}/long_run_summary.csv", index=False)

    return summary, laps
