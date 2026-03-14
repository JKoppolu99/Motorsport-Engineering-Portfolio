import fastf1
import fastf1.plotting
import matplotlib.pyplot as plt
import numpy as np

fastf1.Cache.enable_cache('cache')

# Load 2024 Bahrain GP Qualifying
session = fastf1.get_session(2024, 'Bahrain', 'Q')
session.load()

# Pick fastest laps for two drivers
lec = session.laps.pick_driver('LEC').pick_fastest()
ver = session.laps.pick_driver('VER').pick_fastest()

# Get telemetry and add distance reference
tel_lec = lec.get_telemetry().add_distance()
tel_ver = ver.get_telemetry().add_distance()

print(f"Leclerc lap time:    {lec['LapTime']}")
print(f"Verstappen lap time: {ver['LapTime']}")

# --- Plot ---
fig, axes = plt.subplots(3, 1, figsize=(14, 10), sharex=True)
fig.suptitle('2024 Bahrain GP Qualifying — LEC vs VER', fontsize=14)

# Speed
axes[0].plot(tel_lec['Distance'], tel_lec['Speed'], color='red',   label='Leclerc')
axes[0].plot(tel_ver['Distance'], tel_ver['Speed'], color='blue',  label='Verstappen', alpha=0.7)
axes[0].set_ylabel('Speed (km/h)')
axes[0].legend()

# Throttle
axes[1].plot(tel_lec['Distance'], tel_lec['Throttle'], color='red',  label='Leclerc')
axes[1].plot(tel_ver['Distance'], tel_ver['Throttle'], color='blue', label='Verstappen', alpha=0.7)
axes[1].set_ylabel('Throttle (%)')

# Brake
axes[2].plot(tel_lec['Distance'], tel_lec['Brake'].astype(int) * 100, color='red',  label='Leclerc')
axes[2].plot(tel_ver['Distance'], tel_ver['Brake'].astype(int) * 100, color='blue', label='Verstappen', alpha=0.7)
axes[2].set_ylabel('Brake (on/off)')
axes[2].set_xlabel('Distance (m)')

plt.tight_layout()
plt.savefig('lec_vs_ver_bahrain_q.png')
plt.show()
