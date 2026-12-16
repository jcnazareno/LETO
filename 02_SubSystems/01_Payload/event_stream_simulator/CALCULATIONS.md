# Event-stream simulator calculations

## 1. Assumptions

The simulator asks whether one camera head can detect a lunar flash and recover its emitted **600–900 nm light energy** from changes in pixel brightness. The input is already optical energy in joules. Converting impactor kinetic energy to light, predicting crater diameter and estimating mission yield lie outside this calculation.

| Quantity | Baseline assumption | Consequence for interpretation |
|---|---|---|
| Observation | One 320 × 180 crop of a 1280 × 720 IMX636, 20 s, 8 injected flashes. Six heads enter the survey concept and alarm budget. | Injection frequency is a test choice. Each crop samples 1/96 of the array area. |
| Geometry | Circular polar orbit at 3,000 km, rotating spherical Moon of radius 1,737.4 km. Fixed sub-Earth direction, no libration. | Terrain affects shading and solar shadows. Range and occultation use the sphere. |
| Pointing | Independent Gaussian jitter on two axes, 0.2 arcsec rms each, 0.5 s correlation time. | The scene samples this motion every 50 ms. Rapid disturbances are only partly resolved. |
| Surface | WAC 643 nm texture represents the whole band. Mean reflectance 0.13. LOLA slopes, mid-run view direction, no Earth-cast shadows. | Missing albedo takes the mean. Missing heights take zero locally and cannot raise the distant horizon. Check scene coverage near gaps and beyond ±70°. |
| Optics | 16 mm f/1, transmission 0.6, effective quantum efficiency 0.5 at 750 nm, Gaussian point-spread function (PSF) of width 0.5 px rms. | A single photon energy replaces spectral integration. A point and a resolved surface have different off-axis gains. |
| Flash | Uniform emission into $2\pi$ sr, 2 ms rise, selected decay, 4 s normalization interval, constant image velocity per flash. | Energy is assigned to the finite profile. Long tails beyond the cutoff contribute nothing. |
| Sensor | IMX636 low-light inputs from one unit combined with assumed pixel variation, loss, dead time and noise. IMX646 timing is a surrogate. | A profile comparison alone cannot establish flight performance or select a sensor. |
| Radiation | Two quiet CRaTER days per epoch, straight tracks, assumed 3 µm sensitive layer. Solar particle cases are parametric. | Charge collection and straggling are uncertain. Electronics upsets and persistent damage are outside the model. |
| Readout | Crop receives its area fraction of a shared throughput. Optional on-chip filters are simplified and off by default. | Activity outside the crop, the physical data link and processor scheduling are unresolved. |
| Trigger | Independent-pixel S10 null model with an assumed texture component. Background maps come from simulated truth. | Errors can be injected, but the code does not infer a background map from events. Correlated noise and hot pixels can violate the alarm model. |
| Energy | Estimated pixel contrasts and background have calibration errors. A regression learned on flat scenes corrects the raw estimate. | Check censoring, training limits and the calibration tag before comparing energies. |

These are study settings. For a particular run use its `_truth.json` configuration, the profile source and uncertainty fields, and the [dated results](outputs/event_stream_sim.md). Detection and energy recovery inform MR-004 and MR-008 respectively. The simulation alone cannot verify array-wide false alarms, absolute calibration or flash–crater association.

## 2. Package map

Paths below start in [analysis/event_stream_sim/](analysis/event_stream_sim/) unless indicated. The [setup guide](analysis/event_stream_sim/README.md) lists dependencies, input locations and commands.

| File or directory | Responsibility |
|---|---|
| [run_sim.py](analysis/event_stream_sim/run_sim.py) | CLI for `run`, `compare`, `profiles`, `calibrate` and `export-v2e`. Builds the scene and injections, runs the sensor, then detects and saves. |
| [profiles/](analysis/event_stream_sim/profiles/) and [eventsim/profiles.py](analysis/event_stream_sim/eventsim/profiles.py) | Load `environment.json`, `optics_{16mm,25mm}_f1.json` and `sensor_imx636.json` or `sensor_imx646.json`. IMX636 variants include `s10nominal` and `m636s10` for reproduction, plus `pessimistic`, `tuned` and `warm`. |
| [eventsim/sim.py](analysis/event_stream_sim/eventsim/sim.py) | `Simulation` owns the pixel population, injections, time chunks, trigger maps, detections and summary. `__init__.py` marks the package. |
| [geometry.py](analysis/event_stream_sim/eventsim/geometry.py), [lunar_maps.py](analysis/event_stream_sim/eventsim/lunar_maps.py) | Camera frames and projections, map sampling, terrain normals and horizon. |
| [radiometry.py](analysis/event_stream_sim/eventsim/radiometry.py), [scenes.py](analysis/event_stream_sim/eventsim/scenes.py), [stars.py](analysis/event_stream_sim/eventsim/stars.py) | Convert optical inputs to electron rates, render maps or flat test fields and add sky sources. |
| [particles.py](analysis/event_stream_sim/eventsim/particles.py), [derive_crater_particles.py](analysis/event_stream_sim/derive_crater_particles.py) | Sample tracks and charges. The second script derives radiation inputs offline. |
| [pixel_kernel.py](analysis/event_stream_sim/eventsim/pixel_kernel.py), [readout.py](analysis/event_stream_sim/eventsim/readout.py) | Integrate the photoreceptor, generate signed events, queue and filter them. |
| [trigger.py](analysis/event_stream_sim/eventsim/trigger.py), [calibrate.py](analysis/event_stream_sim/eventsim/calibrate.py) | Compute thresholds, search windows, cluster, match, decode energy and train the correction. |
| [../flash_response/event_response.py](analysis/flash_response/event_response.py), [common.py](analysis/flash_response/common.py) | Original S10 patch study and shared constants/helpers. The full simulator reuses the null model. |
| [io_out.py](analysis/event_stream_sim/eventsim/io_out.py), [render.py](analysis/event_stream_sim/eventsim/render.py), [summarize.py](analysis/event_stream_sim/summarize.py), [build_page.py](analysis/event_stream_sim/build_page.py) | Save events and truth, make stills and videos, aggregate runs and package the interactive page. |
| [validate.py](analysis/event_stream_sim/validate.py), [onset_sweep.py](analysis/event_stream_sim/onset_sweep.py), [jitter_sweep.py](analysis/event_stream_sim/jitter_sweep.py), [pixel_sensitivity.py](analysis/event_stream_sim/pixel_sensitivity.py), [star_survey.py](analysis/event_stream_sim/star_survey.py), [star_runs.py](analysis/event_stream_sim/star_runs.py) | Validation, timing, pointing, pixel and sky studies. |
| `run_regenerate_2026-11-11.sh`, `run_regenerate_parallel_2026-11-11.sh`, `run_jitter_sweep_2026-11-11.sh`, `run_pixel_sensitivity_2026-11-17.sh`, `update_sensor_profiles_2026-11-04.py` | Dated batch commands and profile maintenance. |
| Package root [data/](data/), [figures/](figures/), [outputs/](outputs/) | Input maps, catalogue, CRaTER reductions, S10 tables, calibration, caches and run files in `data/`. Figures and reports live separately. |

