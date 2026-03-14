import fastf1
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

fastf1.Cache.enable_cache('cache')

# Load 2024 Bahrain GP Race
session = fastf1.get_session(2024, 'Bahrain', 'R')
session.load()

# Get all laps, drop in-laps and out-laps (distorted by pit stop / warm-up)
laps = session.laps.copy()
laps = laps.dropna(subset=['LapTime', 'TyreLife', 'Compound'])
laps = laps[laps['PitOutTime'].isna()]   # remove out-laps
laps = laps[laps['PitInTime'].isna()]    # remove in-laps

# Convert lap time to seconds for plotting
laps['LapTimeSeconds'] = laps['LapTime'].dt.total_seconds()

# Filter to reasonable lap times (removes safety car laps, VSC, etc.)
laps = laps[laps['LapTimeSeconds'] < 110]

# Pick two drivers to compare
drivers = ['LEC', 'VER']
colours = {'LEC': 'red', 'VER': 'blue'}

fig, ax = plt.subplots(figsize=(14, 6))

for driver in drivers:
    driver_laps = laps[laps['Driver'] == driver]
    
    for compound in driver_laps['Compound'].unique():
        stint = driver_laps[driver_laps['Compound'] == compound].copy()
        stint = stint.sort_values('TyreLife')
        
        # Plot raw lap times
        ax.scatter(stint['TyreLife'], stint['LapTimeSeconds'],
                   color=colours[driver], alpha=0.4, s=20)
        
        # Fit a linear degradation trend
        if len(stint) > 3:
            z = np.polyfit(stint['TyreLife'], stint['LapTimeSeconds'], 1)
            p = np.poly1d(z)
            x_line = np.linspace(stint['TyreLife'].min(), stint['TyreLife'].max(), 100)
            ax.plot(x_line, p(x_line), color=colours[driver], linewidth=2,
                    label=f"{driver} — {compound} ({z[0]:+.3f}s/lap)")

ax.set_xlabel('Tyre Life (laps)')
ax.set_ylabel('Lap Time (seconds)')
ax.set_title('2024 Bahrain GP — Tyre Degradation: LEC vs VER')
ax.legend()
ax.invert_yaxis()  # faster = lower number = top of chart
plt.tight_layout()
plt.savefig('tyre_deg_bahrain_2024.png')
plt.show()
