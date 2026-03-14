import fastf1
import matplotlib.pyplot as plt

# Enable cache so you don't re-download data every run
fastf1.Cache.enable_cache('cache')

# Load 2024 Bahrain GP Qualifying
session = fastf1.get_session(2024, 'Bahrain', 'Q')
session.load()

# List all drivers
print(session.results[['DriverNumber', 'Abbreviation', 'FullName', 'Position']])

# Pick Leclerc's fastest lap
lec = session.laps.pick_driver('LEC').pick_fastest()

# Get telemetry
tel = lec.get_telemetry()

# Plot speed trace
plt.figure(figsize=(12, 4))
plt.plot(tel['Distance'], tel['Speed'], color='red')
plt.xlabel('Distance (m)')
plt.ylabel('Speed (km/h)')
plt.title("Leclerc — Fastest Lap — 2024 Bahrain Qualifying")
plt.tight_layout()
plt.savefig('leclerc_bahrain_q.png')
plt.show()

print("Done — lap time:", lec['LapTime'])