## 3. Calculation walkthrough

Follow `run_one → Simulation.__init__ → run → detect → summary`. Steps 1–8 construct the physical inputs. Steps 9–11 turn them into timed events. The remaining steps recover a flash from those events. Unless shown otherwise, times are seconds, distances in the camera geometry are km, optical lengths are metres, rates are electrons per second per pixel, and logarithms are natural.

### Step 1. Resolve the experiment

Load inherited profile values first, then apply `--set` overrides. The default simulation seed is 20261104. Flash placement uses seed + 1, filtering + 5, energy errors + 9, and particle generation, delayed charge and entering tracks + 77, + 78 and + 79. Jitter has its own seed, 11. Using the same path makes amplitude comparisons easier to interpret.

| Scene | What illuminates the crop |
|---|---|
| `nearside` | Earthshine around Copernicus |
| `farside` | Dark-current floor, no mapped radiance |
| `particles` | Same dark setup with `sep100` as the default particle preset. Other scenes default to `gcr`. |
| `terminator` / `terminator_far` | Sunlit relief and shadows, with earthshine only on the near side |
| `limb` | Earthlit Moon and sky. Search 81 diagonal crop positions using every eighth pixel for roughly 60% lunar coverage. |
| `FlatScene` | Prescribed photo-rate and range arrays for controlled experiments |

A centred crop starts at $((W-w)/2,(H-h)/2)$ rounded down. Use the full sensor dimensions $W,H$ for lens geometry and local dimensions $w,h$ for event indexing. Pixel $(x,y)$ has centre $(x+0.5,y+0.5)$ before adding the crop offset.

### Step 2. Locate the camera and its line of sight

`geometry.Camera.state` uses $r=R+h_{\rm orb}$ and $\mu_M=4902.8\ \mathrm{km^3/s^2}$.

$$
n=\sqrt{\mu_M/r^3},\quad u=u_0+nt,\quad
\lambda=\lambda_0-2.6617\,10^{-6}t,\quad
\mathbf P=r(\cos u\cos\lambda,\cos u\sin\lambda,\sin u).
$$

For a target, iteratively correct the initial node and orbital argument by the longitude and latitude residuals of the anchor ray at mid-run. For a prescribed subsatellite location the preset sets the initial angles directly. Nadir is $-\mathbf P/r$. The derivative of $\mathbf P/r$ with respect to $u$ gives image up before head tilt. Their cross product gives right.

For pitch $p=4.86$ µm, focal length $f$ and overlap $o=0.05$, the horizontal half-angle is $a_x=\arctan(Wp/(2f))$. Column $i$ has tilt $c_x=2a_x(1-o)[i-(N_x-1)/2]$. Repeat vertically for the 2 × 3 mosaic. Normalize nadir plus $\tan c_x$ times right and $\tan c_y$ times up to get boresight. Orthogonalize up against it and recompute right.

Each axis starts with a stationary Gaussian jitter sample. On the 10 ms grid, with independent standard normal $Z_k$,

$$
a=e^{-0.01/\tau_c},\qquad j_{k+1}=a j_k+\frac{\sigma_{\rm arcsec}}{206264.806}\sqrt{1-a^2}\,Z_k .
$$

### Step 3. Intersect each ray with the Moon

Convert full-frame coordinates $(c,l)$ to $((c-W/2)p/f,-(l-H/2)p/f)$. If radial distortion is enabled, iteratively divide the original coordinates by $1+k_1(x_u^2+y_u^2)$ to recover undistorted coordinates. Add interpolated jitter to each coordinate. Normalize boresight plus these multiples of right and up to obtain $\mathbf d$.

$$
b=\mathbf d\cdot\mathbf P,\quad D=b^2-(\mathbf P\cdot\mathbf P-R^2),\quad
s=-b-\sqrt D,\qquad \mathbf q=(\mathbf P+s\mathbf d)/R.
$$

Negative $D$ means sky and gives an invalid range. Otherwise $s$ is slant range, latitude is $\arcsin q_z$, east longitude is $\operatorname{atan2}(q_y,q_x)$ modulo 360°, and emission cosine is $-\mathbf d\cdot\mathbf q$. One-pixel neighbour separations are $R\|\Delta\mathbf q\|$. To recover drift, project the same ground point one second later by dividing camera right/up components by depth, removing jitter and applying forward distortion. The scene stores the range map at the reference time.

