import numpy as np
import matplotlib.pyplot as plt

# ── Car Parameters ────────────────────────────────────────────
m        = 800      # kg   — car + driver
P_max    = 750e3    # W    — peak power (ICE + ERS combined)
a_brake  = 40       # m/s² — peak longitudinal deceleration (~4g)
a_lat    = 25       # m/s² — peak lateral acceleration (~2.5g)
Cd       = 1.0      # drag coefficient × frontal area (m²)
rho      = 1.2      # kg/m³ — air density

# ── Track Definition ──────────────────────────────────────────
# Each row: [corner radius (m), straight length after (m), corner angle (deg)]
# Loosely Bahrain-inspired
corners = np.array([
    [150,  500,  90],   # T1
    [ 60,  200, 180],   # T2 hairpin
    [100,  150,  90],   # T3
    [ 80,  100,  90],   # T4
    [200,  400,  60],   # T5
    [ 70,   80,  90],   # T6
    [120,  150,  90],   # T7
    [ 50,  100, 180],   # T8 hairpin
    [180,  200,  60],   # T9
    [100, 1000,  90],   # T10 — main straight
])

n_corners = len(corners)

# ── Minimum Corner Speeds ─────────────────────────────────────
# v = sqrt(a_lat * R)
v_corner = np.sqrt(a_lat * corners[:, 0])

print("Minimum corner speeds:")
print(f"  {'Corner':<8} {'Radius(m)':<12} {'Speed(km/h)'}")
for i, (r, _, _) in enumerate(corners):
    print(f"  T{i+1:<7} {r:<12.0f} {v_corner[i]*3.6:.1f}")

# ── Simulate Each Straight ────────────────────────────────────
ds       = 1        # distance step (m)
lap_time = 0
lap_dist = 0
v_all    = []
d_all    = []

for i in range(n_corners):
    v_in  = v_corner[i]
    L     = corners[i, 1]
    next_i = (i + 1) % n_corners
    v_out = v_corner[next_i]

    d_seg = np.arange(0, L + ds, ds)
    ns    = len(d_seg)

    # Forward pass — power and drag limited
    v_fwd    = np.zeros(ns)
    v_fwd[0] = v_in
    for j in range(1, ns):
        F_drive  = P_max / max(v_fwd[j-1], 1)
        F_drag   = 0.5 * rho * Cd * v_fwd[j-1]**2
        a_net    = max((F_drive - F_drag) / m, 0)
        v_fwd[j] = np.sqrt(v_fwd[j-1]**2 + 2 * a_net * ds)

    # Backward pass — braking limited
    v_bwd       = np.zeros(ns)
    v_bwd[-1]   = v_out
    for j in range(ns - 2, -1, -1):
        v_bwd[j] = np.sqrt(v_bwd[j+1]**2 + 2 * a_brake * ds)

    # Combined — take minimum at each point
    v_seg = np.minimum(v_fwd, v_bwd)

    # Straight time
    v_avg      = (v_seg[:-1] + v_seg[1:]) / 2
    t_straight = np.sum(ds / v_avg)

    # Corner time — arc length / corner speed
    arc      = corners[i, 0] * np.deg2rad(corners[i, 2])
    t_corner = arc / v_in

    lap_time += t_straight + t_corner

    # Store for plot
    d_all.extend(d_seg + lap_dist)
    v_all.extend(v_seg)
    lap_dist += L + arc

# ── Results ───────────────────────────────────────────────────
print(f"\n── Results ──────────────────────────")
print(f"Lap time:       {lap_time:.3f} s  ({lap_time/60:.2f} min)")
print(f"Circuit length: {lap_dist:.0f} m  ({lap_dist/1000:.3f} km)")
print(f"Average speed:  {(lap_dist/lap_time)*3.6:.1f} km/h")

# ── Plot ──────────────────────────────────────────────────────
plt.figure(figsize=(14, 4))
plt.plot(d_all, np.array(v_all) * 3.6, 'b-', linewidth=1.5)
plt.xlabel('Distance (m)')
plt.ylabel('Speed (km/h)')
plt.title('Point-Mass Lap Sim — Speed Trace (Step 1)')
plt.grid(True)
plt.tight_layout()
plt.savefig('step1_speed_trace.png')
plt.show()
