# LETO 1xA team brief
Dec 12, 2026 · @Gordon

We size everything against architecture A: one spacecraft that watches for impact flashes from a high orbit, then drops down to image the new craters. Due Dec 16, 2026 in the morning: a CAD model, a power budget for all phases and a closed link budget.

Numbers are ranges between the 9 Dec fast run (566f6e99) and the 12 Dec full-fidelity run (f4a34682). The 12 Dec run is the newer baseline.

All numbers are ranges because setting up parametric calculations is way better anyways. Work with a fixed list of assumptions, but expect these to change the further we get into each subsystem sizing because we can't predict how every subsystem trade-off will go.
## Mission analysis


| Parameter | Watching | Crater imaging |
| --- | --- | --- |
| Altitude, circular polar orbit | 2,700–2,800 km | 130–180 km |
| Duration | 3.6–3.7 years | 0.10–0.15 years (37–55 days) |
| Orbit period | 7.4–7.6 h | 2.0–2.1 h |
| Longest eclipse | 57 min | 45–46 min |
| Payload in use | 6–8 event cameras | Crater imager |
Mission Analysis estimates: Wet mass is 165–180 kg: 98–113 kg dry and 67 kg of propellant. Total Δv is 1,347–1,506 m/s at an Isp of 300 s. Most of that spread is the margin, 10% in the fast run and 20% in the full run. The full run puts programme cost at $81.0M (FY2023).

| Manoeuvre | Δv (m/s) |
| --- | --- |
| Lunar capture | 634–637 |
| Lowering to the imaging orbit | 525–554 |
| Orbit keeping, both orbits | 22–27 |
| Corrections and disposal | 40 |
| Margin (10–20%) | 122–251 |


| Flash–crater pairs | Nominal | Pessimistic |
| --- | --- | --- |
| Median | 248–300 | 163–166 |
## Sizing
Payload plus computer comes to about 11–13 kg. The ADCS hardware is about 14 kg, thruster system margin included. Masses are without margin unless stated.
### Payload 1: event cameras


| Item | Value | Basis |
| --- | --- | --- |
| Heads | 6–8, in a 2 × 3 or 2 × 4 grid | Runs |
| Sensor | IMX636, 1280 × 720 pixels, 4.86 µm | 9 Dec run |
| Lens | 17–18 mm focal length, 21.3–22.5 mm aperture, f/0.8 | Runs |
| Field of view per head | 19.6–20.7° × 11.1–11.8° | Calculated |
| Ground pixel, straight down | 730–800 m | Calculated |
| Flash location error (95%) | 0.46–0.47 km straight down, 0.90–0.94 km at the edge | Runs |
| Mass | 0.79 kg per head, 4.7–6.3 kg total | 9 Dec run |
| Power | 1 W per head, 6–8 W total (SRR uses 1.5 W per head) | 9 Dec run |
### Payload 2: crater imager


| Item | Value | Basis |
| --- | --- | --- |
| Sensor | GMAX3265, 9344 × 7000, 3.2 µm (9 Dec) or GSENSE6060BSI, 6144 × 6144, 10 µm (12 Dec) | Runs |
| Optics | 1,070–1,770 mm focal length, 115–120 mm aperture, f/9.3–f/14.75 | Runs |
| Ground pixel | 0.54–0.73 m straight down, 0.84 m steered (12 Dec) | Runs |
| Image footprint | 5.0 × 3.8 km to 4.5 × 4.5 km | Calculated |
| Envelope | Ø150 × 360 mm tube; re-check for the 1.77 m focal length | Assumed |
| Mass | 2.7 kg, scaled from a 12.1 kg reference camera; re-scale for the 12 Dec optics | 9 Dec run |
| Power | about 8 W while imaging | Assumed |
### Flight computer
One box reads all the event cameras and runs the spacecraft. All of these numbers are just made up, but you can use the SWaP  here for your own sims. This sits on the boundary between payload and data handling and I wanted to at least put something here for now:

| Item | Value | Basis |
| --- | --- | --- |
| Camera processor | RT PolarFire FPGA, finds flashes on board | Our choice |
| Main processor | GR740, quad-core | Our choice |
| Spares | One unpowered spare card of each type | Our choice |
| Memory | 8 GiB or more | Our sizing |
| Camera data in | 1.3–6.8 MB/s for 8 heads, up to 30 MB/s with sensitive settings | Our simulations |
| Radiation dose | 34–38 krad, factor of two included | Our sizing |
| Envelope | 200 × 160 × 120 mm | Assumed |
| Mass | 3.9 kg with 20% margin | Our sizing |
| Power | 23 W while watching with 8 heads, 20% margin included | Our sizing |
The camera processor is off during crater imaging. We haven't confirmed yet that it can take 6–8 IMX636 sensors directly.
### ADCS
Four wheels point the spacecraft, three star trackers measure attitude, and eight thrusters unload the wheels and hold attitude during main engine burns.