### Step 4. Turn map values into illumination

`RegionMaps` divides WAC values by the near-side reference mean from three tiles within ±60° latitude. Call this ratio $A_r$. For angular grid spacing $\Delta$ in radians, use $\Delta y=R\Delta$ and $\Delta x=\Delta y\cos\phi$ in metres. Take height gradients with the row sign reversed for north. Normalize $(-\partial_E z,-\partial_N z,1)$ to get the local normal.

For each light, take the normal dot products with the light and spacecraft directions, flooring incidence cosine $\mu_0$ at zero and view cosine $\mu_v$ at 0.001. The phase angle $\alpha$ between the two directions is in **degrees** here.

$$
L=\operatorname{clip}(1-0.019\alpha+0.000242\alpha^2-0.00000146\alpha^3,0,1),
\qquad F=2L\frac{\mu_0}{\mu_0+\mu_v}+(1-L)\mu_0 .
$$

A numeric profile value fixes $L$ instead. For sunlight, march along the region's mean solar azimuth in 400 m increments out to just under 150 km. At each point use the largest curvature-corrected slope, initialized at −1, to obtain the horizon and visible fraction.

$$
H=\arctan\max_d\left[\frac{z(d)-z(0)-d^2/(2R)}{d}\right],\quad
S=\operatorname{clip}\left(0.5+\frac{e_{\rm Sun}-H}{0.53^\circ},0,1\right).
$$

Use consistent angular units in the ratio. This linear transition approximates the solar disc. For Earth illumination, use $S=1$ and scale by Earth's illuminated phase. With $\beta=\arccos(-\hat s_{\rm Sun}\cdot\hat s_{\rm Earth})$ in radians,

$$
\Phi_E=[\sin\beta+(\pi-\beta)\cos\beta]/\pi .
$$

### Step 5. Convert light to a background rate

`Radiometry` computes photon energy $\epsilon=hc/\lambda_{\rm eff}$, aperture area $A=\pi D_{\rm ap}^2/4$, pixel solid angle $\Omega=(p/f)^2$ and throughput $T\eta=0.6\times0.5$. For broadband irradiance $E$ the zenith reference rate is

$$
B(E)=\frac{0.13\,E\,0.284}{\pi}\frac{A\Omega T\eta}{\epsilon},
\qquad B_{\rm map}=A_r[B(0.075)\Phi_E F_E+B(1361)F_{\rm Sun} S].
$$

Drop disabled terms. Full Earth gives about $1.85\times10^4$ and full Sun $3.36\times10^8$ electrons per second per pixel. Sample the fields at each ground intersection, set sky radiance to zero, blur on the padded grid and average each 2 × 2 subpixel block (1 × 1 for full frame). The optional halo mixes two Gaussian blurs with weights $1-f_h,f_h$. Multiply by $\cos^4\theta=(1+x_u^2+y_u^2)^{-2}$ for the resolved scene. A point source only sees projected pupil gain $g=\cos\theta$. Disabling vignetting sets both gains to one.

With `--I0-target` the code temporarily sets earthshine to one and divides the positive part of target minus nominal dark rate by the mean initial render without stray light or stars (floor $10^{-9}$). This sets the earthshine coefficient. It reproduces a target mean on an earthshine-only field. Sunlight, actual dark spread and temperature can change the realized mean.

### Step 6. Add sky sources and stray light

`StarField` reads available BSC5 entries with positions and magnitudes up to the profile limit ($V=7$). Transform right ascension and declination to Cartesian directions, rotate by the J2000 obliquity into ecliptic coordinates, subtract the assumed solar ecliptic longitude minus subsolar longitude, then account for lunar rotation. Project onto the moving camera and reject occulted sources. Synthetic test stars can also be placed in the field.

For colour $b=B-V$ (use 0.65 if missing), estimate temperature in kelvin and detected rate before field gain.

$$
T_b=4600\left[\frac1{0.92b+1.7}+\frac1{0.92b+0.62}\right],\qquad
I_\star=1361(0.284)\,10^{-0.4(V+26.76)}
\frac{R(T_b)}{R(T_{0.65})}\frac{A T\eta}{\epsilon}.
$$

$R$ is the ratio of a Planck spectrum integrated through the rectangular science band to the same spectrum weighted by a Gaussian V filter (551 nm centre, 88 nm full width at half maximum). Both use trapezoids over 400–1,000 nm at 0.5 nm spacing. Apply point gain and the pixel fractions in step 7.

The optional edge gradient contributes $G e^{-d/L}$ at distance $d$ from the selected sensor edge. The ghost adds $G_h\exp[-(r-0.6R_h)^2/(2(0.35R_h)^2)]$ at distance $r$ from its crop-relative centre. Multiply enabled terms by $1+\dot a t$. These rates are added after the surface blur.

### Step 7. Distribute each flash over time and pixels

1. **Place the source.** `make_flashes` sorts uniform times from 0.6 s to $\max(0.7,t_{\rm end}-4.5)$ s. It tries up to 200 positions with a 10 px border, seeking separation over 14 px or over 4.5 s from each previous flash. `_flashes` skips invalid ranges, so use the retained flash count when calculating detection fractions.
2. **Choose energy and decay.** `--flash-spec` supplies joules, seconds and optionally a shape. Otherwise cycle through energies $(10,20,40,100,300,20,40,100)$ kJ paired with $(0.03,0.1,0.1,0.3,1,0.03,0.3,1)$ s and exponential decay.
3. **Convert to electrons.** At range $s$ in km, the aperture intercepts a fraction $A/[2\pi(1000s)^2]$ of emitted energy. Use the gain at the injection pixel. The result precedes crop losses, masking and shot noise.

