# LETO Orbit Trade Explorer

## Start with the reset case

Open the explorer and select **Reset baseline**. The page describes **one spacecraft in two successive phases**. It watches for flashes from 3,000 km for 2.5 years, then images the candidate sites from 300 km for six months. The two spacecraft symbols in the drawing show the two phases side by side. [Orbit Trade Explorer][explorer] · [LETO SRR, §3][srr]

| Readout | Reset value | What you are looking at |
|---|---:|---|
| Watched share | 6.457%, or 4.520% with availability | Whole-Moon surface-time watched in darkness |
| Monitoring edge localization | 1.282 km | Semi-major axis of the modeled 95% position ellipse |
| Minimum flash energy at the edge | 19.83 kJ | Fixed-threshold estimate for the selected decay class |
| Crater camera nadir GSD | 0.8997 m/pixel | Ground distance between adjacent pixels at nadir |
| Limiting crater | 3.150 m | Largest of the flash, new-image and archive-image limits |
| Imageable surface | 93.969% | Area with at least one geometric and lighting opportunity |
| Indicative pairs | 210 | Yield index anchored to the proposal's nominal Monte Carlo median |
| Total Δv and wet mass | 1,399.45 m/s and 189.87 kg | Concept-level maneuver and rocket-equation estimates |

This walkthrough follows both identical HTML copies on LETO's main branch at commit edc2023. I ran the original calculation code to get the reset numbers and the slider examples below. The **proposal simulation report** documents the earlier studies that supplied or motivated the inputs. The **SRR** defines the requirements and gives a separate mass case. Links at the end of each section take you to the corresponding code and evidence. The [source inventory](#source-inventory) records the gaps in the available provenance. [Mission Analysis copy][explorer] · [Payload copy][payload-copy] · [Commit edc2023][commit] · [Simulation report][sim] · [LETO SRR][srr]