| Part | Count and layout | Size | Mass | Power | Basis |
| --- | --- | --- | --- | --- | --- |
| Reaction wheels | 4 in a 54.7° pyramid, 100 mm from the centre of mass | 0.5 Nms, 25 mNm, 110 × 110 × 40 mm | 0.75 kg each | 2 W each watching, 4 W imaging, 25 W peak power  | Our sizing, RWP500 class |
| Star trackers | 3, 45° below the horizon, 120° apart | ST-16RT2, 31 µrad | 0.24 kg each | 0.5 W each | Runs |
| Attitude thrusters | 8 in two sets of 4, one pair per floor corner, tilted 15° | 10 N, MMH/MON-3, dual-seat valves | 0.65 kg each | 8–13 W per valve while firing peak | Our sizing |
- Any three wheels still control all axes, and so does either thruster set.

- The pyramid stores 1.15 Nms on any axis. A 1°/s imaging slew needs about 0.52 Nms at an assumed 30 kg m².

- The thruster system is 10.0 kg with 20% margin, including about 3.1 kg of valves, lines, brackets and heaters (our estimate).

- Sun sensors and the IMU aren't sized yet, but the are negligable SWaP
## To-do list
This should be done together. Bring the size, mass, power and data volume of your own parts.

- ☐ 0. Define common terminology and convention. This includes CoS and watching/imaging word usage.

- ☐ **1. Draw each system and place all components**

Draw your system with real dimensions. Then we place everything in the bus together until nothing overlaps. Check fields of view, thruster plumes, antenna and solar wing motion. I attached an AI generated reference image to give you an idea, don't assume everything is correct there.

- ☐ **2. Write down all mission phases (CONOPS)**

Proposed: launch and transfer, lunar capture, commissioning, watching, lowering and imaging checkout, crater imaging, disposal. Agree on each phase's length and what's on, off or in standby. Use the six modes in 02_SubSystems/12_ConOps: flash observation, calibration, crater imaging, orbit manoeuvre, communication and safe.

- ☐ **3. Mass budget**

Enter each component with mass, margin and source, and compare with 98–113 kg dry. 

- ☐ **4. Power budget for all phases**

Enter power per phase from step 2, plus safe mode and eclipse. Battery size can be calculated with max power draw and eclipse time. Size of solar panels can be calculated based on power budget for one orbit in the worst case. Start with end of life values (After 3.8 years)

- ☐ **5. Downlink budget for all phases**

Design the link for crater imaging, since that's the driving case. Then work out what the same link gives during watching: contact time, margin, and whether a lower rate or shorter passes are enough. ransfer, capture, commissioning and safe mode still need numbers, probably over the low-gain antennas.

| Starting values (9 Dec run) | Watching | Crater imaging |
| --- | --- | --- |
| Payload data | 0.03 Gbit/day | 2.9 Gbit/day |
| Housekeeping and calibration (assumed) | 0.5 Gbit/day | 0.5 Gbit/day |
Calculate based on downlink contact times. Every bit of unused downlink cap during watching can be put to use for secondary data.

This assumes one image per crater site. The SRR asks for two, which takes imaging to about 540 kbit/s if that would be feasible do that.
## Deliverables for Wednesday morning
For everyone, due Dec 16, 2026 in the morning.

| Deliverable | Done when |
| --- | --- |
| CAD model made from the drawing | Every component is in with its real dimensions and nothing overlaps |
| Power budget across all phases | Every system has a value in every phase, and the wings and battery cover each one |
| Closed link budget | Sized for crater imaging with positive margin, the watching case checked on the same link, ground station and contact time named |
## Subsystem tasks
These run alongside the deliverables. Add a row if your subsystem is missing.

| Subsystem | Task | Result we need |
| --- | --- | --- |
| On-board computer | Look for a better computer than the current choice | A comparison by radiation dose, camera inputs, mass, power and size, with one pick |
| Thermal | Collect temperature ranges for all components, then run a passive thermal simulation | Operating and survival limits, with predicted temperatures against them |
| Mission analysis and propulsion | Decide how we inject into lunar orbit | One approach with Δv, duration and burn plan. The runs assume one 634–637 m/s capture burn into the 2,700–2,800 km orbit |