$$
K(s)=\frac{A T\eta}{2\pi(1000s)^2\epsilon},\qquad N_e=E_L K(s)g.
$$

4. **Normalize the light curve.** For elapsed time $u=t-t_{\rm on}$ in $(0,4]$, multiply the selected decay by $1-e^{-u/0.002}$. Outside that interval use zero. With $\tau_f=\tau/10$ the three decay functions are

$$
d(u)=
\begin{cases}
e^{-u/\tau} & \text{exp}\\
0.3e^{-u/\tau_f}/\tau_f+0.7e^{-u/\tau}/\tau & \text{double}\\
(1+u/\tau)^{-2.5} & \text{power}.
\end{cases}
$$

Call the product $P(u)$. `profile_integral` evaluates $Z=\int_0^4 P(u)\,du$ by trapezoids, first on a 5 µs grid to 20 ms, then on a geometric grid. All three profiles therefore distribute the same specified energy for equal $E_L$.

5. **Allocate the signal.** Advance the centre as $c_x=x_0+v_xu$ and likewise for $y$, with zero drift for static tests. For a Gaussian of width $\sigma$ the fraction along one pixel axis is

$$
F_x=\tfrac12\left[\operatorname{erf}\frac{x+1-c_x}{\sqrt2\sigma}
-\operatorname{erf}\frac{x-c_x}{\sqrt2\sigma}\right],\qquad
I_{{\rm flash},xy}=N_e F_xF_y P(u)/Z .
$$

If enabled, mix core and halo fractions separately on each axis before multiplying. The kernel caches the fraction for about 10 ms and sums overlapping sources. It never rescales the surviving pixels to compensate for light outside the crop.

### Step 8. Generate particle charge

**Offline reduction.** `derive_crater_particles.py` sums CRaTER D2 singles over each epoch and divides by total live time and 9.62 cm². Correct for lunar obstruction by multiplying by $F(3000)/\bar F_{\rm LRO}$, where $F(h)=1-\tfrac12[R/(R+h)]^2$ and the denominator is live-time weighted. A separate check divides the D2/D4/D6 coincidence rate by telescope geometry factor and multiplies by $2\pi F(3000)$. Sum the D2 histograms gated by D4 to get the nominal linear energy transfer (LET) distribution. The script compares a wider selection and 2, 3 and 6 µm depth cases using simulated charge percentiles and fractions above charge thresholds.

**Run-time sampling.** For flux $\phi$ in cm⁻² s⁻¹, pitch in cm and duration $t_{\rm end}$ draw

$$
N_{\rm hit}\sim\operatorname{Poisson}(\phi wh p_{\rm cm}^2 t_{\rm end}).
$$

The GCR minimum and maximum presets use 4.05 and 1.56 respectively. The accelerated cases multiply flux by 100. Draw entry times from 0.05 s to the end and positions uniformly. A separate draw over the surrounding area adds entering tracks, restricted by sensor edges for map scenes.

- **LET model.** Choose a bin in proportion to counts, then draw log-uniformly within it. Draw $\cos\theta=\sqrt U$ for uniform $U$ on $[0,1]$ and a uniform azimuth. Project depth $z$ to $\min(400,z\tan\theta/p)$ pixels and split at pixel boundaries. Each segment receives its fraction of the full chord $z/\cos\theta$. For chord $\ell_i$ in µm and LET in keV/µm, deposit $Q_i=1000\,{\rm LET}\,\ell_i e^{0.5Z_i}/3.6$ electrons, with standard normal $Z_i$. Flag a heavy hit if the largest retained deposit exceeds 2,000 electrons.
- **Parametric model.** SEP presets use 31.4, 314 or 3,140 cm⁻² s⁻¹. Sample a 1–5 px track. The base charge is $300e^{0.6Z}$ or, with probability 0.05, log-uniform from 2,000 to 100,000 electrons. Multiply by $e^{0.3Z_i}$ at each distinct retained pixel.
- **Optional collection stresses.** Spread charge by Gaussian pixel integrals within $\lceil3\sigma\rceil$ pixels, retaining contributions above one electron inside the crop. With tail fraction $f_t$, deliver $(1-f_t)Q$ immediately and split $f_tQ$ equally over eight independent exponential delays with the configured mean. Sort deposits per pixel.

### Step 9. Initialize the sensor population

`Simulation._pixels` draws fixed properties once per run. In this step each $Z$ is a standard normal draw. Subtracting $\sigma^2/2$ in a lognormal exponent preserves its arithmetic mean.

| Property | Calculation |
|---|---|
| Dark rate | $D_0=1.1\times10^{-15} 2^{\Delta T/6.5}/q_e$ gives 6,865.66 electrons/s at zero temperature offset. Use $D_i=D_0\exp(0.15Z-0.15^2/2)$. |
| Background activity (BA) | $r_i=0.03\exp(0.5Z-0.5^2/2)$ events/s. With probability $1.1\times10^{-5}$ replace it by the hot distribution $1.0\exp(Z)$ events/s. |
| Mask | Rank by $\operatorname{Poisson}(60r_i)/60$ with a small random tie breaker. Silence the highest 2% (1,152 pixels in the default crop). Idealized profiles can rank by true rate or a normal quantile. |
| Contrast | $C_\pm=\max(0.08,0.25+0.03Z_\pm)$. The baseline shares the ON and OFF draw. |
| Initial level | $J_i=B_i(0)+D_i$, $V_i=\ln\max(J_i,1)$. For uniform $u$ on $[-1,1]$ set reference to $V_i+uC_-$ for positive $u$, otherwise $V_i+uC_+$. A centred reference omits the offset. |