For the headline number, start at [the pair calculation](#6-join-both-phases-into-an-indicative-pair-count). For the practical trade, go to [the slider examples](#9-change-one-input-at-a-time). Each section includes the reset arithmetic so you can check it against the page.

## 1. Read the geometry once

### 1.1 The constants

| Model input | Value | Basis |
|---|---:|---|
| Mean lunar radius, $R$ | 1,737.4 km | Rounded mean spherical radius |
| Lunar gravitational parameter, $\mu=GM$ | 4,902.8 km³/s² | Rounded lunar gravitational parameter |
| Lunar sidereal rotation period | 27.3217 days | Rotation relative to inertial space |
| Amplitude of solar declination over the lunar equator | 1.54° | Simplified lunar axial geometry |
| Apparent Sun cycle in inertial space | 365.25 days | Julian year used by the study |
| Standard gravity, $g_0$ | 9.80665 m/s² | Converts specific impulse in seconds into effective exhaust velocity |

The model uses a smooth sphere, circular reference orbits and a fixed polar orbit plane for the access calculation. Orbital radii and slant ranges are in km. The code converts angles to radians for trigonometry, imager optics to SI for radiometry, and velocity changes to m/s for the mass equation. [Explorer constants][code-constants] · [Simulation report, §1][sim] · [NASA Moon Fact Sheet][moon] · [JPL astrodynamic parameters][jpl]

### 1.2 Calculate the two orbits

1. Add the altitude to the radius of the Moon, $r=R+h$. This gives $r_1=4737.4$ km and $r_2=2037.4$ km.
2. Compute circular orbital speed, $v=\sqrt{\mu/r}$. The two speeds are 1.01731 and 1.55126 km/s.
3. Compute the orbital period, $T=2\pi r/v=2\pi\sqrt{r^3/\mu}$. The periods are 487.66 min (8.13 h) and 137.54 min.
4. Project the spacecraft's angular motion onto the surface. Its angular rate is $v/r$, so the ground speed used for smear is $v_g=vR/r$. This gives 0.37309 and 1.32284 km/s. This is the simple inertial projection. Lunar rotation is handled separately in the access model.
5. For the **maximum eclipse** readout, put the Sun in the orbit plane and assume parallel sunlight and a cylindrical shadow. The shadow half-angle is $\arcsin(R/r)$. The fraction of a full orbit is $2\arcsin(R/r)/(2\pi)$. This gives 11.95% (58.29 min) and 32.51% (44.71 min). The initial plane-orientation slider changes imaging access. This worst-case eclipse readout depends only on altitude.

Both ground speed and eclipse duration come from this geometry. [Explorer orbit function][code-orbit] · [Simulation report, S15 eclipse comparison][sim-s15]

### 1.3 Keep the three viewing angles distinct

| Symbol | Where it is measured | Meaning |
|---|---|---|
| $\eta$ | At the spacecraft | How far the camera looks away from nadir |
| $e$ | At the surface target | How far the viewing ray is tilted away from the local vertical, called emission angle |
| $\lambda$ | At the Moon's center | Angular separation between the nadir point and the target |

The line-of-sight distance is $\rho$. The surface distance along a great circle is $R\lambda$. The two are very different at the monitoring altitude. The triangle formed by Moon center, spacecraft and target gives $e=\lambda+\eta$ and $\sin\eta=(R/r)\sin e$. At nadir, all three angles vanish and $\rho=h$.

For any surface point given by a central angle $\lambda$, the code first forms $x=r-R\cos\lambda$ and $y=R\sin\lambda$. Then it calculates $\rho=\sqrt{x^2+y^2}$, $\eta=\operatorname{atan2}(y,x)$, and $e=\lambda+\eta$. For a ray given by spacecraft angle $\eta$, the code works in the other direction with $e=\arcsin[(r/R)\sin\eta]$. The lunar limb is reached at $\eta=\arcsin(R/r)$ and $e=90^\circ$. A ray at or beyond the limb is clamped to that tangent and flagged. [Explorer line-of-sight geometry][code-orbit]

## 2. Phase 1 — how much of the Moon the event cameras watch

### 2.1 Draw the usable circle on the ground

1. Set the monitoring altitude to 3,000 km and the usable emission angle to 65°. This limits how obliquely the Moon is viewed, even if the camera can see farther.
2. Convert that limit into a spacecraft pointing angle. $\eta_{\max}=\arcsin[(1737.4/4737.4)\sin65^\circ]=19.413^\circ$. The full Moon's apparent angular radius is 21.515°.
3. Subtract the pointing angle from the emission angle. $\lambda_{\max}=65^\circ-19.413^\circ=45.587^\circ$.
4. Convert the central angle into a ground radius. $R\lambda_{\max}=1382.34$ km along the surface.
5. Use the sine rule for edge slant range. $\rho_{\mathrm{edge}}=R\sin\lambda_{\max}/\sin\eta_{\max}=3733.80$ km.
6. Integrate the area of a spherical cap. Its area is $2\pi R^2(1-\cos\lambda_{\max})$. Divide by $4\pi R^2$ for the whole Moon. The resulting cap covers **15.0085%** of the surface, about 5.69 million km².

The 65° limit comes from the S1 coverage design. The cap gives the geometrically usable area before testing camera coverage and lighting. [Explorer cap geometry][code-orbit] · [Simulation report, S1][sim-s1]

### 2.2 Compute what one IMX636 head sees

1. Start with a 1280 × 720 sensor and a 4.86 µm pixel pitch. Multiply to get 6.2208 × 3.4992 mm of active area.
2. With a 16 mm lens, use the full angular field $2\arctan(\text{sensor side}/2f_1)$ on each axis. This gives **22.002° × 12.481°**.
3. For one pixel near the optical axis, use $\mathrm{IFOV}_1=p_1/f_1$. After converting pitch and focal length to the same units, $0.00486/16=303.75$ µrad per pixel.
4. For the **one FOV vs lunar disc** readout, calculate the angular half-diagonal $\arctan\sqrt{\tan^2(F_x/2)+\tan^2(F_y/2)}$. It is 12.574°, inside the apparent lunar disc when the head is centered on nadir.

The array format and pitch are hardware specifications. Treating the field as the rectangular projection of a pinhole camera assumes ideal optics without distortion, vignetting or unusable edge pixels. The diagonal comparison is a readout for a single centered head. [Explorer FOV and mosaic code][code-mosaic] · [Sony IMX636 specifications][imx]

### 2.3 Place the six heads

The default has three heads along-track and two across-track. In the code those are **cols = 3** and **rows = 2**. Each camera's pointing is spread along the two axes at one full field of view per step. In the default orientation the long side runs **across-track**, so the along-track offsets are −12.481°, 0°, +12.481° and the across-track offsets are −11.001°, +11.001°. The placement applies the across-track tilt $b$ about the local along-track axis, then the along-track tilt $a$ about the across-track axis. In the code's sign convention, that gives a boresight of $(\sin a\cos b,\sin b,\cos a\cos b)$. The boresights describe one rigid arrangement with ideal alignment. The separate S1 simulation assumed 5% overlap.

**Auto** evaluates both long-side orientations and keeps the one with greater covered area. An exact tie within numerical tolerance goes to the along-track orientation. **Heads to fill ≥95%** is a separate search. It tries each rectangular arrangement up to 5 × 5 in increasing total head count, in both orientations. The first head count that reaches 95% wins, with coverage breaking ties at that count. At reset this gives six heads. The layout can fail to reach 95% even with 25 heads in this family. [Explorer mosaic and head-count search][code-mosaic] · [Simulation report, S1 and S5][sim-s1]

### 2.4 Test one piece of the cap at a time

1. Split the cap into 48 equal-width radial rings in $\lambda$ and 96 equal azimuth sectors per ring. Use the midpoint of each sector, for **4,608** sample points.
2. Give each point the area of its sector divided by total cap area. For a ring from $\lambda_a$ to $\lambda_b$, the weight of one sector is
   $$w=\frac{\cos\lambda_a-\cos\lambda_b}{96(1-\cos\lambda_{\max})}.$$
   The weights sum to one. Outer rings cover more ground than inner rings.
3. Convert each midpoint to a ray using the triangle in §1.3 and its azimuth $\phi$ around nadir. In the spacecraft axes the ray is $(\sin\eta\cos\phi,\ \sin\eta\sin\phi,\ \cos\eta)$.
4. Rotate the ray into each camera's axes using the transpose of that camera's rotation matrix. With components $(x_c,y_c,z_c)$, the point is in front if $z_c>0$. Test $|x_c|/z_c\le\tan(F_x/2)$ and $|y_c|/z_c\le\tan(F_y/2)$ to place it within the rectangular image.
5. If any head sees the midpoint, include its weight once. This is a union of footprints. Overlaps get no extra area credit. The sum at reset is **0.981052**, or **98.105% of the usable cap**.

For a check by hand, zero-based ring 23, sector 12 has $\lambda=22.318^\circ$, $\phi=46.875^\circ$, $\rho=3198.934$ km and weight $0.0002184403$. It is covered. In the outer ring, sector 0 is uncovered and sector 23 is covered. Both have the same range, emission angle and weight. The mask decides which contributes. [Explorer sampling and point-in-camera test][code-mosaic]

### 2.5 Apply darkness, then availability

1. Calculate the empirical dark-time factor using the cap radius in **degrees**.
   $$k_{\rm dark}=\mathrm{clamp}\!\left(0.5-0.0025(\lambda_{\max}[^\circ]-21),\,0.35,\,0.50\right).$$
2. At $\lambda_{\max}=45.587^\circ$, this gives 0.438533. The page describes it as a fit to the proposal's day/night, season and Sun-avoidance coverage simulation. The fit points, residuals and fitting procedure are missing from this checkout.
3. Multiply the three fractions with different denominators. The cap is 0.150085 of the whole Moon, the heads cover 0.981052 of that cap, and 0.438533 is the effective dark-time multiplier:
   $$0.150085\times0.981052\times0.438533=0.0645703.$$
4. Multiply by availability, $0.0645703\times0.70=0.0451992$. The 70% is an operating assumption for observing during eligible dark watch time, allowing for activities such as downlink and calibration. It is separate from the eclipse fraction and from imaging access.
5. At reset this is equivalent to about 566 h/year averaged over the whole lunar surface before availability and about 396 h/year after it. A surface average gives no minimum per latitude band.

S1 explicitly propagated a one-year polar geometry with a rotating Moon, seasonal Sun, 40° Sun avoidance unless occulted, per-site night and a tiled field. Its chosen six-head case gives about 6.4%, at least 306 h/year per latitude band and at least 933 h/year at its high-latitude probes. The explorer reproduces a similar global average via a different field-placement and darkness approximation. Its scalar darkness fit has no local exposure history or polar minimum. [Explorer darkness formula][code-dark] · [Explorer watch calculation][code-watch] · [Simulation report, S1][sim-s1] · [LETO SRR, MR-003 and SYS-002][srr]

## 3. Phase 1 — can the camera see and locate the flash?

### 3.1 Convert pixels to ground distances

1. At nadir multiply one pixel's IFOV by altitude. $0.00030375\times3000=0.91125$ km/pixel.
2. At the edge use the slant range instead. The transverse ground pixel size is $\mathrm{IFOV}_1\rho=1.13414$ km/pixel.
3. In the radial direction away from nadir, divide by $\cos e$. The line of sight hits the ground obliquely and stretches that direction. At 65°, the radial ground pixel is $1.13414/\cos65^\circ=2.68361$ km/pixel.

The two ground scales are geometric sampling distances. Subpixel centroiding makes the modeled position error smaller than a full ground pixel. [Explorer localization and ground-pixel readouts][code-watch]

### 3.2 Build the 95% position ellipse one term at a time

| Step | Calculation at reset | Result |
|---|---|---:|
| Centroid contribution | $0.1\ \mathrm{px}\times303.75\ \mathrm{\mu rad/px}$ | 30.375 µrad |
| Attitude and boresight contribution | Entered as one 1σ angular error | 48 µrad |
| Combined angular error | $\sqrt{30.375^2+48^2}$ | 56.804 µrad |
| Orbit position contribution | Convert 150 m to km | 0.150 km per axis |
| Cross-track 1σ | $\sqrt{(\rho\,\sigma_{\rm ang})^2+0.150^2}$ | 0.2270 km nadir, 0.2598 km edge |
| Radial 1σ | $\sqrt{(\rho\,\sigma_{\rm ang}/\cos e)^2+0.150^2}$ | 0.2270 km nadir, 0.5238 km edge |
| 95% axes | Multiply each 1σ axis by 2.448 | 0.5558/0.5558 km nadir, 0.6359/1.2822 km edge |
| Localization readout | Take the larger 95% semi-axis | **0.5558 km nadir, 1.2822 km edge** |

The 2.448 factor is $\sqrt{\chi^2_{2,0.95}}$. For a two-dimensional Gaussian with the modeled covariance, the ellipse with this scaling contains 95% probability. Adding terms in quadrature assumes independent zero-mean errors. The 0.1 px, 48 µrad and 150 m inputs are S8 engineering allocations. S8 estimates separate timing and terrain contributions, around 4 m for a 10 ms timing error and around 0.1 km at 65° for the residual heights it considers. The HTML's ellipse omits those contributions and any jitter or bias covariance. The 1.3 km limit has about 18 m of margin in the reset model. [Explorer error formula and inputs][code-flash] · [Simulation report, S8][sim-s8] · [LETO SRR, MR-006 and MR-007][srr]

### 3.3 Convert lens settings into a flash-energy threshold

1. Divide the focal length by the f-number to get the entrance-pupil diameter, $A_1=f_1/N_1$. At 16 mm and f/1, $A_1=16$ mm.
2. Select one reference energy. These are rounded thresholds taken from the proposal's S10 screening at **3,750 km and a 16 mm aperture**.

   | Selected decay class | Reference emitted energy | Nominal S10 detections at that energy and decay at 6,500 / 13,000 / 25,000 e⁻/s per pixel |
   |---|---:|---|
   | ≤0.1 s, evaluated at 0.1 s | 20 kJ | 39/40 · 29/40 · 2/40 |
   | 0.3 s | 40 kJ | 40/40 · 36/40 · 10/40 |
   | 1 s | 100 kJ | 40/40 · 39/40 · 8/40 |

3. Scale the energy with the square of range and the inverse square of aperture diameter:
   $$E_{\min}=E_{\rm ref}(\rho/3750\ \mathrm{km})^2(16\ \mathrm{mm}/A_1)^2.$$
   At greater range, the same flash gives less irradiance. At larger aperture, the lens collects more light.
4. Apply it at the two reference positions. With the short decay class, it gives **12.800 kJ** at nadir and **19.828 kJ** at the cap edge. At f/1.4 with the same focal length, those thresholds multiply by $1.4^2=1.96$. The geometric field is unchanged in this model.

The energy is emitted light in the **600–900 nm** band, using the proposal's uniform hemisphere convention. The HTML applies a hard threshold and keeps the detector efficiency, background, spectrum, pixel response and PSF implicit in the reference. It applies no extra emission-angle factor to flash brightness. For 20 kJ and 0.1 s, 39/40 at the lowest listed background gives a Wilson lower 95% bound of about 87%. The same energy at **0.03 s** gives 40/40 at all three listed backgrounds. The 20 kJ edge readout provides a sensitivity estimate under the selected assumptions. The detection probability and false-trigger requirements require their own evidence. [Explorer sensitivity function][code-flash] · [Simulation report, S10 and Table 8][sim-s10] · [LETO SRR, MR-004 and MR-005][srr]

### 3.4 Map flash energy to a diameter

1. Use the project's prior relation $D_{\rm flash}=3.15\ \mathrm m\,(E_{\min}/30{,}000\ \mathrm J)^{0.30}$.
2. The reference point means a 30 kJ flash corresponds to a 3.15 m crater in the model. Doubling energy grows modeled diameter by only $2^{0.30}\approx1.23$.
3. The default flash thresholds therefore correspond to **2.440 m** at nadir and **2.782 m** at the edge.
4. S7 gives the provenance of the prior. Its two published anchors are 4.3 m at 84.9 kJ and 23.8 m at 13 MJ. Using only the anchors gives a slope around 0.34 in log space. The study adopts 0.30 and uses the first anchor to get about 3.15 m at 30 kJ. The explorer hard-codes that rounded point and exponent.
5. Keep the two exponents distinct. **0.30** maps an individual flash energy to a typical crater diameter. **$s=3.25$** describes how common craters above a given diameter are. The relation has no scatter in the explorer. S14 models a standard deviation of 0.252 in $\ln D$. LETO's science objective is to measure this relation.

The matched flash–crater literature provides context and anchors for the study. The HTML reads no empirical fit or calibration table. [Explorer diameter function][code-flash] · [Simulation report, S7 and S14][sim-s7] · [Sheward et al., matched lunar impacts][sheward]

### 3.5 Check drift during the flash

1. Divide the monitoring ground speed by the nadir ground-pixel size. $0.373088/0.91125=0.409425$ px/s.
2. Multiply by the nominal decay time. For 0.1 s, that is **0.04094 px**. The 0.3 s and 1 s classes use their respective decay times.
3. Compare with the **1 px** default flash-smear limit. This is a check on the trigger group's ability to retain a slowly fading signal in the same pixel neighborhood. It uses nadir speed, one decay time, and no jitter term. The value is used in the limit check only.

The S10 moving-texture case uses approximately 0.41 px/s. The slider lets you explore a wider range of conditions than that reference fixture. [Explorer flash-smear computation][code-watch] · [Simulation report, S10][sim-s10]

## 4. Phase 2 — can the imager resolve the crater?

### 4.1 Choose the camera geometry

| Preset | Focal length | Pixel pitch | Aperture used by the explorer | Modeled grid |
|---|---:|---:|---:|---:|
| TriScape200 | 1,067 mm | 3.2 µm | 200 mm | 9,333 × 7,000 |
| LROC-NAC-like | 700 mm | 7 µm | 195 mm | 5,064 × 5,064 |
| Custom | User input | User input | User input | User input |

For the default imager, 1.5 m/pixel at 500 km implies an IFOV of 3.0 µrad. The explorer uses the almost identical ratio 3.2 µm/1,067 mm. Those focal length and pitch values also appear in the older vendor datasheet, which lists **190 mm** aperture, **9,344 × 7,000** pixels and **12.1 kg**. The later Dual-Use listing retains the focal length and pitch, and lists **190 mm**, **8,192 × 5,460** and **9.3 kg**. The app's 200 mm aperture, 9,333 × 7,000 array and assumed optical performance form a study configuration. The SRR itself uses 9.3 kg in the narrative and 12.1 kg in the mass table.

For LROC NAC, 700 mm focal length, a 195 mm primary mirror, a 10 µrad IFOV and 5,064 samples across-track are sourced. The corresponding pitch is 7 µm. The actual NAC is a line scanner. The explorer displays an illustrative square made of 5,064 lines and continues to apply its generic snapshot image, SNR and mass calculations. The LROC analog and the archive image are independent inputs. [Explorer camera presets and controls][code-constants] · [Older Simera Sense TriScape200 datasheet][triscape-old] · [Simera Sense Dual-Use listing][triscape-du] · [LROC instrument specifications][lroc-spec] · [LETO SRR, §§3 and 4.2][srr]

### 4.2 Get the ground pixel size

1. Compute $\mathrm{IFOV}_2=p_2/f_2=2.99906$ µrad.
2. At nadir, multiply by altitude in metres. $300{,}000\times 2.99906\times 10^{-6}=0.899719$ m/pixel. With this IFOV, 1.0 m/pixel is reached at 333.44 km at nadir.
3. At the default maximum 20° off-nadir, use the triangle in §1.3. It gives surface emission $e_2=23.646^\circ$ and slant range $\rho_2=322.995$ km.
4. Multiply the IFOV by slant range for the transverse direction. The result is **0.9687 m/pixel**. Divide that by $\cos e_2$ for the radial direction. The result is **1.0575 m/pixel**. The radial display becomes unavailable at the limb, where the projection becomes singular.
5. The pair model uses **nadir GSD** for the confirmation diameter. The access calculation is allowed to count off-nadir opportunities. The default values therefore include accessible passes at angles where the radial pixel scale exceeds 1 m.

A display of 0.90 m/pixel and a high access percentage answer separate questions. The access filter uses only pointing reach and solar elevation. [Explorer imaging geometry][code-img] · [LETO SRR, MR-009][srr]

### 4.3 Compare the after-image and before-image

1. Specify how many pixels the crater must span. The reset is $k=3.5$ px in both images.
2. In the new image, $D_{\rm conf}=k\,\mathrm{GSD}_{\rm new}=3.14902$ m.
3. In the archive image, the assumed scale is 0.90 m/pixel, giving $D_{\rm before}=k\,\mathrm{GSD}_{\rm archive}=3.15000$ m.
4. A 10 m crater spans $10/0.899719=11.11$ pixels in the new image. A crater at the archive limit spans $3.15/0.899719=3.501$ new-image pixels.
5. Use the larger of the two diameters as the image-quality floor before comparing with the flash threshold. The explorer uses the same hard $k$ for both images and one archive GSD everywhere. A suitable before-image is assumed wherever an imaged site is counted. Real NAC ground scales vary with the observation. The explorer describes roughly 0.5–1.5 m/pixel before-images and gives 0.90 m as the default proxy.

S14 used a smooth detection probability. Its 3.5 px input is the midpoint of a curve with a plateau at 0.85, so the modeled probability at that diameter was **42.5%**. S18 found midpoints near **3.58 px** in favorable synthetic injections and **3.63 px** for a measured-type dark halo in well-registered real NAC pairs. Poorer registration and weaker halos moved the result. These tests used NAC imagery degraded to represent the new imager, with a small sample of suitable real pairs. This evidence motivates the size scale. The explorer approximates it as a hard cutoff. [Explorer confirmation inputs and formulas][code-img] · [Simulation report, S14 and S18][sim-s14] · [Archive image tests][crater-tests] · [Real LROC pairs][real-craters]

### 4.4 Check diffraction separately

1. Use the Rayleigh angular radius $1.22\lambda_{\rm opt}/A_2$ for an ideal circular aperture.
2. At $\lambda_{\rm opt}=650$ nm, $A_2=0.200$ m and 300 km altitude, the corresponding radius on the ground is **1.1895 m**. This is a first-zero radius, so a diameter would be twice that.
3. Divide by nadir GSD. $1.1895/0.899719=1.3221$ GSD. Each ground distance scales linearly with altitude. Their ratio is independent of altitude for fixed optics and pixel pitch.
4. The default diffraction constraint is $\mathrm{Airy}/\mathrm{GSD}\le1.5$. The adjacent diffraction warning continues to use 1.5 when the user edits the optimizer limit.

This is an optics check. The confirmation cutoff still uses $k\,\mathrm{GSD}$. Real image resolution also depends on MTF, obscuration, the Bayer array, optical quality and motion. The 650 nm diffraction wavelength is separate from the 550 nm representative photon used for radiometry. [Explorer imager and diffraction code][code-img] · [Simulation report, S8 image quality][sim-s8]

### 4.5 Fit the flash error region inside a frame

1. Multiply the pixel scale by the image dimensions to get the nadir frame. In the reset case it is **8.397 × 6.298 km**.
2. Use the monitoring edge localization semi-major axis to size the worst modeled search region. Its maximum diameter is $2a_{95}=2.56449$ km.
3. Divide the shorter frame side by that diameter. $6.298/2.56449=2.456$. A margin of at least one means the centered region fits in one frame.
4. If the short side fails, the display estimates frames as $\lceil(2a_{95})^2/(W H)\rceil$. This uses the area of an enclosing square and the area of a frame. It has no explicit placement, overlap, distortion or cropping model. A very elongated frame can even give an area estimate of one while failing the one-frame fit test.

This uses a centered nadir frame. It has no target acquisition or slew timeline. The SRR sizing assumption for **880 sites at two frames per site** is a different calculation. [Explorer frame formulas][code-img] · [LETO SRR, SYS-003][srr]

### 4.6 Limit exposure by allowable motion

1. Convert the imager's ground speed to 1,322.84 m/s.
2. Allow a displacement of 0.5 pixel. At nadir that is $0.5\times0.899719=0.449859$ m.
3. Divide the allowed displacement by speed:
   $$t_{\max}=\frac{\text{allowed smear [px]}\,\mathrm{GSD}_{\rm new}}{v_g}=0.000340071\ \mathrm{s}=0.3401\ \mathrm{ms}.$$
4. At fixed camera settings, lowering altitude decreases GSD and increases ground speed. Both effects shorten this allowed exposure.

This assumes a nadir snapshot with no image-motion compensation or pointing jitter. The imager **Allowed smear** slider sets the time used for the SNR calculation. The monitor **Flash smear** constraint is the separate calculation in §3.5. [Explorer exposure code][code-img] · [Simulation report, S8][sim-s8]

### 4.7 Count electrons in one pixel, then calculate SNR

1. Start with solar irradiance $E_{\rm band}=185$ W/m² in a 100 nm visible band. Set flat, diffuse surface reflectance to $\mathcal R=0.12$.
2. Compute the radiance of a Lambertian surface at Sun elevation $b$. The sine is the surface's projected illumination and the $\pi$ converts the outgoing flux to Lambertian radiance:
   $$L=\mathcal R E_{\rm band}\max(0,\sin b)/\pi.$$
   It gives **2.417** W/(m² sr) at 20° and **6.640** at 70°.
3. Compute collecting area $A_{\rm pupil}=\pi(0.200/2)^2=0.031416$ m² and one pixel's solid angle $\Omega_{\rm px}\simeq \mathrm{IFOV}_2^2=8.994\times10^{-12}$ sr.
4. Multiply radiance by pupil area, pixel solid angle and maximum exposure. This is the optical energy entering the system for one pixel. Divide by photon energy $h_{\rm P}c/\lambda_{\rm eff}$ at 550 nm, with $h_{\rm P}=6.62607015\times10^{-34}$ J s and $c=299{,}792{,}458$ m/s.
5. Convert to photoelectrons using the combined transmission and QE of 0.40:
   $$N_e=L A_{\rm pupil}\Omega_{\rm px}t_{\max}\frac{\lambda_{\rm eff}}{h_{\rm P}c}(\tau\,\mathrm{QE}).$$
   This gives **257.2** e⁻ at 20° and **706.7** e⁻ at 70°.
6. Shot noise has variance $N_e$. Add the read-noise variance and divide the signal by the total standard deviation: $\mathrm{SNR}=N_e/\sqrt{N_e+\sigma_{\rm read}^2}$. The reset uses $\sigma_{\rm read}=0$ e⁻, giving **16.04** and **26.58**.
7. Compare the **lowest-Sun** result with the default SNR limit of 10. Raising the Sun window improves its lower-end pixel SNR while changing the latitude and times at which imaging is possible.

S8 used the same hand calculation and obtained around 15–20 at 20–30° with shot noise alone. The code evaluates the ends of the selected Sun window and applies no terrain, shadow, Bayer-channel, contrast, registration or per-pass SNR penalty. Crater contrast against the background requires a separate image model. [Explorer SNR function][code-snr] · [Simulation report, S8 radiometry][sim-s8]

## 5. Phase 2 — when and where can it take a picture?

### 5.1 Convert pointing allowance into ground reach

1. Take the off-nadir steering allowance $\theta=20^\circ$ at 300 km.
2. Convert it into a central angle with $\lambda_{\rm reach}=\arcsin[(r_2/R)\sin\theta]-\theta$. The default is **3.64555°**.
3. Multiply by $R$ with the angle in radians, for **110.55 km each side**. This is the center-of-frame pointing reach. It is different from the 8.397 km width of an individual nadir frame.
4. For a sense of how passes move, the equatorial track shift per orbit is $2\pi R\,T_2/(27.3217\times86400)$ with $T_2$ in seconds. It is **38.16 km** at reset. The site calculation below uses the Moon's rotation directly.

Rays at or beyond the limb saturate at tangent reach. With a steering allowance of exactly zero the code skips the swath loop and reports zero accessible area. The swath is defined by steering reach alone. [Explorer reach and access code][code-access] · [Explorer track-shift calculation][code-img]

### 5.2 Make a grid and schedule candidate crossings

1. Split the Moon into **90 latitude rows × 180 longitude columns**, 2° × 2°. Use cell centers at odd degrees, from −89° to +89° in latitude and −179° to +179° in longitude. A center represents a complete cell. The polar cell centers are at ±89°.
2. Convert the scheduled imaging time to model days with $\text{months}\times365.25/12$. Six months gives **182.625 d**.
3. Convert $T_2$ to days, $T_d=0.0955121$ d. Allocate $\lceil182.625/T_d\rceil=1{,}913$ orbit iterations, discarding crossing times beyond the imaging window.
4. On every orbit, visit the center latitude of each row twice, ascending and descending. For latitude $\phi$ the ideal circular polar-orbit phases are $u=\phi$ and $u=\pi-\phi$, with negative $u$ wrapped by $2\pi$. The crossing time on orbit $k$ is $t=(k+u/2\pi)T_d$.
5. Start the ascending orbit meridian at longitude $\Omega=\beta_0$ relative to the initial inertial Sun longitude. The descending meridian adds $\pi$. Subtract lunar rotation $\omega_M t$ from each to get the track longitude at the crossing. Thus $\beta_0$ shifts the initial meridian used in the calculation. Inclination stays fixed at 90°.

The phase plane is fixed and the clock starts at the toy model epoch. The map has no date selector or ephemeris. [Explorer grid, orbital phases and timing][code-access]

### 5.3 Screen each crossing for reach and sunlight

1. At each crossing the code uses the local approximation $\Delta\ell_{\rm half}=\min(\pi,\lambda_{\rm reach}/\cos\phi)$ to convert reach to a window in longitude. A degree of longitude covers less ground near the poles. The program tests cell centers in the resulting longitude interval and wraps around the antimeridian. This is a same-latitude approximation, with no continuous search for the instant of closest approach.
2. Set the Sun's Moon-fixed longitude to $\ell_\odot=(\omega_\odot-\omega_M)t$, with $\omega_\odot=2\pi/365.25\ \mathrm{rad/d}$. Its declination above the lunar equator is $\delta=1.54^\circ\sin(\omega_\odot t)$.
3. For a candidate center at latitude $\phi$ and longitude $\ell$, calculate the dot product of surface normal and Sun direction:
   $$\sin b=\sin\phi\sin\delta+\cos\phi\cos\delta\cos(\ell-\ell_\odot).$$
   This is the sine of the Sun elevation $b$. The code can skip a whole crossing when even maximum elevation there is too low.
4. Accept the opportunity if $\sin b$ lies between the sines of 20° and 70° at reset. Both boundaries are inclusive. A maximum less than or equal to the minimum makes the window empty.
5. Save the time when the cell is first marked and count the cell once. In cases where both passes can reach a southern cell on the same iteration, the loop inserts the ascending pass before the descending one, even where the descending time is earlier. This can affect a first-time display in wide-swath cases. The ever-accessed test uses either accepted pass.

**One cell by hand.** Use 69°N, 1°E on the first orbit. Its ascending crossing is $t=(69/360)T_d=0.01831$ d, about 26.4 min. The rotating track meridian is −0.241°. The longitude separation is 1.241°, inside the modeled half-window of 10.173°. The Sun is at an elevation of about 20.995°, inside the allowed window. That cell gets a time of 0.01831 d. A cell centered at 71°N, 1°E has no accepted opportunity in the reset simulation. [Explorer access loop][code-access]

### 5.4 Turn first visits into an area and a time curve

1. Weight each row's cells by $\sin(\phi+1^\circ)-\sin(\phi-1^\circ)$. This is proportional to the actual area of a 2° longitude cell. Counting all cells equally would over-weight the poles.
2. Sum the weights of visited cells and divide by the total. At reset all centers through ±69° are visited and the next rows are unvisited. The reached bands extend to ±70°, so the computed fraction is $\sin70^\circ=\mathbf{0.9396926}$.
3. Within each latitude row, divide the number reached by 180 and average the matching north and south rows. The **≥99% access** statistic checks this mean in contiguous bands outward from the equator. **Any access** gives the highest band with a nonzero mean. Both display **±70°** at reset. The displayed 70° is the band edge. The highest reached cell center is at 69° absolute latitude.
4. Put the first visits into 120 time bins, sum their area weights cumulatively, and find when the curve crosses 50% and 90% **of final reachable area**. The result is **18.26 d / 33.48 d**, displayed as 18 / 33 days. At reset each time bin is 1.522 days wide.
5. Use the global imageable fraction as a single multiplier in the pair estimate. This treats geometric access to monitored sites as the global area average.

Even with perfect pointing, Sun elevation limits the poles. In this model, the maximum annual elevation at a polar latitude is approximately $90^\circ-|\phi|+1.54^\circ$. A 20° minimum is impossible beyond about 71.54°, and a 5° minimum beyond about 86.54°. The six-month epoch and grid can make the realized boundary lower. At 5–20° the reset geometry gives 99.604% access, but the low-Sun SNR drops to 8.10 and S14 counts only the normal-Sun mode.

The earlier **S4** used 30 s time samples, a below-350-km cut, an approximate conversion from 20° spacecraft pointing to surface reach and added high-latitude probes. **S14** applied its latitude-dependent access and a separate scheduling factor of 0.90 (range 0.80–0.95). The HTML uses the same design idea with a different algorithm. It counts at least one geometric opportunity per cell, without requiring meter-class scale at that opportunity, target scheduling, archive availability, slews, terrain lighting or data capacity. [Explorer access statistics][code-access] · [Simulation report, S4][sim-s4] · [Simulation report, S14][sim-s14]

## 6. Join both phases into an indicative pair count

### 6.1 Decide what limits each point in the camera mosaic

1. Each covered sample already has its own range and emission angle. Recompute $E_{\min}$ and its equivalent $D_{\rm flash}$ at that range.
2. Take the largest of the three size requirements:
   $$D_{\rm lim}=\max(D_{\rm flash},D_{\rm conf},D_{\rm before}).$$
   Below any one of those cuts, the simplified model loses the pair.
3. Label the limiting mechanism. The flash limit wins if it is strictly above both image limits. Otherwise the archive gets the label only if $D_{\rm before}>1.005\,D_{\rm conf}$. Within that tolerance the display calls it **camera-limited**. The numerical calculation still uses the larger diameter.
4. At reset the maximum is **3.150 m** everywhere covered. The archive is 0.031% above the new-image cutoff, so the display rightly labels the tie camera-limited under its rule. The separate flash-panel badge compares only the flash and new-image cutoffs. Read the pair-panel label when comparing all three.
5. The fractions labeled **camera / archive / flash** are shares of *covered area*. They are computed by adding the cap weights for each label and dividing by the total weight of covered cells. They give no direct fraction of pairs produced by each area.
6. If the lowest sampled cutoff anywhere in the footprint falls below 3 m the page flags **extrapolated below 3 m**. At 3–10 m the crater population is already extrapolated from the 10 m normalization.

At the reset values an improvement in flash sensitivity alone has little leverage on this calculation. The imager and archive already impose the larger diameter. [Explorer limiter and footprint aggregation][code-yield] · [Explorer readout tooltips][code-readouts]

### 6.2 Convert a diameter cutoff into relative abundance

The size-frequency distribution is **cumulative**. $N(\ge D)$ counts all new craters at or above $D$.

1. Anchor the whole-Moon rate at $N_{10}=184$ new craters per year with $D\ge10$ m. S6 and S14 attribute the estimate of $184\pm46$ to Speyerer et al.'s LRO results as re-derived by Cheng and Scolnic.
2. Scale to any other diameter with $N(\ge D)=N_{10}(D/10\ \mathrm m)^{-s}$. At reset, $s=3.25$ and the dimensionless abundance at 3.15 m is **42.71 times** the rate above 10 m.
3. The **New craters ≥ D_conf** readout uses $D_{\rm conf}$ from the new image alone. It gives roughly 7,866/yr on the whole Moon at reset. Evaluating the law at the combined 3.150 m floor gives roughly 7,858/yr. Neither count has been screened by observed area, detection or operations.
4. The slope slider uses one power law over the entire diameter range. Every slope has the same normalization at 10 m, so bigger $s$ raises the count below 10 m and lowers it above 10 m.

| Cumulative slope $s$ | Basis shown in the explorer | Extrapolated whole-Moon craters ≥3 m per year |
|---|---|---:|
| 2.5 | Fit to a 34-crater, 3–16 m southern subset as described in the UI, with stated uncertainty ±0.4 | 3,733 |
| 3.1 | Approximate Neukum production-function comparison | 7,687 |
| 3.25 | LETO proposal nominal, with 2.8–3.6 used in its Monte Carlo | 9,208 |
| 4.6 | Steep slope reported for fresh craters in the 10–20 m interval | 46,780 |

Speyerer et al. identified **222 new craters in their temporal dataset**. The 17 objects and the inferred annual rate in the explorer refer to the normalization above 10 m, a narrower statistic. The alternative slopes come from different size ranges and selection rules. Applying the endpoint slopes at 3 m gives a **12.5×** span in rate at a fixed anchor, a wider span than the UI's informal “about a factor of 2 either way” note. The explorer holds 184 fixed and never propagates the ±46 uncertainty. [Explorer population controls and equation][code-pop] · [Simulation report, S6 and S14][sim-s14] · [Speyerer et al.][speyerer] · [LROC catalogue][lroc-catalog] · [Neukum et al.][neukum] · [Small-crater slope comparison][slope-comparison] · [Cheng and Scolnic bibliographic record][cheng-record]

### 6.3 Estimate how often an unrelated crater spoils the match

1. Use the local $D_{\rm lim}$ as the cutoff for the unrelated crater. Divide its whole-Moon rate by $A_{\rm Moon}=3.793\times10^7$ km² to get a uniform local rate per km² per year.
2. Set the search area to a **circle** of radius $a_{95}$, the local localization semi-major axis. At the edge, $\pi a_{95}^2=5.165$ km². The true projected Gaussian ellipse there would have semi-axes 1.282 and 0.636 km, or about 2.56 km². The circle is a simple conservative enlargement for the association calculation.
3. Multiply the local rate by the area and the archival interval, 20 years at reset. The expected number in the search region is
   $$\Lambda_{\rm chance}=\frac{184}{3.793\times10^7\ \mathrm{km}^2}(D_{\rm lim}/10\ \mathrm m)^{-s}\,\pi a_{95}^2\,t_{\rm archive}.$$
4. Assume unrelated events are Poisson in space and time. The probability of zero is $e^{-\Lambda_{\rm chance}}$. The probability of one or more is $1-e^{-\Lambda_{\rm chance}}$. A genuine pair survives this test only if there is zero unrelated candidate.
5. At the edge $\Lambda_{\rm chance}=0.021402$, so the ambiguity probability is **2.117%**. At nadir it is **0.401%**. The hard diameter floor is the same in both places at reset. The search area is what increases the edge probability.
6. The readout labeled **Pairs lost to chance craters** is the area-weighted mean of the local ambiguity probabilities over the covered footprint, **0.929%** at reset. When the diameter cutoff varies between sampled cells, the actual index loss is weighted by abundance as well. The two percentages coincide at reset because the cutoff is constant.

The chance model uses a uniform rate, a fixed archive age and a sharp candidate cutoff. It models loss of otherwise valid associations. False accepted pairs, where the real crater goes unconfirmed and an unrelated one is incorrectly accepted, require another calculation. S14 modeled that case and reported 0.7% for its nominal scenario. The explorer's 2.117% edge probability and 5% screening limit address a different quantity from the SRR's 1% cap on false accepted pairs. [Explorer chance-crater code][code-yield] · [Simulation report, S14 association][sim-s14] · [LETO SRR, MR-002 and MR-011][srr]

### 6.4 Add each covered sample's contribution

1. Start with each sample's cap-area weight $w_i$.
2. Multiply it by the relative abundance $(D_{{\rm lim},i}/10\ \mathrm m)^{-s}$.
3. Multiply by the probability of zero unrelated candidates, $e^{-\Lambda_i}$.
4. Sum only over samples under the mosaic. This gives the code's raw index $Q$:
   $$Q=\sum_{i\in\mathrm{covered}} w_i\left(D_{{\rm lim},i}/10\ \mathrm m\right)^{-s}e^{-\Lambda_i}.$$
5. For the sample from §2.4, the flash implies 2.536 m, the combined cutoff is 3.150 m, and the local error radius is 0.6513 km. Its keep probability is 0.994493, so its raw contribution is $0.0002184403\times42.7062\times0.994493=0.0092774$.
6. At reset, $Q=\mathbf{41.50783}$. With the chance factor omitted it would be $0.981052\times42.7062=\mathbf{41.89697}$. The **covered-sample sum already includes mosaic coverage**.

The area weights integrate a relative rate over the cap. They are neither the probability of detecting a flash nor a count of craters by themselves. [Explorer yield integration][code-yield]

### 6.5 Multiply by area, observing time, imaging access and calibration

The browser evaluates

$$Y_{\rm index}=K\,Q\,F_{\rm cap}\,k_{\rm dark}\,f_{\rm avail}\,T_{\rm watch}\,f_{\rm access}.$$

| Factor | Reset value | Job in the equation |
|---|---:|---|
| $Q$ | 41.50782575 | Mosaic, crater abundance and chance of an unambiguous match |
| $F_{\rm cap}$ | 0.15008527 | Convert cap fraction to fraction of the Moon |
| $k_{\rm dark}$ | 0.43853331 | Account for dark and usable viewing time |
| $f_{\rm avail}$ | 0.70 | Account for observing duty within that time |
| $T_{\rm watch}$ | 2.5 years | Accumulate flashes over the monitoring campaign |
| $f_{\rm access}$ | 0.93969262 | Apply the global area fraction with phase-2 access |
| Product before $K$ | **4.40744000** | Model product at the reset settings |
| $K$ | **46.74388308** | Chosen as $210/4.40744000$ |
| Final index | **210** | Nominal proposal median by construction |

The program computes $K$ once at startup with the reset configuration, including the default archive settings and slope. It leaves $K$ fixed while you move the sliders. The 184/yr empirical anchor enters the chance term and the population readout. The overall pair equation is normalized by $K$, so multiplying its result by 184 would double-count the normalization. The headline percentage is the change relative to 210. The pair bar marks 30 minimum, 80 full and 240 stretch from the proposal's science cases. The index has no probability distribution for crossing any of those thresholds. [Explorer pair equation, calibration and headline][code-rollup] · [Simulation report, S14 Tables 10 and 12][sim-s14] · [LETO SRR, MO-001 and MR-001][srr]

### 6.6 What originally produced the 210 anchor?

The proposal's **S14** result is a separate simulation with this sequence.

1. Draw a population of 400,000 modeled impacts. The energy power law is set to reproduce the assumed cumulative crater-size slope. Add scatter in diameter at fixed flash energy and a log-uniform 0.03–1 s flash duration.
2. Draw range, latitude and earthshine jointly from the S13 observing opportunities. S13 coupled an S1 observing run to an earthshine radiometry model for the near side, using Glenar et al. as the broadband flux reference.
3. Interpolate case-specific detection probabilities from S10 with energy, range, duration and background. Apply the smooth crater-confirmation probability, latitude-dependent S4 access and a scheduling factor.
4. Apply availability, localization acceptance, a suitable-before-image factor and the modeled association rule. Count valid and false matches separately.
5. Run 4,000 uncertainty draws with the model's input ranges and Poisson count variation. The nominal detector case gives a **median of 210**, a **10th percentile of 117**, and about **98%** probability of at least 80 pairs in that particular scenario. The pessimistic detector case gives a median of **75** and about **43%** probability of at least 80.
6. S14's nominal-factors deterministic value was **294**. The 210 is a median over its uncertainty draws, so it needs no arithmetic agreement with that deterministic value.

This explains why both models can show the same reset number and still respond differently to changes. For example, S14 reported a nominal median ratio of 1.7 between 150 and 300 km imaging using its recorded assumptions. In the HTML, default archive GSD imposes a hard 3.15 m floor at 150 km and keeps the index at 210. The HTML also has no direct inputs for detection probabilities, crater scatter, registration success, before-image availability or the probability that a launch or observation meets the proposed science count. [Simulation report, S4, S10, S13 and S14][sim-s14] · [Archived joint-model code][joint-code] · [Glenar et al., earthshine][earthshine]

## 7. Calculate the maneuvers and mass

### 7.1 Capture into the high orbit

1. Pick lunar arrival hyperbolic excess speed $v_\infty=0.8$ km/s. This is S9's design case.
2. Assume periapsis is at the radius of the proposed high circular orbit, 4,737.4 km. From two-body energy the approach speed there is $v_{\rm hyp}=\sqrt{v_\infty^2+2\mu/r_1}=1.646155$ km/s.
3. The desired circular speed is $1.017307$ km/s. Subtract to get **628.85 m/s** of braking.
4. The calculation assumes an instantaneous tangential burn with compatible arrival orientation. It uses no launch-provider departure state, arrival epoch or plane-change cost. S9 examined other arrival speeds and split capture cases, while the browser keeps this arrival speed fixed. [Explorer capture formula][code-transfer] · [Simulation report, S9][sim-s9]

### 7.2 Lower the orbit with two tangential burns

1. Put the apoapsis of a transfer ellipse at $r_1$ and periapsis at $r_2$. Its semi-major axis is $a_t=(r_1+r_2)/2=3387.4$ km.
2. Use the vis-viva equation $v_t=\sqrt{\mu(2/r-1/a_t)}$ at each end.
3. At the high end the circular speed is 1.017307 km/s and the transfer speed is 0.788964 km/s. Brake by **228.34 m/s**.
4. At the low end the transfer speed is 1.834513 km/s and the circular speed is 1.551258 km/s. Brake another **283.26 m/s**.
5. Add the magnitudes for **511.60 m/s**. Half the transfer ellipse period is $\pi\sqrt{a_t^3/\mu}=147.43$ min, about 2 h 27 min. The model computes this time internally.
6. The method assumes coplanar circular endpoint orbits, two impulsive burns and central gravity. If you set a higher second orbit, the code sums the same magnitudes with the transfer reversed.

The saved short GMAT lowering check returned 511.35 m/s under its recorded setup. The agreement supports the ideal lowering calculation. It provides no multi-year station-keeping result. [Explorer Hohmann formula][code-transfer] · [Simulation report, S20][sim-gmat] · [GMAT model assumptions][gmat]

### 7.3 Add maintenance and margin

1. Multiply **30 m/s/year** by 2.5 monitoring years to get **75 m/s**. S2 estimated 0–9 m/s/year at 3,000 km, varying with plane orientation, using lunar point-mass/J2 gravity, a simplified Earth perturbation and an ideal correction rule. The proposal set a larger design allocation.
2. Add **184 m/s** as a fixed other/margin term. S8's baseline includes 15 m/s of low-orbit keeping, 40 m/s of corrections/disposal and about 10% margin on the pre-margin total. Those published components add roughly 182 m/s to the three main terms. The HTML uses 184 m/s as a fixed entry, yielding a total close to 1.4 km/s. The HTML keeps 184 constant and does not scale it with imaging duration, orbit altitude or total Δv.
3. Add capture, lowering, maintenance and margin: $628.85+511.60+75+184=\mathbf{1399.45\ \mathrm{m/s}}$.

The HTML has no controller, lunar harmonics, third-body force model, navigation or execution errors. Its 30 m/s/year is the same for every high orbit. The separate S3 ellipse screen and GMAT tests explore some dynamics and must be read on their own assumptions. The outer altitudes in the browser are simply allowed slider values. [Explorer Δv roll-up][code-rollup] · [Simulation report, S2/S3][sim-s2] · [Simulation report, S8 and S20][sim-s8]

### 7.4 Update dry mass when the optics change

1. Start at **118 kg**, the proposal's S15 dry-mass baseline with its allocated maturity margins.
2. An event head is **0.9 kg** for aperture up to 25 mm. Above 25 mm, its mass is $0.9(A_1/25\ \mathrm{mm})^2$. The exponent and transition are the explorer's rough rule for large optics. At reset six heads weigh 5.4 kg.
3. The imager mass is $12.1(A_2/200\ \mathrm{mm})^{2.5}$ kg. At reset that is 12.1 kg. The exponent is a rough telescope scaling in the HTML. Neither an optics design nor a fit dataset for it appears in the checkout.
4. Replace the baseline allocations with the current values:
   $$m_{\rm dry}=118+(n_{\rm heads}m_{\rm head}-6\times0.9)+(m_{\rm imager}-12.1)\ \mathrm{kg}.$$
   The reset adjustments cancel. The program flags the mass as rough if a head uses the above-25-mm rule or the imager aperture differs from 200 mm.
5. Camera changes adjust these masses only. The calculation makes no corresponding changes to spacecraft structure, tank volume, power, thermal or data budgets.

The 0.9 kg uses the proposal's event-head allocation, and 12.1 kg matches the older TriScape200 datasheet. These mass laws are separate from the cubic **volume** scaling in SRR Appendix A. [Explorer camera mass functions and roll-up][code-snr] · [Simulation report, S15][sim-s15] · [Older TriScape200 datasheet][triscape-old] · [LETO SRR, Appendix A/B][srr]

### 7.5 Use the rocket equation

1. Choose a single $I_{\rm sp}$ for all maneuvers. The options are 300 s, 315 s or 220 s. At 300 s the effective exhaust speed is $g_0 I_{\rm sp}=2941.995$ m/s.
2. Compute the wet-to-dry ratio $\exp[\Delta v/(g_0 I_{\rm sp})]$. At reset it is approximately 1.6091.
3. Multiply by 118 kg to get **189.87 kg**, including **71.87 kg** ideal propellant. The same inputs give **185.62 kg** at 315 s and **225.73 kg** at 220 s.

The 200 kg default optimizer limit is a rideshare-class comparison to NASA's Lunar Trailblazer. The LETO launch-provider allowance is a separate interface input. The SRR Appendix B takes its 118.1 kg maturity-margin subtotal to 141.7 kg dry with a separate 20% system margin and then to **229.8 kg** wet with the propellant/residual allowance. Use the mass case whose margin policy you mean to assess. [Explorer mass roll-up and limit][code-rollup] · [NASA Lunar Trailblazer reference][trailblazer] · [LETO SRR, Appendix B][srr]

## 8. Read the plots, checks and optimizer

### 8.1 What each view actually computes

| View | What the display shows | How it is produced |
|---|---|---|
| Orbit drawing | Ideal polar circles, the monitor cap and mosaic, and the imager steering swath | Two points advance by their circular periods. The sphere rotates with the sidereal day, and the drawn Sun is fixed at the selected initial plane angle in the equatorial plane. The maria and shading are illustrative. The drawing illustrates circular motion at the current settings. |
| Ground view | Edge localization, limiting crater or radial ground pixel size at each covered part of the cap | The radial coordinate on the map is proportional to $R\lambda$. Each color reads the cap sample fields already calculated. White outlines are drawn by sampling rectangular camera boundaries and clipping them to the angular cap. The numerical coverage comes from the sample mask. |
| Imager frame | Frame outline, centered nadir and edge 95% flash ellipses, crater pixel insets | It draws the geometry from §4.5. The new-image and archive pixel insets show scale using a stylized crater. The panel uses simplified geometry and illustrative pixel shading. |
| Coverage | First-access day map, latitude profile and cumulative area | Derived from the 2° cell times in §5. The access readouts may briefly show the previous map while recomputing after slider changes. |
| Trade curves, left | Monitoring watched share with current mosaic and with a perfectly filled cap, and edge localization | 39 altitude points from 500 to 10,000 km with the other relevant monitor settings held fixed. The plotted mosaic uses a 24 × 48 cap grid. Head-count annotations sample the same coarser grid at selected altitudes. |
| Trade curves, right | $D_{\rm conf}$, $D_{\rm before}$ and indicative pairs versus imaging altitude | 49 points from 30 to 1,000 km. It recalculates the nadir confirmation size and yield while **holding the current access fraction fixed**. Exposure, SNR, mass and feasibility require changing the slider. |
| Limits & checks | Comparison of modeled values with enabled constraints | The checks affect the optimizer. Manual sliders can enter regions that violate a limit. |

The plotted right-hand pair curve isolates the pixel-scale trade. Moving the altitude slider also recomputes access and the other outputs. A curve crossing the 30- or 80-pair line gives no additional verification. [Explorer drawing and charts][code-plots] · [Explorer sweep functions][code-sweeps] · [Explorer tab wiring][code-tabs]

### 8.2 Go through the nine default checks

| Check | Reset value | Default limit | Basis |
|---|---:|---:|---|
| Edge 95% localization semi-major axis | 1.282 km | ≤1.3 km | Proposal D04 and SRR MR-006 target, marked TBR in SRR |
| Centered one-frame margin | 2.456× | ≥1.0× | Explorer one-frame screen |
| Imager SNR at minimum Sun elevation | 16.04 | ≥10 | Assumed. S8 estimated roughly 15–20 in its lighting case |
| Airy radius relative to GSD | 1.322× | ≤1.5× | Explorer optics criterion |
| Event-camera drift in one flash decay time | 0.0409 px | ≤1.0 px | Explorer trigger-group criterion, with S10 drift reference ≈0.41 px/s |
| Event-camera head count | 6 | ≤15 | Largest mosaic studied in the proposal comparison |
| Wet mass | 189.87 kg | ≤200 kg | Lunar Trailblazer analogy, assumed limit |
| Imaging altitude | 300 km | ≥150 km | Proposal lower-altitude fallback case |
| Chance of an unrelated candidate at the edge | 2.117% | ≤5% | Explorer assumption for ambiguity, separate from false-pair fraction |

A margin is the distance to the limit divided by the magnitude of that limit, with positive for a pass. For a maximum it is $(L-x)/|L|$ and for a minimum $(x-L)/|L|$. The optimizer marks an enabled, satisfied check with margin below 2% as **binding**. The reset case satisfies all nine checks. It has no explicit GSD maximum, flash-detection probability minimum, latitude-band watch requirement or access minimum in this list. For instance, 500 km imaging can pass all nine with a 1.50 m nadir GSD. [Explorer constraints and normalized margins][code-limits] · [LETO SRR requirements][srr]

### 8.3 Follow the optimizer's choices

1. **Choose free inputs.** By default it moves only monitoring altitude, focal length, f-number, the two head counts, and imaging altitude. The other sliders are locked for optimization. If you unlock them, the optimizer can also change assumptions such as crater slope and archive age. Those are useful scenario inputs to fix when comparing hardware.
2. **Map each free value to a bounded interval.** The internal coordinate is between 0 and 1. Linear sliders snap to the UI increment. The three error sliders use logarithmic coordinates. Camera orientation is evaluated as **Auto**. Segmented decay and propulsion choices, and the optional detector profile, are outside the search.
3. **Score the initial configuration and sample candidate designs.** A fixed seed shifts a Halton sequence, which spreads trial points across the slider ranges. It samples about 300–600 points, with a grid-size cap in one dimension.
4. **Screen quickly.** Each distinct design first uses a 24 × 48 cap grid and $f_{\rm access}=1$. This is an upper bound on its score *for that coarse grid*. Constraints are independent of access in this model. For feasible candidates whose upper bound is still competitive, the code computes and caches the actual access fraction. It prunes an upper bound more than about 0.5% below the comparison score.
5. **Rank candidates.** Feasible beats infeasible. Among infeasible designs it minimizes the sum of normalized violations, each capped at 10, then prefers larger screening yield. Among feasible designs it prefers yield. Within about 0.5% of one another it prefers the lighter spacecraft, then the smaller move in normalized slider coordinates.
6. **Refine locally.** From up to six promising starts, or three with more than eight free dimensions, it changes one coordinate at a time. It starts with the whole slider span and progressively halves the range, stopping when the gain is small within a pass or the refinements reach the slider resolution. The search returns progress in short UI batches, with a nominal 60 s time cap.
7. **Recompute the winner.** The full cap grid and real modeled access are calculated for the best design the search found. The coarse-to-fine difference can move the displayed score. The algorithm is a sampled search, so **Optimum found** means it found a feasible best candidate in that search.
8. **Read a concrete run.** My default search completed in 2,391 unique evaluations. It moved $h_1$ to **3,050 km** and changed three along-track heads to **four**, leaving two across-track. It returned **214.67 indicative pairs**, **192.99 kg**, and **1.2990 km** edge localization with that constraint binding. The exact number of evaluations completed can depend on the time cap on another machine.

The small gain is understandable from the reset geometry. It fills the cap more completely and moves the monitor a little higher, while the image and archive floor stays 3.15 m. There is less than 2 m of modeled localization margin left in that candidate. [Explorer optimizer, slider bounds and scoring][code-opt] · [Explorer optimizer result display][code-opt-ui]

### 8.4 Follow the optional event-simulator button

1. The button takes the **current edge threshold** and sends the monitor altitude, focal length, f-number, decay time, threshold rounded to the nearest joule, edge range rounded to 0.1 km and selected profile to a local **/api/flash_check** endpoint. At reset that is roughly **19,828 J at 3,733.8 km**.
2. The front end expects detections and trial counts at **0.5×, 1× and 2×** the test energy, a reported lower 95% bound at 1×, false triggers and scene metadata. It displays the server's verdict. The server supplies the trial design and verdict rules.
3. **IMX636 measured** is a whole-scene simulator profile based on the project's reading of McReynolds et al.'s 2025 results, with additional modeled sensor behavior. **S10 nominal** is the concept-screen profile behind the reference energies. The profile switch applies only to the optional test.
4. The standalone HTML can compute all preceding results without the local server. Its help text points to **analysis/orbit_trade_explorer/serve.py**, which is absent from the checked-out repository tree. The separate event-stream simulator and its profiles are present. The checkout let me trace the request and response fields in the HTML. A bridge run requires the original server script.

For the upstream S10 calculation, the mechanics are straightforward to follow in order. Sample photons and dark current on a 0.5 ms grid. Spread an exponential-decay flash over a 4 × 4 pixel patch with a Gaussian PSF, then filter current through a low-light photoreceptor and emit events when log intensity crosses a threshold. Add simulated background activity. Count events in sliding 2 × 2 and 3 × 3 neighborhoods over 0.05–2 s, with at least three participating pixels and thresholds set from a modeled false-trigger budget. Repeat at each energy, decay and background for 40 trials. S10's nominal parameters include a log-contrast threshold of 0.25, 1 fA dark current, a 1 ms reference response and 0.3 background events per pixel per second. The 1 ms response assumption uses a reported latency as a proxy for the time constant. It is sensitive to the unpublished light step size. The hard threshold in §3.3 condenses all this evidence into three reference numbers. [Explorer bridge wiring][code-bridge] · [Simulation report, S10][sim-s10] · [Event-stream simulator methods and profiles][eventsim] · [Team sensor trade][sensor-trade] · [McReynolds et al. 2024][mc24] · [McReynolds et al. 2025][mc25]

## 9. Change one input at a time

Reset between rows unless a row gives two changes. The values below come from the full browser calculations.

| Change from reset | Indicative pairs | What caused the movement |
|---|---:|---|
| Monitor at 2,000 km | 122.3 | Edge position improves to 0.948 km, but the monitored cap shrinks |
| Monitor at 5,000 km | 187.9 | Wider cap, with edge localization worse at 1.949 km and the flash cutoff rising to a 3.63 m equivalent crater |
| 25 mm monitor lens, still six heads | 94.6 | Better light collection, smaller fields of view and a less complete mosaic |
| 25 mm lens, 15 heads | 214.3 | Coverage is recovered, and the modeled wet mass of 202.91 kg exceeds the 200 kg screen |
| Decay of 0.3 s | 192.0 | The flash cutoff becomes limiting in part of the footprint |
| Decay of 1 s | 81.1 | The edge flash cutoff rises to a 4.51 m equivalent crater |
| Imager down to 150 km | 210.0 | 0.450 m/pixel in the new image, with the default archive holding the cutoff at 3.15 m |
| Imager at 150 km and archive GSD of 0.40 m | 384.8 | A smaller archive floor lets the flash cutoff dominate below 3 m, where the model flags extrapolation |
| Imager up to 500 km | 40.3 | Nadir GSD grows to 1.50 m/pixel and the new-image crater cutoff grows to 5.25 m |
| Archive GSD of 1.50 m | 40.2 | The before-image alone imposes a 5.25 m cutoff |
| Cumulative crater slope $s=2.5$ | 88.8 | Fewer small craters extrapolated from the 10 m anchor |
| Cumulative crater slope $s=4.6$ | 964.6 | Many more small craters, with the 5% ambiguity screen now violated |
| 5–20° solar elevation window | 222.6 | Access increases to 99.60%, with the lowest-Sun SNR falling to 8.10 and violating its screen |

The useful break point for the default camera is about **300.09 km**, where the nadir new-image GSD equals the 0.90 m archive input. Below it, further lowering can still change access, exposure, frame size and Δv. While the archive controls the floor, the diameter term stays flat as altitude decreases. [Explorer physics and integration][code-img] · [Explorer yield][code-yield]

## 10. Check the result against the SRR

| SRR question | Evidence from this explorer | Evidence needed for the requirement |
|---|---|---|
| MR-001. At least 30 verified pairs | Index compares configurations on the same 210 normalization | Selected-population yield and its uncertainty under the final observing plan |
| MR-002 and MR-011. False accepted pairs ≤1% and unique association | Modeled risk of an unrelated crater in the search circle | Correct and false accepted pairs from a validation of the association rule |
| MR-003. At least 306 h/year per 10° latitude band | Approximate whole-Moon average | Per-band monitoring exposure including the poles |
| MR-004 and MR-005. ≥90% detection in the specified flash class and <1 false detection/hour | Three fixed energy references and a flash-smear check | Sensor and trigger detection probability and false-alarm evidence under mission backgrounds |
| MR-006 to MR-008. Localization, timing and energy accuracy | Simplified position ellipse | Full error budgets and timed, calibrated sensor results |
| MR-009 and MR-010. Image located sites between 66°S and 66°N with meter-class scale and resolve new 3.15 m craters, TBR | Nadir GSD, frame fit, geometric access and a sharp pixel-count cutoff | Target-by-target scale and access, real before-image suitability and end-to-end detection |
| SYS-003 and SYS-004. Imaging capacity and launch integration | Frame fit, wet mass estimate and a 200 kg comparison | Acquisition and data budget for the 880-site sizing case and the launch-provider constraints |

The SRR's Appendix C power case uses **260 km** for imaging. Its Appendix B forward mass case uses **229.8 kg**. The browser retains the historical **300 km and 190 kg** trade case. [LETO SRR, requirements and Appendix B/C][srr] · [Simulation report, version notes][sim]

## Source inventory

| Source | What it supports here |
|---|---|
| [Committed explorer][explorer] and [duplicate in Payload][payload-copy] | Direct authority for slider defaults, formulas, constraints, what gets plotted and what happens when inputs change. The two blobs have identical content. |
| [Proposal simulation report][sim] | Monitoring and head count (S1/S5), orbit and capture (S2/S3/S9/S20), imaging access (S4), rates and priors (S6/S7), engineering budget (S8/S15), detector and background (S10/S13/S19), yield calibration (S14) and confirmation (S18). |
| [LETO SRR][srr] and [course concept brief][brief] | Mission objectives, thresholds, requirements, hardware analogy and recorded budgets. The brief gives the project context. |
| [NASA Moon Fact Sheet][moon] and [JPL][jpl] | Independent checks of lunar constants, and day and Julian-year conventions. |
| [Sony IMX636][imx], [McReynolds 2024][mc24], [McReynolds 2025][mc25] and [the LETO sensor trade][sensor-trade] | Hardware geometry and low-light sensor evidence underlying S10, S16 and the optional detector profile. |
| [Simera older TriScape200 datasheet][triscape-old], [Dual-Use listing][triscape-du] and [LROC instrument specifications][lroc-spec] | Pixel scale, camera variants, optics and mass. |
| [Speyerer et al. 2016][speyerer], [the LROC new-crater dataset][lroc-catalog], [Cheng and Scolnic 2026][cheng-record], [Neukum et al. 2001][neukum] and [small-crater slope comparison][slope-comparison] | Empirical counts, normalization attribution, slope comparisons and completeness limits. The crater-size distribution review cited by the simulation report is absent from this checkout. The exact subset and fitting recipe for the 2.5 marker and the derivation of the 17-count / $184\pm46$ normalization could not be reconstructed from the available sources. |
| [Sheward et al. 2025][sheward] and [S7][sim-s7] | Published matched impacts. S7 documents the study's rounded 3.15 m at 30 kJ, exponent 0.30 prior. |
| [Crater-injection report][crater-tests] and [real NAC pair study][real-craters] | Evidence for the confirmation threshold and its dependence on registration and crater appearance. |
| [Glenar et al.][earthshine] | Full-Earth irradiance basis for S13, inherited through the proposal runs. |
| [Explorer model assumptions][code-constants], [S2/S3][sim-s2], [GMAT assumptions][gmat] and [Lunar Trailblazer][trailblazer] | Provenance for analytical orbit mechanics, higher-fidelity trajectory checks and engineering allocations. The empirical dark-factor fit and aperture-to-mass exponents have no supporting fit data in this checkout. |

## Reproduce the headline numbers from the original code

From a directory containing the committed HTML, run this with Node.js. It loads the first script, which contains the calculation model, without starting the page or the detector integration.

~~~bash
node - <<'NODE'
const fs = require('node:fs')
const vm = require('node:vm')
const html = fs.readFileSync('orbit_trade_explorer.html', 'utf8')
const context = vm.createContext({})
const modelScript = html.match(/<script>([\s\S]*?)<\/script>/)[1]
vm.runInContext(modelScript, context)

const model = context.OTE
const result = model.compute()
console.table({
  watchedPercent: 100 * result.mon.watched,
  edgeErrorKm: result.mon.locEdge.semi95,
  edgeThresholdJ: result.mon.EminEdge,
  nadirGsdM: result.img.gsd,
  accessPercent: 100 * result.access.fraction,
  rawPairIndex: result.pairs.raw,
  calibrationK: model.K,
  indicativePairs: result.pairs.value,
  deltaV_Mps: result.sys.dvTotal,
  wetMassKg: result.sys.launchMass
})
NODE
~~~

For a slider trial, change the compute call to **model.compute({ h2: 150, archiveGsd: 0.4 })**. All other inputs come from the reset defaults. [Committed explorer model and exports][code-rollup]

[explorer]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/orbit_trade_explorer.html
[payload-copy]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/01_Payload/orbit_trade_explorer/orbit_trade_explorer.html
[commit]: https://github.com/jcnazareno/LETO/commit/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28
[srr]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/00_OrganizationalMatters/LETO_SystemRequirementsReport/LETO__SRR.pdf
[brief]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/00_OrganizationalMatters/LETO_ProjectDescription/Lunar%20Impact%20Flash%20Monitoring%20with%20Event%20Camera%20Concept%20Proposal.pdf
[sim]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/01_Payload/simulation_explorer/simulation.md
[code-constants]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/orbit_trade_explorer.html#L335-L387
[code-orbit]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/orbit_trade_explorer.html#L392-L428
[code-mosaic]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/orbit_trade_explorer.html#L428-L558
[code-watch]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/orbit_trade_explorer.html#L864-L902
[code-dark]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/orbit_trade_explorer.html#L428-L438
[code-flash]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/orbit_trade_explorer.html#L652-L667
[code-img]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/orbit_trade_explorer.html#L904-L943
[code-access]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/orbit_trade_explorer.html#L670-L794
[code-transfer]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/orbit_trade_explorer.html#L679-L689
[code-yield]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/orbit_trade_explorer.html#L796-L837
[code-snr]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/orbit_trade_explorer.html#L840-L852
[code-rollup]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/orbit_trade_explorer.html#L945-L1063
[code-readouts]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/orbit_trade_explorer.html#L2577-L2648
[code-pop]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/orbit_trade_explorer.html#L2506-L2535
[code-plots]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/orbit_trade_explorer.html#L1999-L2420
[code-sweeps]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/orbit_trade_explorer.html#L1004-L1039
[code-tabs]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/orbit_trade_explorer.html#L2894-L2939
[code-limits]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/orbit_trade_explorer.html#L977-L1002
[code-opt]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/orbit_trade_explorer.html#L1078-L1331
[code-opt-ui]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/orbit_trade_explorer.html#L3066-L3122
[code-bridge]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/orbit_trade_explorer.html#L2994-L3064
[sim-s1]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/01_Payload/simulation_explorer/simulation.md#L50-L88
[sim-s2]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/01_Payload/simulation_explorer/simulation.md#L89-L135
[sim-s4]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/01_Payload/simulation_explorer/simulation.md#L136-L177
[sim-s7]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/01_Payload/simulation_explorer/simulation.md#L255-L283
[sim-s8]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/01_Payload/simulation_explorer/simulation.md#L284-L327
[sim-s9]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/01_Payload/simulation_explorer/simulation.md#L328-L349
[sim-s10]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/01_Payload/simulation_explorer/simulation.md#L350-L437
[sim-s14]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/01_Payload/simulation_explorer/simulation.md#L498-L587
[sim-s15]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/01_Payload/simulation_explorer/simulation.md#L588-L629
[sim-gmat]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/01_Payload/simulation_explorer/simulation.md#L806-L820
[crater-tests]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/09_MissionAnalysis/supporting_studies/outputs/crater_test/crater_test_results.md
[real-craters]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/09_MissionAnalysis/supporting_studies/outputs/lroc_lola_update/lroc_lola_update.md
[joint-code]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/09_MissionAnalysis/supporting_studies/analysis/flash_crater_models/joint_model.py
[gmat]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/09_MissionAnalysis/gmat_lunar_setup/outputs/ASSUMPTIONS.md
[eventsim]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/01_Payload/event_stream_simulator/analysis/event_stream_sim/README.md
[sensor-trade]: https://github.com/jcnazareno/LETO/blob/edc20231cf8e94190b1d8c65bcfdc20f7d7b1e28/02_SubSystems/01_Payload/sensor_trade/sensor_trade.md
[moon]: https://nssdc.gsfc.nasa.gov/planetary/factsheet/moonfact.html
[jpl]: https://ssd.jpl.nasa.gov/astro_par.html
[imx]: https://www.sony-semicon.com/en/news/2021/2021090901.html
[triscape-old]: https://satcatalog.s3.amazonaws.com/components/771/SatCatalog_-_Simera_Sense_-_TriScape200_-_Datasheet.pdf#page=12
[triscape-du]: https://simera-sense.com/products/triscape200-dual-use/
[lroc-spec]: https://lroc.im-ldi.com/about/specs
[lroc-catalog]: https://data.lroc.im-ldi.com/lroc/view_rdr/SHAPEFILE_GLOBAL_NEW_CRATERS
[speyerer]: https://doi.org/10.1038/nature19829
[cheng-record]: https://arxiv.org/abs/2609.22044
[neukum]: https://doi.org/10.1023/A:1011989004263
[slope-comparison]: https://doi.org/10.3847/PSJ/AC9130
[sheward]: https://doi.org/10.1051/0004-6361/202555481
[earthshine]: https://arxiv.org/abs/1904.00236
[mc24]: https://arxiv.org/abs/2404.07656
[mc25]: https://amostech.com/TechnicalPapers/2025/SDA_Systems-and-Instrumentation/McReynolds1.pdf
[trailblazer]: https://science.nasa.gov/mission/lunar-trailblazer/lunar-trailblazer-mission/
