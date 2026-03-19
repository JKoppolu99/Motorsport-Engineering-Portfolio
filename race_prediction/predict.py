"""
predict.py
----------
Main entry point for the FP race prediction tool.

Usage:
    python predict.py

Edit YEAR and CIRCUIT below to change the target weekend.
After the race, set RUN_VERIFICATION = True to close the loop.
"""

import fastf1
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from modules import long_run, deg_model, one_lap, verification

# ── Configuration ─────────────────────────────────────────────
YEAR        = 2024
CIRCUIT     = 'Bahrain'

# Set True after the race to run post-race V&V
RUN_VERIFICATION = True

# ── Setup ──────────────────────────────────────────────────────
fastf1.Cache.enable_cache(
    os.path.join(os.path.dirname(__file__), '..', '01_fastf1_analysis', 'cache')
)

OUTPUT_DIR = os.path.join(
    os.path.dirname(__file__),
    'outputs',
    f'{CIRCUIT.lower().replace(" ", "_")}_{YEAR}'
)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ── Step 1: Long run pace ──────────────────────────────────────
pace_summary, long_run_laps = long_run.run(
    year=YEAR, circuit=CIRCUIT, output_dir=OUTPUT_DIR
)

# ── Step 2: Degradation rates ──────────────────────────────────
deg_df = deg_model.run(
    laps=long_run_laps, year=YEAR, circuit=CIRCUIT, output_dir=OUTPUT_DIR
)

# ── Step 3: One-lap pace ranking ───────────────────────────────
quali_ranking = one_lap.run(
    year=YEAR, circuit=CIRCUIT, output_dir=OUTPUT_DIR
)

# ── Step 4: Print prediction summary ──────────────────────────
print("\n" + "="*60)
print(f"RACE PREDICTION SUMMARY — {YEAR} {CIRCUIT}")
print("="*60)
print("\nPredicted race pace order (top 10, corrected):")
print(pace_summary.head(10)[['Driver', 'Compound', 'MedianPace',
                               'DegRate', 'Laps']].to_string(index=False))

print("\nPredicted qualifying order:")
print(quali_ranking.head(10)[['Driver', 'GapToP1', 'Session']].to_string())

print(f"\nOutputs saved to: {OUTPUT_DIR}")
print("\nNOTE: This is a pace-based prediction only.")
print("      Strategy, safety cars, and driver errors are not modelled.")
print("      Run with RUN_VERIFICATION=True after the race to close the loop.")

# ── Step 5: Post-race V&V (run after race) ─────────────────────
if RUN_VERIFICATION:
    actual = verification.load_race_result(year=YEAR, circuit=CIRCUIT)
    comparison = verification.compare(
        predicted_ranking=quali_ranking,
        actual_result=actual,
        output_dir=OUTPUT_DIR,
        year=YEAR,
        circuit=CIRCUIT
    )
