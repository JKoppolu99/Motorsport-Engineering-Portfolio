"""
one_lap.py
----------
Extract one-lap pace ranking from FP1 and FP3.
Track-evolution corrected so FP1 and FP3 laps are comparable.
Used to approximate qualifying pace order.
"""

import fastf1
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


def load_session_fastest(year: int, circuit: str,
                          session_name: str) -> pd.DataFrame:
    """Load a session and return the fastest lap per driver."""
    session = fastf1.get_session(year, circuit, session_name)
    session.load(telemetry=False, weather=False)

    laps = session.laps.copy()
    laps['LapTimeSeconds'] = laps['LapTime'].dt.total_seconds()
    laps = laps.dropna(subset=['LapTimeSeconds'])

    # Remove laps under yellow / SC
    laps = laps[laps['TrackStatus'] == '1']
    laps = laps[laps['LapTimeSeconds'] < 115]

    # Session time in seconds — for evolution correction
    laps['SessionTime_s'] = laps['Time'].dt.total_seconds()

    # Fastest lap per driver
    fastest = laps.loc[laps.groupby('Driver')['LapTimeSeconds'].idxmin()].copy()
    fastest['Session'] = session_name

    return fastest[['Driver', 'LapTimeSeconds', 'SessionTime_s',
                     'Compound', 'Session']]


def evolution_correct(df: pd.DataFrame) -> pd.DataFrame:
    """Apply linear track evolution correction within each session."""
    df = df.copy()
    x = df['SessionTime_s'].values
    y = df['LapTimeSeconds'].values

    if len(x) < 3:
        df['LapTimeCorrected'] = y
        return df

    coeffs = np.polyfit(x, y, 1)
    df['LapTimeCorrected'] = y - coeffs[0] * (x - x.min())
    return df


def run(year: int, circuit: str, output_dir: str = None) -> pd.DataFrame:
    """Load FP1 and FP3, correct for evolution, return combined ranking."""
    print(f"\n── One-Lap Pace: {year} {circuit} ───────────────────────────")

    fp1 = load_session_fastest(year, circuit, 'FP1')
    fp3 = load_session_fastest(year, circuit, 'FP3')

    fp1 = evolution_correct(fp1)
    fp3 = evolution_correct(fp3)

    combined = pd.concat([fp1, fp3])

    # Best corrected lap across FP1 and FP3 per driver
    ranking = (combined.loc[combined.groupby('Driver')['LapTimeCorrected'].idxmin()]
               .sort_values('LapTimeCorrected')
               .reset_index(drop=True))

    ranking['GapToP1'] = ranking['LapTimeCorrected'] - ranking['LapTimeCorrected'].iloc[0]
    ranking.index += 1   # 1-indexed position

    print("\nPredicted qualifying order (one-lap pace from FP1/FP3):")
    print(ranking[['Driver', 'LapTimeCorrected', 'GapToP1', 'Session', 'Compound']]
          .to_string())

    if output_dir:
        import os
        os.makedirs(output_dir, exist_ok=True)

        fig, ax = plt.subplots(figsize=(12, 6))
        colours = ['#E8002D' if s == 'FP3' else '#888888'
                   for s in ranking['Session']]
        ax.barh(ranking['Driver'][::-1], ranking['GapToP1'][::-1] * 1000,
                color=colours[::-1], edgecolor='black', linewidth=0.5)
        ax.set_xlabel('Gap to P1 (ms)')
        ax.set_title(f'{year} {circuit} — Predicted Qualifying Order (FP pace)')
        ax.axvline(0, color='white', linewidth=0.5)

        from matplotlib.patches import Patch
        legend = [Patch(color='#E8002D', label='FP3'),
                  Patch(color='#888888', label='FP1')]
        ax.legend(handles=legend)

        plt.tight_layout()
        path = f"{output_dir}/predicted_quali_order.png"
        plt.savefig(path)
        print(f"Saved: {path}")
        plt.show()

        ranking.to_csv(f"{output_dir}/one_lap_ranking.csv", index=False)

    return ranking
