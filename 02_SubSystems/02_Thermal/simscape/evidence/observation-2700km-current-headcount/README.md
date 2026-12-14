# Preliminary observation head-count screen at 2,700 km

Two Simscape runs use the current 6–8 IMX636 head-count range and the shared passive radiator. The aggregate head heat is 1 W/head from the team brief. Each head contributes a trial 0.5 W/K camera-to-mount contact in parallel; the common downstream path is unchanged. The trial bus load of 32.5 W combines provisional electrical allocations including computer margin and is not confirmed dissipation. Radiator area, contacts, dark-side exposure and lumping remain screening assumptions.

| Heads | Aggregate camera °C | Camera mount °C | Bus panel °C | Radiator °C | Max residual W |
|---:|---:|---:|---:|---:|---:|
| 6 | −60.1372 | −62.1372 | −65.1372 | −72.8372 | 8.53 × 10⁻¹⁴ |
| 8 | −56.2043 | −58.2043 | −62.2043 | −70.3043 | 1.14 × 10⁻¹³ |

Both runs reached 60,000 s and passed the steady energy-balance limit of 10⁻⁶ W. Each case has a saved `.slx`, input snapshot, results/checks CSV and Excel report in this folder. The input snapshots are byte-identical to the corresponding [case JSON files](../../cases/observation_shared_radiator_2700km_6heads_parallel_mount_screen.json).

The original six/eight-head variants in the supplied archive put all heads through one 0.5 W/K contact. They are superseded for the head-count comparison and are omitted from this commit. This aggregate node cannot resolve head-specific exposure, detector temperature or flash-detection performance. These runs do not establish operating compliance or select a thermal architecture. Confirm head mounting, physical dissipation, attitude/exposure and the idle imager survival condition before using them for design decisions.
