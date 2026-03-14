# Milestone 3 — Tyre Degradation Analysis
## 2024 Bahrain GP — LEC vs VER

---

## Degradation Rates (linear fit)

| Driver | Compound | Deg Rate |
|--------|----------|----------|
| LEC    | Soft     | +0.043 s/lap |
| LEC    | Hard     | +0.029 s/lap |
| VER    | Soft     | +0.039 s/lap |
| VER    | Hard     | +0.061 s/lap |

---

## Key Findings

### 1. Hard compound — significant divergence
Verstappen degraded the Hard tyre at +0.061s/lap versus Leclerc's +0.029s/lap — more than double the rate. Over a 20-lap Hard stint this compounds to approximately 0.6s of lap time loss relative to Leclerc, assuming a similar starting pace. This is the primary differentiator between the two drivers on race pace.

### 2. Soft compound — near-identical behaviour
On the Soft compound both drivers are within 0.004s/lap of each other (LEC +0.043, VER +0.039). The difference is negligible and within the noise of traffic, fuel load variation, and track temperature fluctuation during those stints.

### 3. The divergence is compound-specific
The fact that the gap appears on the Hard but not the Soft suggests the issue is not a general tyre management skill difference — it is specific to how each car or driver loads the Hard compound. Hard tyres are more sensitive to mechanical balance and require a precise operating window; if the car is slightly outside that window (e.g. running too much slip, too aggressive on corner entry), the harder rubber does not recover as readily as a Soft would.

---

## Possible Engineering Explanations

**Car setup / mechanical balance**
If the Red Bull RB20 was running a slightly aggressive front or rear balance, the Hard tyre would be worked harder through slow corners. The Ferrari SF-24 may have been better balanced for this compound at this circuit, producing lower slip angles and therefore lower thermal degradation.

**Driver technique**
Verstappen is known for high-entry-speed, rotation-on-trail-braking technique. This can be harder on rear tyre shoulders under braking and turn-in. Leclerc's technique tends toward later, smoother rotation which may produce less tyre scrub on a hard compound.

**Fuel load effect**
Degradation rates early in a stint are influenced by fuel load. If the stints were not aligned in race lap number, fuel load differences could introduce bias into the linear fit. This analysis does not correct for fuel load — a more rigorous model would do so.

---

## Strategic Implications

A race strategist seeing Verstappen's Hard degradation at +0.061s/lap would:

- **Shorten the Hard stint** — the tyre is losing time faster than the alternative, so there is limited benefit in extending it. Pitting earlier to switch to a fresher compound recovers more time than staying out.
- **Consider tyre offset strategy** — if the Ferrari can run longer on Hards without pace loss, Ferrari has the option to run long and undercut on a later stop, or simply build a gap while Red Bull is forced to manage.
- **Flag a setup issue for the next event** — a 2x degradation rate difference on one compound at one circuit is a signal worth investigating. If the RB20 balance is consistently hard on tyres in slow-corner circuits, that is a setup direction to address in the sim.

---

## Limitations of This Analysis

- Linear fit assumes constant degradation — real deg is non-linear (higher in early laps as tyre comes in, may cliff later)
- Safety car and VSC laps were filtered by lap time threshold only — some distorted laps may remain
- No correction for fuel load, track temperature evolution, or traffic
- Small sample size per stint reduces fit reliability, especially for shorter stints

A more complete model would use a polynomial fit and correct for fuel load delta per lap (~0.03s/kg at Bahrain).