### Step 10. Integrate the photoreceptor and emit events

**10.1 Sample time.** Each 0.5 s chunk contains 1,000 nominal 0.5 ms steps. Carry all states across chunks. Interpolate 50 ms photo-rate keyframes linearly at the step midpoint. Save the arithmetic mean of the generated keyframes plus each pixel's dark rate separately for the trigger. This mean includes the extra interpolation keyframe when present and excludes injected flashes and particles.

**10.2 Choose the substep.** Let $I_*$ be interpolated background plus dark and flash. For $J_c=\max(J,1)$ compute

$$
\tau(J)=\operatorname{clip}\left[0.00027(7.5\times10^6/J_c)^\gamma,10^{-5},1\right],
\quad J_*=\max(1,J_c+(1-e^{-\Delta t/\tau})(I_*-J_c)).
$$

The baseline has $\gamma=1$, the square-root option has $\gamma=1/2$. Choose an integer number of substeps, bounded by the 5 µs minimum step.

$$
m=\min\left(\left\lfloor\frac{\Delta t}{5\times10^{-6}}\right\rfloor,
\max\left(1,\left\lceil\max\left(\frac{\Delta t}{0.5\tau},\frac{\lvert\ln(J_*/J_c)\rvert}{0.1}\right)\right\rceil\right)\right),\quad h=\Delta t/m.
$$

The implementation always allows at least one step. With adaptation off or S10 Euler selected, $m=1$. The smooth background stays fixed within the outer step. Re-evaluate the flash at each substep midpoint.

**10.3 Add counting noise and filter.** Draw $N\sim\operatorname{Poisson}(I_*h)$ with the updated flash rate. The kernel uses inversion below mean 30 and rejection sampling above it. Recompute $\tau$ from the current state and update

$$
J'=J+(1-e^{-h/\tau})(N/h-J).
$$

S10 Euler replaces the gain by $h/\tau$ and uses the step duration as the lower time-constant limit. Euler and `step_current` add deposit charge to $N$ before division by $h$.

