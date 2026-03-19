"""
verification.py
---------------
Post-race V&V — compare predicted finishing order against actual result.
Run this after the race. Explain aberrations.
"""

import fastf1
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


def load_race_result(year: int, circuit: str) -> pd.DataFrame:
    """Load actual race finishing order."""
    session = fastf1.get_session(year, circuit, 'R')
    session.load(telemetry=False, weather=False)

    results = session.results[['Abbreviation', 'Position', 'Status',
                                'GridPosition', 'Points']].copy()
    results.columns = ['Driver', 'ActualPosition', 'Status',
                        'GridPosition', 'Points']
    results['ActualPosition'] = pd.to_numeric(results['ActualPosition'],
                                               errors='coerce')
    return results.sort_values('ActualPosition').reset_index(drop=True)


def compare(predicted_ranking: pd.DataFrame,
            actual_result: pd.DataFrame,
            output_dir: str = None,
            year: int = None,
            circuit: str = None) -> pd.DataFrame:
    """
    Merge predicted vs actual, compute position error.
    Returns comparison dataframe.
    """
    pred = predicted_ranking[['Driver']].copy().reset_index()
    pred.columns = ['PredictedPosition', 'Driver']
    pred['PredictedPosition'] = pred['PredictedPosition']

    actual = actual_result[['Driver', 'ActualPosition', 'Status']].copy()

    comparison = pred.merge(actual, on='Driver', how='outer')
    comparison['PositionError'] = (comparison['ActualPosition']
                                   - comparison['PredictedPosition'])
    comparison = comparison.sort_values('ActualPosition')

    print(f"\n── Post-Race V&V: {year} {circuit} ────────────────────────")
    print(comparison[['Driver', 'PredictedPosition',
                       'ActualPosition', 'PositionError', 'Status']]
          .to_string(index=False))

    # Summary metric
    valid = comparison.dropna(subset=['PredictedPosition', 'ActualPosition'])
    mae = valid['PositionError'].abs().mean()
    print(f"\nMean absolute position error: {mae:.1f} places")

    dnfs = comparison[comparison['Status'] != 'Finished']['Driver'].tolist()
    if dnfs:
        print(f"DNFs / retirements: {', '.join(dnfs)}"
              " — excluded from error metric")

    if output_dir:
        import os
        os.makedirs(output_dir, exist_ok=True)

        fig, ax = plt.subplots(figsize=(12, 6))
        valid_plot = valid.dropna(subset=['PositionError'])
        colours = ['green' if e <= 2 else 'orange' if e <= 5 else 'red'
                   for e in valid_plot['PositionError'].abs()]
        ax.barh(valid_plot['Driver'][::-1],
                valid_plot['PositionError'][::-1],
                color=colours[::-1], edgecolor='black', linewidth=0.5)
        ax.axvline(0, color='white', linewidth=1)
        ax.set_xlabel('Position Error (Actual − Predicted)\nNegative = finished better than predicted')
        ax.set_title(f'{year} {circuit} — Prediction V&V')
        plt.tight_layout()

        path = f"{output_dir}/vv_position_error.png"
        plt.savefig(path)
        print(f"Saved: {path}")
        plt.show()

        comparison.to_csv(f"{output_dir}/vv_comparison.csv", index=False)

    return comparison