**10.4 Apply instantaneous deposits.** For impulse mode solve $\int_{J'}^{J''}\tau(J)\,dJ=Q$. In the unclipped linear-law region $J''=J'\exp[Q/(\tau_{\rm ref}I_{\rm ref})]$. In the square-root region $J''=(\sqrt{J'}+Q/(2\tau_{\rm ref}\sqrt{I_{\rm ref}}))^2$. A constant-$\tau$ region adds $Q/\tau$. Consume charge to each boundary before continuing with the remainder. With both optional filters off, the comparator interpolates the continuous log signal and inserts each jump at its deposit time over 0.1 µs.

**10.5 Form log brightness.** Set $V=\ln\max(J'',1)$ using $J'$ if there was no deposit. An optional second pole updates $L\gets L+(1-e^{-h/\tau_2})(V-L)$ and uses $L$ as the new signal. An optional high-pass uses the same low-pass recurrence with $\tau_{\rm hp}$ and returns $V-L_{\rm hp}+L_{\rm hp}(0)$.

**10.6 Compare with the reference.** Emit ON when $V-R\ge C_+$ and OFF when $R-V\ge C_-$. For threshold level $V_c=R+C_+$ or $R-C_-$ on a segment from $V_a$ to $V_b$, interpolate $t_c=t_a+(t_b-t_a)(V_c-V_a)/(V_b-V_a)$. After crossing, track the signal through the 10 µs blind interval, then resume comparison. With zero dead time advance the reference to the crossed level. A masked pixel or a 1% random comparator loss suppresses output while the reference still advances.

**10.7 Add BA.** The default additive process draws waits $-\ln U/r_i$ and emits ON events independently of the comparator. For bursts of geometric mean size $M$, divide arrival rate by $M$ and assign each polarity using the ON probability. Optional telegraph noise uses low rate $r_i/(1-f+fG)$ and high rate $G$ times that value, with mean high dwell $d$ and low dwell $d(1-f)/f$. The alternative `leak_drift` lowers the reference by $r_iC_+h$ each substep in place of additive events. Sort events by time. If a row buffer fills, restore the saved states and rerun that chunk with more space.

### Step 11. Apply readout and optional filters

For crop share $a=wh/(WH)$ use service rate $R_q=1.066\times10^9a$ events/s and depth $D_q=\max(16,4096a)$. For each arrival $t_i$, propose $t'_i=\max(t_i,t'_{\rm last}+1/R_q)$. Drop it if $(t'_i-t_i)R_q>D_q$ without advancing the queue. Add fixed latency and round down to the timestamp grid (1 µs). The NPZ retains pre-queue times for surviving events.

| Order | Optional filter |
|---|---|
| 1. Anti-flicker | In each 4 × 4 block, time successive OFF-to-ON transitions. Six consecutive periods in 2–20 ms mute the block until an out-of-band period. |
| 2. Temporal contrast | Same-polarity events on one pixel less than 10 ms apart form a burst. `stc_cut_trail` keeps event two, `stc_keep_trail` keeps event two onward, `trail` keeps the first. |
| 3. Rate controller | Keep a random subset of at most $\max(1,\lfloor R_{\rm target}aT\rfloor)$ per period. At 20 million events/s, 200 µs and a 1/16 crop this gives 250. |

### Step 12. Build the trigger's background map

For each chunk take the saved mean photo-rate plus dark map from step 10. Apply `--map-shift` using nearest-neighbour sampling with edge replication, then multiply by $1+e_{\rm map}$. For each top-left group position (anchor) the table needs a threshold for each of two sizes and four windows.

- **Computed thresholds.** Round each pixel rate $B$ up to bin $b=\lceil\ln(\max(B,1))/0.2-10^{-9}\rceil$, represented by $B_b=e^{0.2b}$. Compute or reuse step 13 for each bin. Cache entries depend on the null parameters and implementation.
- **Stored thresholds.** Load the named case from `data/event_response.json`. Round the group background to tens and select the first grid point at or above 0.999 times this value, capped at the last grid point. Stored `hetero` falls back to `max`. Changed mapped inputs in retuned mode require computed tables.
- **Illumination mask.** Mark pixels above $10^5$ electrons/s, dilate by a 5 × 5 square and disable any group intersecting the result. Table lookup also checks the light limit, so an upper bin edge can disable a group even when the measured value is slightly below it. Apply any lattice restrictions. A disabled threshold is encoded as $10^6$.

### Step 13. Calculate the minimum count under the no-flash model

The threshold answers a separate question from the forward simulation. How often could a group pass by chance in the simplified S10 noise model? The following calculation produces a different integer threshold for each background, window and group size.

**13.1 Choose a sensor case.** `fixed` uses the profile's named S10 case (`m636` for baseline). `retuned` updates representable parameters including contrast, BA statistics, mask fraction, time law, cap, dark current and aperture. It folds the reference current into $\tau_{\rm ref,S10}=\tau_{\rm ref}(I_{\rm ref}/7.5\times10^6)^\gamma$ and temperature into the dark current. Inspect `trigger.unmapped_differences` for effects such as dead time, random initial reference, hot pixels and the readout queue that this adjustment cannot reproduce.

**13.2 Allocate the alarm budget.** For window lengths $\mathcal W=\{0.05,0.2,0.8,2\}$ s, each group is tested every $W/5$. S10 counts two group sizes at every sensor pixel and allocates one expected threshold crossing per array-hour.

$$
N_{\rm tests}=2N_{\rm heads}(1280)(720)\sum_{W\in\mathcal W}\frac{3600}{W/5}
=5.3250048\times10^{12}\quad\text{for six heads}.
$$

The per-test limit is $1/N_{\rm tests}\approx1.88\times10^{-13}$. This is an analytical allocation before clustering.

**13.3 Estimate single-pixel counts.** `event_response.null_pixel_pmf` runs 1,008 pixels for 20 s at the bin rate with no signal or BA. The legacy patch calculation uses 0.5 ms Euler steps, Poisson input, centred log references, Gaussian contrast spread and 1% crossing loss. Clip each pixel to one ON count per step. Skip 0.5 s, then histogram disjoint windows. For count $k$ use the larger of empirical mass and a Poisson mass with inflated mean.

$$
q_{\rm shot}(k)=\max\left(\hat p_k,\operatorname{Pois}(k\,;\,1.5\bar n+10^{-12})\right).
$$

For simple BA the count law is Poisson with mean $1.5rW/M$ because a burst counts once. With static lognormal spread, average Poisson masses over the rate distribution using 40-node Gaussian quadrature, excluding the masked tail and reweighting. The telegraph alternative mixes low and high constant-state laws with weights $1-f,f$. Convolve the shot and BA arrays and pool counts at or above 400 into bin 400. **Do not renormalize** this upper envelope $q$. Its mass can exceed one.

**13.4 Handle mixed groups.** For `hetero` take $q(k)=\max_{b_{\min}\le b\le b_{\max}}q_b(k)$ separately at every count, including intermediate bins. This bounds each independent pixel term. Use the brightest bin for texture and never lower its own threshold. `max` uses only the brightest pixel's bin. `geomean` uses $\exp(\sum_i\ln B_i/m)$ for $m$ pixels with rates floored at one.

**13.5 Require three contributors.** Let $m=s^2$ for side $s=2$ or 3. Replace the zero bin of $q$ by zero to form $q_+$. For a candidate threshold $n$, sum over the possible number $j$ of participating pixels. The symbol $*j$ means repeated convolution of $j$ identical arrays.

$$
T(n)=\sum_{j=3}^{m}\binom mj q(0)^{m-j}
\sum_{k\ge n}(q_+^{*j})(k).
$$

**13.6 Include moving texture.** Separate nominal dark $D$ from earthshine $E=\max(B_b-D,0)$. A contrast-two edge has levels $D+2E/3$ and $D+4E/3$. Its expected extra count is

$$
\mu_{\rm tex}=\frac{m}{C}\ln\left(\frac{D+4E/3}{D+2E/3}\right)
\min(1,0.41W/1.5).
$$

Compute $T_+(n)$ by convolving $q^{*m}$ with Poisson masses for 0–79 extra counts at that mean and summing from $n$ up. This branch relaxes the contributor condition. Set $f=0.01$ for positive texture mean, otherwise zero. Starting at three, increase $n$ until $T(n)\le1/N_{\rm tests}$, then continue until $(1-f)T(n)+fT_+(n)\le1/N_{\rm tests}$. Disable the group/window if $n$ reaches 400.

### Step 14. Scan events, merge triggers and score detections

1. **Clip ON events.** Keep unique pairs $(\lfloor t/\delta\rfloor,yw+x)$ with $\delta=0.0005$ s. This trigger grid stays fixed even when `--dt` changes. Retain the original signed stream for energy estimation.
2. **Scan windows.** For each $W$, maintain counts in the last five $W/5$ bins, equivalent to $[t-W,t)$. Early windows may contain only part of their nominal history. Stop at the observed end. Use the threshold map for the final included step. For each overlapping in-bounds square require at least three distinct contributing pixels and total count at least $n_{\min}$. Save end time, window, size, anchor and count.
3. **Cluster.** Sort by trigger time. Compare group centre $(a_x+s/2,a_y+s/2)$ to the first trigger of each active detection. Merge into the first match within 4 s and within 4 px **on each axis**. Increment `n_triggers` without moving the centre or restarting the clock.
4. **Match against truth for evaluation.** At trigger time propagate every flash by its assigned velocity. Choose the closest unclaimed flash within 3.5 px Euclidean distance and 0–2.5 s after onset. Otherwise check particle pixel centres within 3.5 px and 0–2.1 s after deposition. Remaining detections are `false`. A nearby duplicate or late response up to 6 s from a flash can carry `near_flash`. Labels are unavailable on board and do not determine the energy estimate.

### Step 15. Reconstruct raw energy from signed events

**15.1 Estimate onset and position.** Find the first ON event in the triggering square during its winning window. If none exists, return no estimate. Centre a 4 × 4 patch on the square. If at least three ON events occur in the first 50 ms within ±4.5 px on each axis of its centre, use their mean pixel-centre coordinates instead. Round the upper-left corner and constrain it to the crop.

**15.2 Decode brightness.** Start at the boundary of the 0.5 ms bin containing estimated onset. Keep all events of either sign, including repeated events in the same bin. For each patch pixel $i$ and time bin $k$, accumulate

$$
L_{ik}=(1+0.05 Z_i)\sum_{j=0}^{k}
(C_{+,i}n^+_{ij}-C_{-,i}n^-_{ij}),\qquad L^+_{ik}=\max(0,L_{ik}).
$$

The calibration error is shared by both polarities of one pixel. A positive log change $L$ corresponds to a brightness ratio $e^L$. Thus the excess relative to baseline is $e^L-1$.

**15.3 Stop the integration.** Inspect up to 8,000 complete bins. Stop before the first bin strictly after 50 ms in which every $L^+$ is zero. Otherwise use all observed bins up to 4 s. If the stream ends early without a return to baseline, mark `censored`. The partial raw estimate remains available. It receives no correction and is excluded from summary energy statistics.

**15.4 Convert excess electrons to joules.** Use the background map for the estimated onset chunk, or the arithmetic mean of chunk maps with `--energy-bg run_mean`. Apply the map errors from step 12 and a common factor $1+\sigma_B Z$ to all 16 pixels, with $\sigma_B=0.05$ by default. Let $\bar s$ be mean valid patch range and $\bar g$ mean point gain.

$$
\widehat N_e=\delta\sum_{k<k_{\rm end}}\sum_{i=1}^{16}\widehat B_i(e^{L^+_{ik}}-1),
\qquad E_{\rm raw}=\frac{\widehat N_e}{K(\bar s)\bar g}.
$$

The decoder integrates reconstructed brightness. A residual positive level can persist after the physical flash fades, so even a short flash can produce a 4 s record.

### Step 16. Train and apply the energy correction

`run_sim.py calibrate` fits the coefficients offline. A regular run loads `data/energy_calibration_<sensor>.json` or the selected `--calib-tag`. If the file is absent, only the raw estimate is available.

1. Draw 2,400 exponential flashes by default. Sample energy and decay independently and uniformly in log space over 10 kJ–3 MJ and 0.03–1 s. Use the same row of `observed_background_samples.npz` for range and relative earthshine. Multiply the latter by 18,519.7 electrons/s.
2. Place one static flash per 10 × 10 cell on a 32 × 18 lattice, with ±0.5 px offsets, onset $0.4-U(0,0.15)$ s, 4.4 s duration, no particles and groups restricted to cell interiors. Reuse the complete forward and decoding chain. Keep matched, positive-energy, uncensored records.
3. Form five features from raw energy, active duration $k_{\rm end}\delta$, maximum decoded level, number of pixels ever positive, and mean estimated background.

$$
x=(\ln\max(E_{\rm raw},0.001),\ \ln\max(t_{\rm active},0.001),\
L_{\max},\ N_{\rm positive},\ \ln\max(\overline{\widehat B},1)).
$$

4. Expand into 21 columns $Q(x)$ comprising a constant, five values and all 15 products $x_ix_j$ with $i\le j$. Fit by least squares to $y=\ln E_{\rm true}-x_1$ where $x_1$ is the first feature. Save the coefficients and each feature's minimum and maximum.
5. For a new complete record, flag `outside_training_range` if any feature exceeds its training interval. Clip each feature to the interval before evaluating the polynomial. Preserve the original raw multiplier.

$$
E_{\rm corr}=E_{\rm raw}\exp\left[Q(\operatorname{clip}(x,x_{\min},x_{\max}))\cdot\hat\beta\right].
$$

6. Test on independent draws of 700 exponential, 450 double and 450 power-law flashes by default. Report raw and corrected errors by energy band and corrected errors split at 0.3 s and $10^4$ electrons/s. Clipped records remain in the statistics. A small error on detected flashes says nothing about missed flashes.

### Step 17. Interpret the output files and statistics

| Output under `data/` | How to use it |
|---|---|
| `<tag>_truth.json` | Inspect `config` and `scene`, then `flashes`, `particle_hits`, `detections[].energy`, `summary.per_flash`, `trigger` and `stats`. Match by `match` index. |
| `<tag>_events.npz` | Surviving events, signed polarity ±1, source 0 for comparator or 1 for additive BA, pixel times and sensor maps. Particle-induced crossings are comparator events. |
| `<tag>.h5` | Event times in µs, crop coordinates, ON/OFF as 1/0, truth and metadata. The optional unsigned 32-bit v2e matrix has columns time, x, y, polarity and cannot represent times beyond about 4,295 s. |
| `<tag>_keyframes.npz` | Every 2.5 s, store the base-10 logarithm of scene photo-rate plus nominal dark, floored at one before taking the log. These differ from the 50 ms interpolation frames. |

- **Detection fraction** is `n_detected / n_flashes` when the denominator is positive. `n_trigger_rows` counts passing windows before merging. `n_detections` includes every cluster. Operational false alarms equal `n_false + n_particle_triggers` because truth matching is an offline operation.
- **Timing** uses trigger lag $t_{\rm trig}-t_{\rm true}$ and onset error $\hat t_{\rm on}-t_{\rm true}$. Multiply seconds by 1,000 for ms.
- **Event load** is $N/t_{\rm end}$ events/s or $N/(wht_{\rm end})$ per pixel. ON and BA shares each divide their count by total events. They overlap.
- **Exposure** reports the masked pixel fraction separately. For each window and size average disabled flags over valid anchors and chunks. Mark every pixel contained in any enabled square of either size. The uncovered fraction is the mean of the complementary pixel flags over chunks. This measures geometric access to a trigger group.
- **Energy residuals** use $r=\ln(\widehat E/E_{\rm true})$. The per-flash summary floors estimated joules at $10^{-9}$ before taking logs. Bias is $\bar r$, standard deviation is $\sqrt{\overline{(r-\bar r)^2}}$, and rms is $\sqrt{\overline{r^2}}$. A residual of 0.4 means a factor $e^{0.4}=1.49$.
- **Statistical reach** is small. A 20 s default crop gives $(20/3600)/96=5.79\times10^{-5}$ equivalent array-hours assuming uniform activity. With zero alarms, a one-sided 95% Poisson upper rate is $-\ln(0.05)/{\rm exposure}\approx51{,}766$ per array-hour. The one-per-hour allocation needs much more exposure to verify.

## 4. Worked example from a recorded run

Open [nearside_imx636_truth.json](data/nearside_imx636_truth.json) and follow `flashes[0]`, `detections[0]` and `summary.per_flash[0]`. This example uses the stored [IMX636 calibration](data/energy_calibration_imx636.json).

| Stage | Value and interpretation |
|---|---|
| Injection | 10,000 J, 0.03 s exponential decay, onset 1.38981996 s, range 3,114.3999 km |
| Optical signal | Step 7 gives 37,354.31 expected electrons across the point image. The time normalization multiplier is 35.55556 s⁻¹. |
| Trigger | The 2 × 2 group at (230, 145) records 11 clipped counts in 50 ms. Its first trigger is at 1.400000 s, a lag of 10.180 ms. The cluster contains 110 trigger rows. |
| Onset | The first qualifying ON event is at 1.392012 s. The onset error is +2.192 ms. |
| Decode | Patch origin (229, 144), 6 positive pixels, peak log level 2.06481, mean background 22,517.34 electrons/s, active duration 4 s. The record is complete. |
| Inversion | Mean range 3,114.6066 km and field gain 0.999623 give 30,721.83 J raw. The log residual is +1.12239. |
| Correction | All five inputs are inside the training ranges. The corrected value is 15,283.39 J, with log residual +0.42418 or **52.8% high**. |

Across the full 20 s, 51,709 events produced 1,195 passing windows and eight detections. All eight injections were matched. Four corrected estimates used clipped features. Detection success and energy accuracy therefore need separate reporting.

## 5. Checks and supporting calculations

Run from [analysis/event_stream_sim/](analysis/event_stream_sim/). A short regression that needs no lunar map or star catalogue is

```bash
python run_sim.py run --scene farside --duration 7 --crop 160x90 --flashes 3 \
  --set 'optics.vignetting.model="none"' --set env.stars.enabled=false \
  --tag check_doc --no-h5
```

The reference count is **5,342 events**, three detected flashes and zero false detections. Use a fresh tag for independent runs. The command writes run files and may populate threshold caches. For the broader checks use `python validate.py all` with the inputs listed in the setup guide.

| Study | Additional calculation |
|---|---|
| S10 and realistic lattices | Compare matched fractions against stored cases using Wilson intervals and two-sided Fisher exact tests on detected/missed counts. For fraction $p=k/n$ and $z=1.96$, Wilson centre is $(p+z^2/(2n))/(1+z^2/n)$ and half-width is $z\sqrt{p(1-p)/n+z^2/(4n^2)}/(1+z^2/n)$. |
| BA and texture | For normal pixels compare ON BA counts in 2 s bins with $\mu_i=2r_i$ using $\sum_{i,b}(N_{ib}-\mu_i)^2/\sum_{i,b}\mu_i$. For texture skip the first 2 s, sum positive changes in log background divided by contrast across each 2 × 2 group, then compare predicted bins with clipped comparator counts, variance-to-mean ratios and S17 tails. |
| Integration and sensor sensitivities | Compare complete-record errors across step sizes, refractory periods, leak and high-pass cases ($\tau_{\rm hp}=1/(2\pi f_c)$), fixed versus retrained correction, and altered field gain. The bootstrap uncertainty of a median is the standard deviation of 2,000 resampled medians for at least five records. |
| Shadows and particles | Compare a known ridge horizon with the terrain march. Compare comparator events per hit and particle detections across step sizes and charge collection models. |
| Timing and pointing | `onset_sweep.py` uses 384 cells and onsets 2.35–2.5 s into a 7 s record. `jitter_sweep.py` computes per-axis rms $\sqrt{\overline{j_x^2+j_y^2}/2}$, rms angular speed from 50 ms differences, and separate rates for dim and lit pixels using run-mean background. |
| Stars | `star_survey.py` samples solar ecliptic longitude every 5° and checks 41 times per run for visible stars. `star_runs.py` separates comparator rates by finite versus invalid range and counts false detections within 4 px of a visible star track. |
| Pixel variants | `pixel_sensitivity.py` combines held-out calibration and scene statistics by profile. Compare detection fraction, event rate, lag and log-energy rms on the same scene and calibration convention. |
