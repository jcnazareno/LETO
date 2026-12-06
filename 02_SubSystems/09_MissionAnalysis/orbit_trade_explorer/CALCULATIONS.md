# CALCULATIONS

**LETO Orbit Trade Explorer**  
Source baseline: [LETO main at b5f34a0][commit], 6 December 2026.

This calculation reference follows the executable Python and browser entry points from a design vector to the architecture comparison. Sections 1–9 follow one evaluation. Section 10 explains the search. Sections 11–14 trace the saved results and numerical input tables. Code links point to the audited revision. Defaults here are the executable defaults. GitHub renders the LaTeX equations directly in this Markdown file.

## Implementation findings

| Finding | Effect on results |
| --- | --- |
| The C+I lag can exceed the mission. The bounds permit $W=0.5$ yr and $T_i=1$ yr. The exposure is clipped to zero, but the capacity receives $W-T_i<0$. The pair exposure is zero, while the reported capacity can be negative. The no-failure summary multiplies the negative time by the negative capacity factor and can report positive pairs even when the Poisson totals are zero. [Timeline and capacity][evalchain], [Poisson mean][failure] | No gate enforces $T_i\le W$. Keep these values in view when reading the capacity and pair summaries. |
| C+I defaults to the survival probability of one spacecraft. With survival 0.90 each, independent survival of both is about 0.81. [Reliability calculation][evalchain] | Check whether the run uses each-spacecraft or both-together reliability. |
| An SNR override in `gates.SNR.limit` is bypassed by `imager_snr_min`. FRAME for A and C+I uses nadir footprint, while confirmation uses steered GSD. [Imager and gates][evalpre] | The SNR assumption controls its threshold. FRAME certifies the implemented nadir-footprint test. |
| DATA uses thresholds adapted to the null and texture model, including disabling a window/group that reaches the count cap. Detection tables retain their original thresholds. C+I budgets watch and imaging data separately against the configured daily link. [Threshold solver][null], [Detection and DATA][detection], [Imaging capacity][capacity] | A DATA pass does not measure the detection loss from updated thresholds or prove that simultaneous data loads fit a shared link. |
| Coverage uses a hard-coded $65^\circ$ emission limit, while localisation reads `emission_max_deg`. [Coverage constants][covhelpers], [Localisation call][evalpre] | An override can move the localisation edge independently of the watched footprint. |
| The yield grid evaluates chance associations at nominal $N_{10}$ and unit confirmation ceiling. The outer Monte Carlo varies those factors multiplicatively, with one nominal contamination penalty per sensor. [Science grid][scirate], [Outer draws][failure] | The uncertainty in those factors does not propagate through the chance-association exponent or contamination ratio. |
| Fine neighbours are diagnostics. An improving fine neighbour does not automatically replace the screen optimum. The explanation and neighbour table still come from screening when full confirmation picks a different design. [Selection][optsearch] | Use `best` and the confirmation rows for full-mode selection. |
| Optics repair can leave the search grid. A free float with zero-width bounds divides by zero in the fine-neighbour phase. The $+10$ screened-out score does not guarantee that all simulated designs rank ahead of it. [Repair][evalpre], [Search][optsearch] | Keep sampled and evaluated vectors distinct. Pin a variable whose value is fixed. |
| The optics mass law drops at an aperture ratio of 0.5. The discrete automatic bus model jumps down at its class boundaries. Repeat images increase the data volume, but pointing capacity retains one exposure per site. [Optics mass][hardware], [Workbook model][paramass], [Capacity][capacity] | These behaviours can affect the search near a boundary or change which capacity limit binds. |

## Contents

- [1. Inputs, architecture and numerical conventions](#1-inputs-architecture-and-numerical-conventions)
- [2. Orbit geometry, localisation and crater-camera checks](#2-orbit-geometry-localisation-and-crater-camera-checks)
- [3. Watched dark-surface share, range histogram and spatial precision](#3-watched-dark-surface-share-range-histogram-and-spatial-precision)
- [4. Imaging access and target capacity](#4-imaging-access-and-target-capacity)
- [5. Synthetic flash population, detection and crater association](#5-synthetic-flash-population-detection-and-crater-association)
- [6. Mission yield, reliability and gate probabilities](#6-mission-yield-reliability-and-gate-probabilities)
- [7. Propulsion, payload and spacecraft mass](#7-propulsion-payload-and-spacecraft-mass)
- [8. Cost objective](#8-cost-objective)
- [9. Watch telemetry and feasibility gates](#9-watch-telemetry-and-feasibility-gates)
- [10. Search, ranking and architecture selection](#10-search-ranking-and-architecture-selection)
- [11. Stored evaluation inputs and displayed outputs](#11-stored-evaluation-inputs-and-displayed-outputs)
- [12. Event-response calculation behind lookup tables and DATA](#12-event-response-calculation-behind-lookup-tables-and-data)
- [13. How the watch station-keeping input table is generated](#13-how-the-watch-station-keeping-input-table-is-generated)
- [14. Checked-in numerical inputs and validation helpers](#14-checked-in-numerical-inputs-and-validation-helpers)
- [Numerical spot checks](#numerical-spot-checks)

## 1. Inputs, architecture and numerical conventions

Orbital equations use km, s and km/s. Camera scales use m and rad. Programme times use years and manoeuvre budgets use m/s. A Julian year has 365.25 days = 8766 h and a day has 86,400 s. Angles inside trigonometric functions are radians. $\Phi_{\rm N}$ denotes the standard normal CDF, $\bar\Phi_{\rm N}=1-\Phi_{\rm N}$, $\ln$ is natural logarithm, and $\operatorname{clip}(x,l,u)=\min(\max(x,l),u)$. The indices 1 and 2 distinguish event and crater cameras. Rounding described below uses the implementation's Python or NumPy rounding.

The configuration merges known assumption values, the fields `free`, `min`, `max` and `value` for each variable, and `on` and `limit` for each gate. A truthy architecture list is filtered against the catalog. Direct evaluation takes the supplied vector and repairs its optics. It does not generally snap it. The CLI direct evaluation starts from literal defaults and casts each override to the reference type. Optimization constructs the reference through its snapping rules (§10). The web what-if uses the displayed best design and parses the edited fields. [Configuration][asmmerge], [CLI][cli], [API][server], [What-if][ui]

| Architecture | Spacecraft | Watch duration | Input or derived imaging time $T_i$ | Mission duration $M$ | Imaging interval for capacity |
| --- | --- | ---: | --- | ---: | --- |
| A | One combined watcher/imager | $W$ | User design value | $W+T_i$ | $T_i$ |
| C+ext | One watcher | $W$ | 0 | $W$ | External allocation per mission |
| C+I | Watcher and dedicated low-orbit imager | $W$ | Flash-to-imaging lag, default 0.25 yr | $W$ | $W-T_i$ |

All three compare a single watcher. The C+I imager starts in its low orbit and is sized for $M$ years there. Its yield uses the onboard-camera science route and a distinct failure timeline. [Catalog][arch], [Timeline and routing][evalpre], [Yield orchestration][evalchain]

| Variable | Key | Default bounds and step, or choices | Reference | Applies |
| --- | --- | --- | --- | --- |
| Watch altitude $h_1$ | `h1_km` | 100–30,000 km by 50 | 3000 km | All |
| Mosaic columns, rows | `cols`, `rows` | 1–6 each by 1 | 2, 3 | All |
| Mosaic orientation | `orient` | along-track or cross-track | along-track | All |
| Event focal length $f_1$ | `focal_mm` | 8–80 mm by 0.5 | 16 mm | All |
| Event aperture $D_1$ | `aperture_mm` | 5–80 mm by 0.5 | 16 mm | All |
| Watch duration $W$ | `watch_years` | 0.5–5 yr by 0.1 | 2.5 yr | All |
| Energy-cut multiplier | `img_cut` | 0.05–4 by 0.05 | 1 | All |
| Attitude source | `star_tracker` | allocation or a tracker in §2 | allocation | All |
| Imaging phase $T_i$ | `imaging_years` | 0.1–1.5 yr by 0.05 | 0.5 yr | A |
| Imaging altitude $h_2$ | `h2_km` | 100–600 km by 10 | 300 km | A, C+I |
| Imager focal length $f_2$ | `imager_focal_mm` | 200–3000 mm by 10 | 1067 mm, snapped to 1070 mm in optimization | A, C+I |
| Imager aperture $D_2$ | `imager_aperture_mm` | 40–400 mm by 5 | 190 mm | A, C+I |
| Detector | `imager_detector` | hardware catalog in §2 | GMAX3265 | A, C+I |

All applicable variables are free by default. [Design declarations][variables]

### 1.1 Repair coupled optics

Set $n_H=\operatorname{int}(\mathrm{cols})\operatorname{int}(\mathrm{rows})$, $N_1=f_1/D_1$, $N_2=f_2/D_2$. Default limits are $N_{1,\min}=0.8$, $N_{1,\max}=8$ and $N_{2,\min}=1$. Event aperture is accepted for repair purposes between $f_1/N_{1,\max}-10^{-9}$ and $f_1/N_{1,\min}+10^{-9}$. Otherwise the algorithm first tries to clamp free $D_1$ to $[f_1/N_{1,\max},f_1/N_{1,\min}]$. If it cannot, it tries to clamp free $f_1$ to $[D_1N_{1,\min},D_1N_{1,\max}]$. For A and C+I, $D_2> f_2/N_{2,\min}+10^{-9}$ triggers a clamp attempt on free $D_2$ to $[0,f_2/N_{2,\min}]$, then on free $f_2$ to $[D_2N_{2,\min},\infty)$ if needed. Each attempt intersects the allowed interval with the configured bounds. It fails if the lower end exceeds the upper by more than $10^{-9}$. A change is written and logged only if its magnitude exceeds $10^{-9}$. FNUM independently evaluates the final ratios. [Repair implementation][evalpre]

## 2. Orbit geometry, localisation and crater-camera checks

With $R=1737.4$ km, $\mu=4902.8$ km³/s² and altitude $h$,

$$
r=R+h,\qquad T=2\pi\sqrt{r^3/\mu},\qquad v=\sqrt{\mu/r},\qquad v_g=vR/r.
$$

At emission angle $e$ and at slant range $d$, respectively,

$$
\rho(h,e)=-R\cos e+\sqrt{r^2-R^2\sin^2 e},\qquad
e(h,d)=\arccos\!\left[\operatorname{clip}\!\left(\frac{r^2-R^2-d^2}{2Rd},-1,1\right)\right].
$$

For event sensor pitch $p_1=4.86\times10^{-6}$ m, the small-angle IFOV is $\theta_1=p_1/(10^{-3}f_1)$. Nadir image drift is $v_{\rm px}=v_g(h_1)/(\theta_1h_1)$ in px/s. With no selected star tracker, $\sigma_{\rm att}=48$ µrad by default. Otherwise convert the cross-boresight tracker accuracy from arcseconds and combine it with residual alignment $\sigma_{\rm align}=20$ µrad by default,

$$
\sigma_{\rm att}=\sqrt{(4.8481368\sigma_{\rm tracker,arcsec})^2+\sigma_{\rm align}^2},\qquad
\sigma_\theta=\sqrt{(c_{\rm px}\theta_1)^2+(10^{-6}\sigma_{\rm att})^2}.
$$

With $c_{\rm px}=0.10$ px and orbit knowledge $\sigma_o=150$ m by default,

$$
s_\perp=\sqrt{(\rho\sigma_\theta)^2+(\sigma_o/1000)^2},\qquad
s_\parallel=\sqrt{(\rho\sigma_\theta/\cos e)^2+(\sigma_o/1000)^2},\qquad
L_{95}(e)=2.448\max(s_\perp,s_\parallel).
$$

Report $L_{95}(0)$ and $L_{\rm edge}=L_{95}(e_{\rm max})$ in km. $L_{\rm edge}$ feeds FRAME and image cropping. The science model recalculates localisation for each flash using a signal-dependent centroid error (§5). [Orbit and localisation][geo], [Attitude selection][evalpre]

| Tracker | Cross-boresight 1σ (arcsec) | Mass per unit (kg) | Power per unit (W) |
| --- | ---: | ---: | ---: |
| allocation | Uses the attitude allocation | — | — |
| ST-16RT2 | 5.0 | 0.243 | 0.5 |
| Auriga | 5.2 | 0.57 | 2.9 |
| NST | 1.0 | 0.35 | 1.5 |
| T1 | 1.1 | 1.09 | 3.3 |
| ASTRO APS | 1.0 | 2.0 | 6.0 |

| Detector | Pitch (µm) | Horizontal pixels | Vertical pixels |
| --- | ---: | ---: | ---: |
| GMAX3265 | 3.2 | 9344 | 7000 |
| IMX455 | 3.76 | 9576 | 6388 |
| CMV12000 | 5.5 | 4096 | 3072 |
| CMV4000 | 5.5 | 2048 | 2048 |
| GMAX0505 | 2.5 | 2448 | 2048 |
| GSENSE400BSI | 11 | 2048 | 2048 |
| GMAX32152 | 3.2 | 14192 | 10640 |
| IMX411 | 3.76 | 14304 | 10748 |
| IMX461 | 3.76 | 11664 | 8750 |
| CMV50000 | 4.6 | 7920 | 6004 |
| IMX571 | 3.76 | 6244 | 4168 |
| GSENSE2020BSI | 6.5 | 2048 | 2048 |
| GSENSE6060BSI | 10 | 6144 | 6144 |

Source for both catalogs: [hardware inputs][hardware].

### 2.1 Nadir and steered pixel scale

With imager pitch $p_2$ in µm and focal length $f_2$ in mm, $\theta_2=10^{-3}p_2/f_2$ rad. At nadir $g_0=1000h_2\theta_2$ m/px. For a positive steering limit $\beta$,

$$
i=\arcsin\!\big[\min(1,(R+h_2)\sin\beta/R)\big],\qquad
\rho_2=R\sin(i-\beta)/\sin\beta,\qquad
g_\perp=1000\rho_2\theta_2,\qquad g_\parallel=g_\perp/\cos i.
$$

For $\beta\le0$, both steered scales are $g_0$. The Airy radius and scale used for confirmation are

$$
r_{\rm Airy}=\frac{1.22(10^{-9}\lambda_{\rm diff,nm})(1000h_2)}{D_2/1000},\quad
u=\frac{r_{\rm Airy}}{g_0},\quad
q_{\rm opt}=\max\!\left(1,\frac{\sqrt{1+u^2}}{\sqrt{1+u_{\rm ref}^2}}\right),\quad
g_{\rm conf}=\max(g_\parallel q_{\rm opt},g_{\rm archive}).
$$

Defaults are $\beta=20^\circ$, $\lambda_{\rm diff}=650$ nm, $u_{\rm ref}=1.39$, $g_{\rm archive}=0.90$ m. C+ext uses $g_{\rm conf}=0.9$ m inside yield. [Steered scales][imager], [Confirmation scale][evalpre], [External scale][scirate]

### 2.2 Radiometry and frame

At minimum solar elevation $\epsilon_{\min}$, evaluate the Lambertian band radiance $L$, exposure time $t_{\rm exp}$ and mean photoelectrons $n_e$,

$$
\begin{aligned}
L&=\rho_{\rm refl}E_{\rm band}\max(0,\sin\epsilon_{\min})/\pi,\\
t_{\rm exp}&=s_{\rm smear}g_0/[1000v_g(h_2)],\qquad A=\pi(D_2/2000)^2,\\
n_e&=\frac{LA\theta_2^2t_{\rm exp}\lambda_{\rm rad}}{h_{\rm P}c_{\rm light}}\eta_{\rm T,QE},\qquad
\mathrm{SNR}=\sqrt{\max(0,n_e)} .
\end{aligned}
$$

Here $h_{\rm P}=6.62607015\times10^{-34}$ J s and $c_{\rm light}=2.99792458\times10^8$ m/s. Defaults are $\epsilon_{\min}=20^\circ$, $\rho_{\rm refl}=0.12$, $E_{\rm band}=185$ W/m², $\eta_{\rm T,QE}=0.4$, $\lambda_{\rm rad}=550$ nm and $s_{\rm smear}=0.5$ px. The imager frame short side is $F=\min(n_x,n_y)\theta_2h_2$ km and FRAME uses $F/(2L_{\rm edge})$. C+ext instead supplies default $F=5$ km and no imager SNR. SNR represents photon shot noise alone. [Imager formulas][imager], [Gate wiring][evalpre]

## 3. Watched dark-surface share, range histogram and spatial precision

Coverage rounds $h_1$ to 0.1 km, $f_1$ to 0.01 mm, and uses integer column and row counts. With $a=R+h_1$, $n=\sqrt{\mu/a^3}$ and $T=2\pi/n$, the time step is 3,600 s in screen mode or $\min(600,T/60)$ s in full mode. The code samples $t_j=j\Delta t$ from zero through $\operatorname{round}(365.25\,86400/\Delta t)-1$. It processes at most 400 time samples per chunk and rotates the lunar surface using $T_{\rm sid}=27.321661$ d. [Coverage sampling][coverage], [Imported constants][covhelpers]

### 3.1 Surface grid and watcher frame

For each lower band edge $\ell=-90^\circ,-80^\circ,\ldots,80^\circ$, place six midpoints in sine latitude and 48 evenly spaced longitude midpoints,

$$
\phi_i=\arcsin\!\left[\sin\ell+\frac{i+0.5}{6}(\sin(\ell+10^\circ)-\sin\ell)\right],\qquad
\lambda_j=(j+0.5)2\pi/48 .
$$

There are $18\cdot6\cdot48=5184$ points. For the area weights, recompute $\ell$ by flooring latitude in degrees, clipped to $[-89.999,89.999]$, to a multiple of 10. Assign $\widetilde w_i=(\sin(\ell+10^\circ)-\sin\ell)/288$, then $w_i=\widetilde w_i/\sum_k\widetilde w_k$. The body-fixed unit vector is $\mathbf u(\phi,\lambda)=(\cos\phi\cos\lambda,\cos\phi\sin\lambda,\sin\phi)$. At time $t$,

$$
\begin{aligned}
\mathbf P_i &= R R_z(2\pi t/T_{\rm sid})\mathbf u_i,\qquad \widehat{\mathbf P}_i=\mathbf P_i/R,\\
\widehat{\mathbf r}&=(\cos nt,0,\sin nt),\qquad \widehat{\mathbf v}=(-\sin nt,0,\cos nt),\\
\mathbf S&=a\widehat{\mathbf r},\qquad \widehat{\mathbf z}_b=-\widehat{\mathbf r},\quad
\widehat{\mathbf x}_b=\widehat{\mathbf v},\quad \widehat{\mathbf y}_b=\widehat{\mathbf z}_b\times\widehat{\mathbf x}_b.
\end{aligned}
$$

The Sun direction is $\mathbf s=\mathbf u(\delta,\lambda_s)$ with $\lambda_s=2\pi t/(365.25\,86400)$ and $\delta=1.54^\circ\sin\lambda_s$. A point is dark if $\widehat{\mathbf P}_i\cdot\mathbf s<0$. Put $\mathbf V_i=\mathbf P_i-\mathbf S$, $d_i=\|\mathbf V_i\|$, and $\widehat{\mathbf d}_i=\mathbf V_i/d_i$. A point qualifies for a camera test if it is dark and $-\widehat{\mathbf P}_i\cdot\widehat{\mathbf d}_i\ge\cos65^\circ$. The Moon hides the Sun from the watcher if $b_s=\mathbf S\cdot\mathbf s<0$ and $\|\mathbf S-b_s\mathbf s\|<R$. [Grid][bands], [Orbit, solar and night geometry][coverage]

### 3.2 Mosaic acceptance, exposure and range

The full fields of view are $F_x=2\arctan(1280p_1/(2\cdot10^{-3}f_1))$ and $F_y=2\arctan(720p_1/(2\cdot10^{-3}f_1))$. Cross-track orientation swaps $F_x,F_y$ and the supplied column/row counts. For zero-based head indices $(i,j)$ and resulting counts $C,J$,

$$
\alpha=\big(i-(C-1)/2\big)F_x(1-0.05),\qquad \beta_h=\big(j-(J-1)/2\big)F_y(1-0.05).
$$

In watcher coordinates the boresight, horizontal and vertical axes are

$$
\mathbf b=(\sin\alpha\cos\beta_h,\sin\beta_h,\cos\alpha\cos\beta_h),\qquad
\mathbf h_x=(\cos\alpha,0,-\sin\alpha),\qquad \mathbf h_y=\mathbf b\times\mathbf h_x.
$$

Project line of sight and Sun onto $(\widehat{\mathbf x}_b,\widehat{\mathbf y}_b,\widehat{\mathbf z}_b)$. For $z_h=\widehat{\mathbf d}_{i,b}\cdot\mathbf b$, a head accepts a point if

$$
\begin{aligned}
z_h&>0,\\
|\widehat{\mathbf d}_{i,b}\cdot\mathbf h_x|&\le z_h\tan(F_x/2),\\
|\widehat{\mathbf d}_{i,b}\cdot\mathbf h_y|&\le z_h\tan(F_y/2),\\
(\mathbf s_b\cdot\mathbf b&<\cos40^\circ)\;\lor\;(\text{Sun hidden}) .
\end{aligned}
$$

Count each qualifying point/time once if any head accepts it. Add $\Delta t/3600$ h to exposure $H_i$ and $w_i$ to its range bin. Use 48 linearly spaced bins between $h_1$ and $\sqrt{a^2-R^2}$. Annualise $H_i$ by $365.25/\mathrm{days}$ (the normal run uses one Julian year). Range weights are area- and exposure-weighted up to the common time step. For each band report the minimum $H_i$, then the smallest minimum $H_{\rm worst}$. The calibrations are

$$
\phi_{\rm geom}=\frac{\sum_iH_iw_i}{8766},\qquad
k_\phi=0.0639/\phi_{\rm geom,ref},\qquad \phi=k_\phi\phi_{\rm geom},
$$

$$
H_{\rm worst,scaled}=H_{\rm worst}
\begin{cases}
306.1/H_{\rm worst,ref}&H_{\rm worst,ref}>0,\\
1&\text{otherwise}.
\end{cases}
$$

Both references use the same fidelity at $(3000\,\mathrm{km},16\,\mathrm{mm},2,3,\text{along-track})$. The range histogram and Fisher matrix use unscaled exposure weights. The worst-band result is diagnostic. [Axes and FOV][covhelpers], [Coverage loop][coverage], [Calibration and outputs][covout]

### 3.3 MO-002 from Poisson Fisher information

Let $q_i=H_iw_i/\sum_jH_jw_j$, $x_i=\sin\phi_i$, and $c_i=\cos\phi_i\cos(\lambda_i-270^\circ)$. The log-rate basis and Fisher matrix per detection are

$$
\mathbf g_i=(1,x_i,\tfrac12(3x_i^2-1),c_i)^\top,\quad
P_4(x_i)=(35x_i^4-30x_i^2+3)/8,\quad
F_1=\sum_i q_i\mathbf g_i\mathbf g_i^\top,\quad \Sigma=F_1^{-1}.
$$

Append $P_4$ to get covariance $\Sigma_4$ from the five-column model. The four-column function returns pole/equator $1.5\sqrt{\Sigma_{22}}$, apex/antapex $2\sqrt{\Sigma_{33}}$, north/south $2\sqrt{\Sigma_{11}}$ and mean-rate $\sqrt{\Sigma_{00}}$ using zero-based indices. The explorer uses the five-column pole/equator result and four-column apex/antapex result,

$$
\begin{aligned}
\mathbf c&=(0,0,1.5,0,0.625)^\top,\\
\sigma_{\rm PE}&=\sqrt{\mathbf c^\top\Sigma_4\mathbf c}/\sqrt{\max(F_{\rm nominal},10^{-9})},\\
\sigma_{\rm AA}&=2\sqrt{\Sigma_{33}}/\sqrt{\max(F_{\rm nominal},10^{-9})}.
\end{aligned}
$$

$F_{\rm nominal}$ is the expected nominal-sensor flash count (§6). A zero exposure sum or singular inversion leaves the relevant precision infinite. G3 uses the larger of the two log-rate contrast uncertainties. There is no spatial completeness gate on the minimum band hours. [Fisher matrix][fish], [Exposure weights and failure handling][covout], [G3 wiring][evalgates]

## 4. Imaging access and target capacity

### 4.1 Access from polar-orbit passes

For A, the access window is the low-orbit imaging duration. For C+I it is the lag $T_i$. Inputs are rounded before simulation and cache lookup: $h_2$ to 0.1 km, steering and both Sun elevations to 0.01°, and $D=365.25T_i$ to 0.001 d. Initial node $\Omega=0$. Define

$$
s=\frac{R+h_2}{R}\sin\beta,\qquad
\eta=\begin{cases}\beta&s<1\\ \arcsin(R/(R+h_2))&s\ge1,\end{cases}\qquad
r_{\rm reach}=\begin{cases}\arcsin(\min(s,1))-\eta&\beta>0\\0&\beta\le0.\end{cases}
$$

Evaluate 90 latitude by 180 longitude cells at centres of a 2° grid. At signed row latitude $\phi_i$, the longitudinal half-width is $\min(\pi,r_{\rm reach}/\cos\phi_i)$ when $\cos\phi_i>10^{-9}$, otherwise $\pi$. Set $\omega_M=2\pi/27.3217$ rad/d, $\omega_S=2\pi/365.25$ rad/d, $T_d=T(h_2)/86400$. For $k=0,\ldots,\lceil D/T_d\rceil-1$ and pass $p=0,1$, take $u=\phi_i$ or $\pi-\phi_i$, respectively, adding $2\pi$ if $u<0$. Then

$$
\begin{aligned}
t_{kp}&=(k+u/(2\pi))T_d,\qquad \lambda_{\rm tr}=\Omega+p\pi-\omega_M t_{kp},\\
\lambda_\odot&=(\omega_S-\omega_M)t_{kp},\qquad \delta_\odot=1.54^\circ\sin(\omega_S t_{kp}),\\
s_\epsilon&=\sin\phi_i\sin\delta_\odot+\cos\phi_i\cos\delta_\odot\cos(\lambda_j-\lambda_\odot),\\
\Delta\lambda&=\left|(\lambda_j-\lambda_{\rm tr}+\pi)\bmod 2\pi-\pi\right|.
\end{aligned}
$$

A hit requires $t_{kp}\le D$, $\Delta\lambda\le$ half-width $+10^{-12}$, and $\sin\epsilon_{\min}\le s_\epsilon\le\sin\epsilon_{\max}$ (defaults 20° and 70°). Store the earliest hit per cell, initially infinity. The row access is the finite-hit fraction. Nonpositive reach or a reversed or zero-width Sun window returns all zero rows. North and south rows at equal absolute latitude are averaged into 45 values $a_i$. The science model interpolates these values at the site's absolute latitude. The UI's accessible area is $\sum_i a_i\cos\phi_i/\sum_i\cos\phi_i$. C+ext supplies an external share later. [Access simulation][access], [Area-weighted summary][evalchain]

### 4.2 Data-volume and pointing limits

For imaging duration $T_{\rm cap}=T_i$ (A) or $W-T_i$ (C+I), let $D_{\rm cap}=365.25T_{\rm cap}$ days. For crop margin $m_{\rm crop}=1.2$,

$$
\begin{aligned}
\ell_{\rm crop}&=2 L_{\rm edge}\cdot1000m_{\rm crop},\\
N_{\rm px}&=\begin{cases}\min(n_xn_y,(\ell_{\rm crop}/g_0)^2)&\text{crop mode, default}\\
n_xn_y&\text{full frame},\end{cases}\\
B_{\rm site}&=N_{\rm px}b_{\rm px}n_{\rm img}/c_{\rm comp},\\
B_{\rm day}&=10^6 R_{\rm link,Mbit/s}t_{\rm contact,h/day}\,3600\eta_{\rm link},\\
N_{\rm data}&=D_{\rm cap}B_{\rm day}/B_{\rm site}.
\end{aligned}
$$

Defaults are 12 bits/px, lossless compression factor 2, one image per site, 2 Mbit/s, 4 h/day and link efficiency 0.8. The pointing estimate and final cap are

$$
t_{\rm target}=\beta_{\rm deg}/\omega_{\rm slew,deg/s}+t_{\rm settle}+t_{\rm exp},\qquad
N_{\rm agility}=\frac{D_{\rm cap}\,86400 f_{\rm sunlit} f_{\rm duty}}{t_{\rm target}},\qquad
N_{\rm cap}=\min(N_{\rm data},N_{\rm agility}).
$$

Defaults are 1 deg/s, 10 s settle, sunlit share 0.5 and imaging duty 0.5. A tie is labelled data-limited. Further outputs are $N_{\rm px}/10^6$, $B_{\rm site}/10^6$, $B_{\rm day}/10^9$, $B_{\rm day}/B_{\rm site}$ and $T(h_2)/3600$. The period is reporting-only. The capacity uses a continuous count, without a specific target schedule or storage simulation. §6 shows how it limits pair yield. C+ext substitutes 1,000 sites per mission by default. [Capacity equations][capacity], [Input defaults][asmdetail], [Capacity factor][evalchain]

## 5. Synthetic flash population, detection and crater association

### 5.1 Draw matched impact and observing samples

For each sensor case, the same deterministic underlying impact population is reused when its defining parameters match. The default size is $n_{\rm pop}=400\,000$. Start NumPy's generator at seed 20261113. First sample integer rows with replacement from `observed_background_samples.npz`, retaining the joint reference slant range $d_{0,i}$, relative earthshine $\mathrm{es}_{\rm rel,i}$, latitude $\phi_i$, and near/far indicator. The latter is stored and unused in the live yield calculation. Earthshine in the $f/1$ lookup convention is $\mathrm{es}_i=18519.7\,\mathrm{es}_{\rm rel,i}$ electrons/s/pixel. Next draw log energy $x_i$, log crater diameter $y_i$, and log decay $\ell_{\tau,i}$ in that order,

$$
\begin{aligned}
x_{\rm low}&=\ln300,\quad a_0=\ln d_{\rm ref}-\alpha\ln E_{\rm ref},\quad b_0=\alpha s_{\rm nom},\\
x_i&=x_{\rm low}+{\rm Exp}(\text{scale}=1/b_0),\\
y_i&=a_0+\alpha x_i+\mathcal N(0,\sigma^2_{\ln D}),\\
\ell_{\tau,i}&\sim U[\ln0.03,\ln1].
\end{aligned}
$$

The inputs are $\alpha=0.30$, $d_{\rm ref}=4.3$ m, $E_{\rm ref}=8.49\times10^4$ J, $\sigma_{\ln D}=0.252$, $s_{\rm nom}=3.25$. Energy $E_i=e^{x_i}$ is in J, diameter $e^{y_i}$ in m and $\tau_i=e^{\ell_{\tau,i}}$ in s. Per impact use the importance weight at an alternative slope $s$,

$$
b=\alpha s,\qquad
w_i(s)=\frac{b}{b_0}\exp[-(b-b_0)(x_i-x_{\rm low})].
$$

Stable-sort reference ranges. The sample at zero-based rank $j$ gets quantile $(j+0.5)/n_{\rm pop}$. Form the design CDF from the rounded histogram as $(0,\operatorname{cumsum}(w_{\rm range}))/\sum w_{\rm range}$, then obtain $d_i$ by linear interpolation of the rounded bin edges against the CDF. If the weight sum is nonpositive, every draw gets the last bin edge. This couples the new range monotonically to the original range while retaining the original sampled earthshine and latitude. [Population and weights][scipop], [Range mapping][rangemap], [Imported constants][jointconst]

### 5.2 Flash-detection lookup

For each sensor there are tables at $(n_H,D_{\rm tab}\,\mathrm{[mm]})=(1,16),(2,16),(4,16),(6,16),(15,25),(28,35),(60,50)$. Sensor families are nominal, pessimistic and measured, keyed as `m636`. The loader first checks the main event-response JSON for a sensor tag, then checks the architecture-trade data directory followed by the explorer's validation data. Each table uses a rectangular data cube with sorted unique axes $I_0,\tau,E$, filled from each row's `p_detect` and initialised to zero. At each $(I_0,\tau)$ it runs equal-weight isotonic regression along increasing $E$. Whenever a preceding block has larger probability than the next one, pool them into their weighted mean and repeat, then expand the block values. The optimizer does not bootstrap the table rows. [Table loading and lookup][detection], [Isotonic fit and interpolation][dettable]

For sensor dark current $d_{\rm fA}$ (nominal 1, pessimistic 5.55, measured 1.1), define

$$
I_{0,i}=\frac{d_{\rm fA}10^{-15}}{1.602\times10^{-19}}+\mathrm{es}_i/N_1^2,\qquad
x_{i,{\rm tab}}=x_i+2\ln(3750/d_i)+2\ln(D_1/D_{\rm tab}).
$$

At each of the bracketing tables interpolate at $(\ln I_{0,i},\ell_{\tau,i},x_{i,{\rm tab}})$. On each log axis $g$, choose the lower index $j=\operatorname{clip}(\operatorname{searchsorted}(g,v)-1,0,|g|-2)$ and upper weight $\xi=\operatorname{clip}((v-g_j)/(g_{j+1}-g_j),0,1)$. Sum the eight corner values with products of the three left/right weights. Strictly below the table's minimum energy the result is zero. Above its maximum energy, and beyond either end of the background and decay axes, the corresponding endpoint is held. Form $u=\ln\operatorname{clip}(n_H,1,60)$ and choose the neighbouring log-count values $u_j,u_{j+1}$ with the same lower-index rule. The final detection probability is

$$
\xi_H=(u-u_j)/(u_{j+1}-u_j),\qquad p_{f,i}=(1-\xi_H)P_j+\xi_H P_{j+1}.
$$

Zero-weight tables are skipped. All seven checked-in tables per family share the following background nodes in e⁻/s/px: nominal 6500, 13000, 25000 and 40000, pessimistic 40000 and 60000, measured 13000, 25000 and 40000. Each has four decay nodes, nine energy nodes and 40 trials per cell (§12). The dark-current term is independent of f-number. The aperture and range corrections apply separately to the query energy of each table. The live population is integrated at each draw's decay, rather than at an average $\tau$. [Detector scaling][detection], [Table interpolator][dettable]

### 5.3 Per-flash centroid and accessible sites

For each sensor case, take $\ell_{S,i}=x_i-2\ln d_i$ as a log-signal proxy. Sort by this value and accumulate $w_i(s_{\rm nom})p_{f,i}$. If the total weight is positive, $\ell_{S,50}$ is the first ordered signal at which the cumulative weight reaches half its total. Otherwise use the ordinary median $\ell_S$. Now

$$
\begin{aligned}
c_i&=\operatorname{clip}\!\left[c_{\rm med}\exp[-(\ell_{S,i}-\ell_{S,50})/2],c_{\rm floor},c_{\rm cap}\right],\\
\sigma_{\theta,i}&=\sqrt{(c_i\theta_1)^2+(10^{-6}\sigma_{\rm att})^2},\\
r_{95,i}&=\max\!\left(0.05,\;2.448\sqrt{\left[\frac{\sigma_{\theta,i}d_i}{\cos e(h_1,d_i)}\right]^2+(\sigma_o/1000)^2}\right)\quad\mathrm{km}.
\end{aligned}
$$

The defaults for $c_{\rm med},c_{\rm floor},c_{\rm cap}$ are 0.10, 0.02 and 1.0 px. Define $a_i$ by interpolating the absolute-latitude access profile for A and C+I, holding end values outside its grid. Set $a_i=1$ for C+ext at this stage. With reference threshold $E_{\rm img,ref}=2.03\times10^4$ J and the chosen cut multiplier $c_{\rm cut}$,

$$
E_{\rm cut}=c_{\rm cut}E_{\rm img,ref}(g_{\rm conf}/0.9)^{1/\alpha},\qquad
I_i=\mathbf 1\{x_i\ge\ln E_{\rm cut}\}.
$$

The indicator uses the simulated true energy and applies to selected sites, true pairs and false pairs. [Per-flash calculations and cut][scirate], [Range localisation][geo]

### 5.4 Normalise the population to the lunar crater rate

The normalisation integrates the probability of diameter at least 10 m above the sampling lower energy,

$$
P_{10}(s)=\int_{x_{\rm low}}^{x_{\rm low}+100}b\,e^{-b(x-x_{\rm low})}
\bar\Phi_{\rm N}\!\left(\frac{\ln10-a_0-\alpha x}{\sigma_{\ln D}}\right)\,dx .
$$

This is numerical quadrature with interval limit 500 and break point $\ln E_{\rm ref}$. The default whole-Moon normalisation is $N_{10}=184$ craters per year with a 46 yr⁻¹ uncertainty (§6). [Crater normalisation][scinorm]

### 5.5 True pairs, false pairs, selected sites and flashes

For confirmation multiplier $k$, ceiling $c_{\max}$, width $k_w=0.15$ and pixel scale $g=g_{\rm conf}$, the confirmation probability of each simulated crater is

$$
P_{c,i}=c_{\max}\Phi_{\rm N}\left(\frac{y_i-\ln(kg)}{k_w}\right).
$$

The density of detectable unrelated craters and its Poisson mean inside a flash error circle after $T_{\rm archive}=20$ yr are

$$
\begin{aligned}
\rho_{\rm u}&=\frac{N_{10}}{A_{\rm Moon}}
\int_{\ln0.5}^{\ln1000}s\,e^{-s(y-\ln10)}
c_{\max}\Phi_{\rm N}\left(\frac{y-\ln(kg)}{k_w}\right)\,dy,\\
\lambda_i&=\rho_{\rm u}\pi r_{95,i}^2T_{\rm archive},\qquad
A_{\rm Moon}=3.79\times 10^7\ \mathrm{km^2}.
\end{aligned}
$$

The unrelated integral uses a quadrature interval limit of 400. With nominal observing availability $f_{\rm avail}$, localisation fraction $p_{\rm loc}$ and before-image fraction $f_{\rm before}$,

$$
K=\frac{N_{10}f_{\rm avail}p_{\rm loc}f_{\rm before}}{P_{10}(s)n_{\rm pop}},\qquad
\begin{aligned}
T_{\rm true}&=K\sum_i w_i p_{f,i}a_i I_i P_{c,i}e^{-\lambda_i},\\
T_{\rm false}&=K\sum_i w_i p_{f,i}a_i I_i(1-P_{c,i})\lambda_i e^{-\lambda_i},\\
S_{\rm rate}&=p_{\rm loc}\frac{K}{f_{\rm before}p_{\rm loc}}\sum_i w_i p_{f,i}I_i,\\
F_{\rm rate}&=\frac{K}{f_{\rm before}p_{\rm loc}}\sum_i w_i p_{f,i},\\
C_{\rm false}&=T_{\rm false}/\max(T_{\rm true}+T_{\rm false},10^{-30}).
\end{aligned}
$$

These rates are per year at $\phi=1$. The true term requires zero competing craters, and the false term requires exactly one when the true crater goes unconfirmed. The code evaluates the divisions and multiplications in the order shown by $K/(f_{\rm before}p_{\rm loc})$ above mathematically, via two successive divisions. The selected-site count uses no access, confirmation or scheduling factor. It does carry the localisation fraction. The flash count carries neither the energy cut nor localisation fraction. [Association and rate sums][scinorm]

For the nominal deterministic rate use each declared nominal parameter. Also make a $5\times5$ grid on equally spaced $s$ and $k$ axes over the respective minima and maxima of all three scenario values. Each cell stores $T_{\rm true}/N_{10}$ with $f_{\rm avail}=p_{\rm loc}=f_{\rm before}=c_{\max}=1$, default or configured central $N_{10}$, and the same detection, access, per-flash geometry and cut. Unit ceiling also enters $\lambda_i$ at these grid points. Diagnostic outputs include the unweighted mean $p_f$, median $d_i$, median $r_{95,i}$, and representative $E_{50}$. For $E_{50}$, use 60 evenly spaced log-energy edges from sample minimum to the 99.9th percentile. Return the exponential of the lower edge of the first nonempty bin with average $p_f\ge0.5$, or NaN if none. [Grid and reported diagnostics][scirate], [Energy statistic][rangemap]

## 6. Mission yield, reliability and gate probabilities

### 6.1 Scenario draws

Draw 20,000 independent uniforms per parameter, in the table order, with seed 20261201. The tuple is stored as (nominal, pessimistic, optimistic). For all seven draws, let $l=\min(\mathrm{pes},\mathrm{opt})$, $u=\max(\mathrm{pes},\mathrm{opt})$, $m=\operatorname{clip}(\mathrm{nom},l,u)$ and use

$$
\operatorname{Tri}(z)=
\begin{cases}
l+\sqrt{z(u-l)(m-l)}&z<(m-l)/(u-l),\\
u-\sqrt{(1-z)(u-l)(u-m)}&\text{otherwise}.
\end{cases}
$$

| Draw order | Factor | Nominal | Pessimistic | Optimistic |
| --- | --- | ---: | ---: | ---: |
| 1 | Observing availability $f_{\rm avail}$ | 0.70 | 0.60 | 0.80 |
| 2 | Containment $p_{\rm loc}$ | 0.95 | 0.90 | 0.98 |
| 3 | Scheduling success $p_{\rm sched}$ | 0.90 | 0.80 | 0.95 |
| 4 | Before-image fraction $f_{\rm before}$ | 0.80 | 0.60 | 0.90 |
| 5 | Confirmation ceiling $c_{\max}$ | 0.85 | 0.65 | 0.95 |
| 6 | Confirmation factor $k$ | 3.5 | 5.0 | 3.0 |
| 7 | Crater index $s$ | 3.25 | 2.8 | 3.6 |

A further uniform $z_{10}$ produces $N_{10,j}=\max[50,N_{10}+\sigma_{10}\Phi_{\rm N}^{-1}(\operatorname{clip}(z_{10},10^{-6},1-10^{-6}))]$. Interpolate the §5 grid bilinearly in $(s_j,k_j)$ after taking the log of values floored at $10^{-30}$, then exponentiate to get $B_j$. For onboard imaging the scheduling multiplier is $A_j=p_{{\rm sched},j}f_{\rm sched}/p_{\rm sched,nom}$, where $f_{\rm sched}=0.90$ by default. For C+ext the multiplier is $A_j=f_{\rm ext}$, default 0.5. If $f_{\rm scale}$ is `availability_scale`, default 1, the mission's adjusted rate per year per unit watched share is

$$
\begin{aligned}
Y_j^{(0)}&=N_{10,j}\,f_{{\rm avail},j}\,f_{\rm scale}\,p_{{\rm loc},j}\,A_j\,f_{{\rm before},j}\,c_{\max,j}\,B_j,\\
f_{\rm false/true}&=\frac{C_{\rm false}}{\max(1-C_{\rm false},10^{-9})},\\
Y_j&=Y_j^{(0)}\max(0,1-f_{\rm false/true}).
\end{aligned}
$$

The contamination ratio per sensor case is calculated once at the nominal setting of §5 and applied across its 20,000 draws. In C+ext, the nominal terms see full geometric access in §5, and the external fraction enters through $A_j$. [Scenario defaults][asmconstants], [Triangular inverse][tri], [Rate draws][failure], [Contamination penalty][evalchain]

### 6.2 Nominal counts and capacity penalty

Use the deterministic rates $S_{\rm rate},F_{\rm rate}$ for each sensor case,

$$
S_{\rm selected}=S_{\rm rate}\phi W f_{\rm scale},\qquad
F_{\rm mission}=F_{\rm rate}\phi W f_{\rm scale}.
$$

Scale the mean pair count using the capacity factor

$$
c_{\rm cap}=
\begin{cases}
\min(1,N_{\rm cap}/\max(S_{\rm selected},10^{-9}))&\text{A and C+I},\\
\min(1,N_{\rm ext,max}/\max(S_{\rm selected}f_{\rm ext},10^{-9}))&\text{C+ext}.
\end{cases}
$$

The C+I denominator uses the whole watch duration even though the last lag contributes no pairs. The reported deterministic no-failure pair summary is $\operatorname{median}(Y_j)\phi W_{\rm pair}c_{\rm cap}$ with $W_{\rm pair}=W-T_i$ for C+I and $W$ otherwise. It is separate from the median of the sampled Poisson totals. Nominal flash counts used by G3 and DATA are mission expectations before failures. [Capacity and reporting][evalchain], [G3 and DATA][evalgates]

### 6.3 Reliability and route-specific exposure

The annual survival default is $p_y=\operatorname{round}(0.90^{1/3.5},5)$. For $p_y<1$, use $\lambda=-\ln p_y$, otherwise zero. Report $p_{\rm one}=e^{-\lambda M}$ and $p_{\rm all}=p_{\rm one}^{n_{\rm sc}}$. With separate reliability, REL uses $p_{\rm one}$ for one spacecraft or for C+I in `each spacecraft` mode, and $p_{\rm all}$ for C+I in `both spacecraft together` mode. In this branch the yield Monte Carlo uses zero hazard. With failures inside the pair gates REL is absent and yield uses $\lambda$. [Hazard and defaults][asmmerge], [Reliability branching][evalchain]

For pair sampling, restart the generator at 20261206. If the pair hazard $\lambda'>0$, draw watcher/combined failure time $T_f\sim{\rm Exp}(1/\lambda')$ in the scale convention, plus a separate independent imager time $T_g$ for C+I. With zero hazard use infinity. Let $t_w=\min(T_f,W)$. The route-specific exposure and pair-count distribution are

$$
\begin{aligned}
X_A&=\phi t_w\operatorname{clip}\big((\min(T_f,W+T_i)-W)/T_i,0,1\big),\\
X_{\rm ext}&=\phi t_w,\\
X_{C+I}&=\phi\min\big(t_w,\max(0,\min(T_g,W)-T_i)\big),\\
K_j&\sim\operatorname{Poisson}(Y_jX_jc_{\rm cap}).
\end{aligned}
$$

The external asset has no explicit failure draw. For A, a failure before or at the end of watching yields zero exposure in the pair draw, since the same spacecraft images later. The onboard-camera route uses a linear completed-imaging fraction after watching. C+I clips the last opportunity by both mission end and imager failure, shifted by the lag. Summarise $K$ by its NumPy 10th, median and 90th percentiles and $P_m=20\,000^{-1}\sum_j\mathbf1\{K_j\ge m\}$ for $m=30,40,80,100$. Only $P_{40}$ and $P_{100}$ enter the gates. The gating sensor set is nominal+pessimistic by default, with alternatives nominal, measured, and nominal+measured. Nominal is always evaluated for G3, DATA and the result, regardless of the pair-gating set. [Failure draws and statistics][failure], [Sensor selection][evalpre], [Evaluator][evalchain]

## 7. Propulsion, payload and spacecraft mass

### 7.1 Capture, transfer and keeping

With arrival excess speed $v_\infty=0.8$ km/s by default, circular capture at altitude $h$ costs

$$
\Delta v_{\rm cap}(h)=1000\left[\sqrt{v_\infty^2+2\mu/(R+h)}-\sqrt{\mu/(R+h)}\right].
$$

For A, put $r_j=R+h_j$, $a_t=(r_1+r_2)/2$. The circular-to-circular Hohmann transfer costs

$$
\Delta v_{12}=1000\sum_{j=1}^2\left|\sqrt{\mu/r_j}-\sqrt{\mu(2/r_j-1/a_t)}\right|.
$$

The watch keeping table gives a rate $K_{\rm tab}(h_1,e_{\max},W,\mathrm{case})$. Select the mean or worst initial node, default mean, with $e_{\max}=0.05$. Clamp altitude, eccentricity threshold and duration at their table endpoints. For each relevant table slice interpolate the rate linearly against $\ln h_1$, then linearly against $e_{\max}$, then linearly against duration $W$. The input data also include full-run averages, used by the helper when duration is omitted. Live spacecraft mass always supplies $W$. The propagation that creates the table is in §13. The implemented watch and low-orbit rates are

$$
\begin{aligned}
K_{\rm watch}&=m_K\max\!\left(K_{\rm tab},K_{\rm ref}(h_{\rm ref}/\max(h_1,1))^\gamma\right),\\
K_{\rm low}&=K_{\rm ref}(h_{\rm ref}/h_2)^\gamma .
\end{aligned}
$$

Defaults are $m_K=1$, $K_{\rm ref}=130$ m/s/yr, $h_{\rm ref}=50$ km, $\gamma=0.82$. The low-orbit line in the spacecraft model uses only this power law. Let $d_c=40$ m/s and $m_v=0.10$ be the default correction/disposal allowance and fractional $\Delta v$ margin.

| Spacecraft kind | Unmargined $\Delta v$ in m/s |
| --- | --- |
| A | $\Delta v_{\rm cap}(h_1)+K_{\rm watch}W+\Delta v_{12}+K_{\rm low}T_i+d_c$ |
| C | $\Delta v_{\rm cap}(h_1)+K_{\rm watch}W+d_c$ |
| I | $\Delta v_{\rm cap}(h_2)+K_{\rm low}M+d_c$ |

Multiply the sum by $1+m_v$. The margin line is the difference of the total and the original sum. No additional plane-change burn is included. [Orbital manoeuvres][geo], [Keeping interpolator][keeplive], [Spacecraft allocation][mass]

### 7.2 Payload and power adjustments

For aperture ratio $r_D=D/D_{\rm ref}$ and reference mass $m_{\rm ref}$ define

$$
m_{\rm optics}(D,D_{\rm ref},m_{\rm ref})=m_{\rm ref}r_D^3
\begin{cases}
2&r_D<0.5,\\
1&r_D\ge0.5.
\end{cases}
$$

The event-head mass is $m_H=0.5+m_{\rm optics}(D_1,25,0.4)$ kg by default. The separate processing and bias allocation is 3 kg. A watcher carries $m_E=n_Hm_H+3$. The imager mass is $m_C=m_{\rm optics}(D_2,190,12.1)$ kg for onboard imaging. Payload is $m_P=m_E+m_C$ for A, $m_E$ for C, and $m_C$ for I. Only A and C receive tracker and event-head power changes. If a tracker is selected, compare two units against the reference catalog unit (default NST),

$$
\Delta m_{\rm ADCS}=2(m_{\rm sel}-m_{\rm ref}),\qquad \Delta P_{\rm ADCS}=2(P_{\rm sel}-P_{\rm ref}).
$$

Allocation makes both tracker changes zero. On A and C, $\Delta P=(n_H-n_{H,0})P_H+\Delta P_{\rm ADCS}$ and $\Delta m_{\rm power}=\kappa_P\Delta P$ with default $n_{H,0}=6$, $P_H=1$ W, $\kappa_P=0.13$ kg/W. On I all the adjustments are zero. $m_{\rm extra}=\Delta m_{\rm ADCS}+\Delta m_{\rm power}$ goes into nominal bus mass. [Optics mass scale][hardware], [Payload and power][mass]

### 7.3 S15 bottom-up sizing

| S15 nominal line (kg) | A | C | I |
| --- | ---: | ---: | ---: |
| Propulsion | 15 | 9 | 12 |
| ADCS | 10 | 8 | 10 |
| Power | 13 | 10 | 13 |
| Data handling | 4 | 4 | 4 |
| Telecom | 6 | 6 | 6 |
| Thermal | 5 | 4 | 5 |
| Harness | 6 | 4 | 5 |
| Structure | 26 | 16 | 20 |
| Sum | 85 | 61 | 75 |

The A and C lines are editable. I imports the fixed sum. On A and C, subtract $\kappa_H(n_{H,0}-n_H)$ with default $\kappa_H=0.5$ kg/head from the sum and add $m_{\rm extra}$. On I use the unadjusted sum. With default payload and bus margins $m_p=0.20$, $m_b=0.10$, $I_{\rm sp}=300$ s and $g_{\rm std}=9.80665$ m/s²,

$$
m_{\rm dry}=(1+m_p)m_P+(1+m_b)m_{\rm bus},\qquad
m_{\rm wet}=m_{\rm dry}\exp[\Delta v/(g_{\rm std}I_{\rm sp})],\qquad
m_{\rm prop}=m_{\rm wet}-m_{\rm dry}.
$$

The S15 branch has no workbook system margin or propellant residual factor. [S15 line values][busdefaults], [Fixed imager allocation][busI], [S15 mass][mass]

### 7.4 Workbook sizing

Set default system margin $m_s=0.20$, harness share $f_h=0.05$, propellant residual factor $f_r=0.02$. The Ekpo subsystem weights are 22.38 structure/mechanisms, 16.42 electrical power, 11.27 dry propulsion, 7.81 ADCS, 5.23 TT&C, 5.23 OBDH, and 2.67 thermal, with sum 71.01. The reference payloads and reconstructed bus/payload ratios are

$$
\begin{aligned}
d_{\rm TB}&=210/[1+(\exp[1000/(225g_{\rm std})]-1)(1+f_r)],\\
r_E&=71.01/9.5,\\
r_{\rm TB}&=[d_{\rm TB}/(1+m_s)-20(1+m_p)]/[(1+m_b)20],\\
r_L&=[240.7/(1+m_s)-49.6(1+m_p)]/[(1+m_b)49.6].
\end{aligned}
$$

The distinct modes choose base bus mass $B$ as follows.

| Mode | Base bus formula |
| --- | --- |
| `auto, interpolated` (default) | Use anchors $(9.5,9.5r_E)$, $(20,20r_{\rm TB})$, $(49.6,49.6r_L)$. Between two anchors use $B=B_0+(B_1-B_0)(m_P-P_0)/(P_1-P_0)$. Below the first anchor use $r_Em_P$ and above the last $r_Lm_P$. |
| `auto by payload mass` | Use $r_Em_P$ for $m_P<15$ kg, $r_{\rm TB}m_P$ for $15\le m_P\le30$ kg, and $r_Lm_P$ above 30 kg. |
| Explicit Ekpo, Trailblazer or LADEE | Use the selected ratio times $m_P$ regardless of payload class. |

The ratios for Trailblazer and LADEE are recalculated when the relevant margins change. The reported effective ratio in interpolated mode is $B/m_P$ before the extra nominal bus allowance. Compute the harness and each subsystem mass with its Ekpo weight $w_j$,

$$
\begin{aligned}
m_{\rm harness}&=(m_P+B) f_h,\qquad
m_j=(B-m_{\rm harness})w_j/\sum_\ell w_\ell,\\
m_{\rm bus}&=m_{\rm harness}+\sum_j m_j+m_{\rm extra},\\
P_m&=(1+m_p)m_P,\qquad B_m=(1+m_b)m_{\rm bus},\\
m_{\rm dry}&=(P_m+B_m)(1+m_s),\qquad m_{\rm system}=m_{\rm dry}-P_m-B_m,\\
m_{\rm prop}&=m_{\rm dry}\big(\exp[\Delta v/(g_{\rm std}I_{\rm sp})]-1\big)(1+f_r),\qquad
m_{\rm wet}=m_{\rm dry}+m_{\rm prop}.
\end{aligned}
$$

The S15 bus lines and per-head nominal S15 bus correction do not enter this branch's ratio calculation. For C+I, sum the separate spacecraft masses, spacecraft power/ADCS deltas and like-named mass lines. Its reported system $\Delta v$ is the maximum of the two, the system's head mass copies the first spacecraft's per-head value, and the per-spacecraft $\Delta v$ breakdowns are retained separately. [Workbook sizing][paramass], [System aggregation][massaggregate]

## 8. Cost objective

All resulting cost lines are in million 2023 USD. Both models compute launch separately for each spacecraft,

$$
C_{{\rm launch},i}=f_{\rm launch}\big(C_0+c_{\rm kg}\max(0,m_{{\rm wet},i}-m_0)\big)
$$

with defaults $f_{\rm launch}=1$, $C_0=0.35$, $c_{\rm kg}=0.007$ and $m_0=50$ kg. [Launch function][mass], [Parameters][busdefaults]

### 8.1 Arney & Wilhite model (default)

The bus CER mass is $m_{\rm dry}-(1+m_p)m_P$, so in the workbook branch the system margin is part of the bus cost basis. Price the event-camera payload, where present, at $(1+m_p)m_E$, and the crater camera, where present, at $(1+m_p)m_C$. Each distinct spacecraft gets its own bus development and production lines. For each mass $m$ in kg:

| CER basis | Nonrecurring development | First flight unit |
| --- | --- | --- |
| Bus | $6.145m^{0.55}$ | $0.6977m^{0.662}$ |
| Each instrument | $3.284m^{0.5}$ | $0.4651m^{0.7}$ |

The library production curve is $C_{\rm prod}(n)=C_1\sum_{j=1}^{n} j^{\ln S/\ln2}$ with $S=0.85$ by default. Each call here uses $n=1$, so $C_{\rm prod}=C_1$. With $C_{\rm HW}$ equal to all nonlaunch lines before operations, default operations fraction $f_{\rm ops}=0.11$ yr⁻¹,

$$
C_{\rm total}=C_{\rm HW}(1+f_{\rm ops}M)+\sum_i C_{{\rm launch},i}.
$$

The C+I watcher and imager each contribute hardware and launch. [Cost wiring][cost], [Learning curve][learning], [Editable CER coefficients][busdefaults]

### 8.2 NASA QuickCost 5.0

For each distinct spacecraft, use $D=1$ for the planetary destination string and $D=0$ otherwise. Start of design relative to 1960 is $A_{\rm TP}=Y_{\rm start}-1960$ (default $Y_{\rm start}=2027$). Life is $L_m=12M$ months, dry mass is $m_{\rm dry}$, and complexity and new-design factors default to $i_c=0.5$, $n_b=0.6$, $n_i=0.8$. Use the configured positive power $P$ directly, otherwise

$$
P=\exp(1.03+0.818\ln m_{\rm dry}+0.639D)\quad\mathrm W .
$$

$$
\begin{aligned}
\ln C_{04}={}&-1.17+0.135D-0.0179A_{\rm TP}+0.170\ln L_m+
1.09i_c\\
&+0.682\ln m_{\rm dry}+0.118\ln P+0.926n_b+0.462n_i,\\
C_{\rm sat}&=f_{\rm esc}\sum_i\exp(\ln C_{04,i}),\\
C_{\rm total}&=C_{\rm sat}(1+0.06+0.05M)+\sum_iC_{{\rm launch},i}.
\end{aligned}
$$

The default escalation is $f_{\rm esc}=1.548$. Ground systems are 6% and MO&DA 5% per mission year of escalated satellite CER cost. There is no confidence multiplier. Both spacecraft use the same mission duration in C+I. [QuickCost equation][quickcost], [Totals and escalation][cost], [Defaults][asmquick]

## 9. Watch telemetry and feasibility gates

### 9.1 False triggers and watch-phase downlink

The evaluator normally calls the false-trigger model with the **measured** sensor, independently of the chosen pair-gate sensor cases. It copies that sensor model and sets its head count to $n_H$. With measured dark current $d=1.1\times10^{-15}/(1.602\times10^{-19})$ electrons/s/pixel, the background input is

$$
I_{0,\rm DATA}=\operatorname{round}\big[d+(13000-d)/N_1^2,-1\big].
$$

The nadir drift speed is quantised to two significant digits using Python's `.2g` format. On a stage-cache miss the model temporarily sets the texture speed to this value and computes the event thresholds with seed 20261203, restores the old speed, and returns all-head false triggers per hour $r_{\rm FT}$ for contrast 2 affecting 1% of pixel groups. The returned 10% result is diagnostic. §12 provides the underlying PMF, threshold, and hourly-rate equations. [Live false-trigger path][detection], [Thresholds][null]

The watch demand and downlink capacity in Gbit/day are

$$
\begin{aligned}
F_{\rm day}&=\frac{F_{\rm mission,nominal}}{\max(365.25W,10^{-9})},\\
G_{\rm demand}&=(24r_{\rm FT}+F_{\rm day})B_{\rm trigger,Mbit}/1000+G_{\rm overhead},\\
G_{\rm link}&=R_{\rm link,Mbit/s}t_{\rm contact,h/day}\,3600\eta_{\rm link}/1000,\qquad
\mathrm{DATA}=G_{\rm demand}/G_{\rm link}.
\end{aligned}
$$

Default packet size is 1 Mbit and daily overhead 0.5 Gbit. Imaging capacity uses the same link inputs, with bits for its intermediate calculations. DATA does not use particle-check counts, and the 10% texture stress rate does not enter the gate. [Telemetry equations][evalgates], [Defaults][asmdetail]

### 9.2 Gate values and exact comparisons

The default configuration enables each gate. An inapplicable gate is omitted. FNUM, SNR and FRAME are evaluated before coverage. G1, G2, G3 and applicable REL are added after science and mass. DATA is last. Numeric thresholds come from gate configuration except SNR, which always takes the assumption. There is no separate launch mass, cost, head-count, total duration, diffraction, per-band exposure, power, or continuous target-schedule limit. [Gate declarations][gates], [Order and early exit][evalpre], [Science and DATA wiring][evalgates]

| Gate | Actual value | Default comparison | Applicability |
| --- | --- | --- | --- |
| FNUM | $\max(N_{1,\min}/N_1,N_1/N_{1,\max},N_{2,\min}/N_2)$ with imager term omitted in C+ext | $\le1$ | All |
| SNR | Minimum-Sun radiometric SNR from §2 | $\ge10$ via `imager_snr_min` | A, C+I |
| FRAME | Short-side footprint divided by the edge localisation diameter | $\ge1$ | All, with external footprint for C+ext |
| G1 | Minimum of simulated $P_{40}$ over selected gating sensors | $\ge0.95$ | All |
| G2 | Minimum of simulated $P_{100}$ over selected gating sensors | $\ge0.90$ | All |
| G3 | $\max(\sigma_{\rm PE},\sigma_{\rm AA})$ at nominal sensor | $\le0.17$ | All |
| REL | Chosen mission survival probability | $\ge0.90$ | Separate-reliability mode only |
| DATA | $G_{\rm demand}/G_{\rm link}$ | $\le1$ | All |

Programme gate G4 (single-point failure) and G6 (external asset dependence) are listed as unapplied. The live evaluation and result view contain no dedicated G4 mid-mission-failure statistic. Pairs are sampled with the configured failure mode described in §6. [Unapplied gates][gates], [Displayed statistics][ui]

For value $v$ and limit $L$, relative margin is

$$
m=
\begin{cases}
(v-L)/|L|& L\ne0,\ \text{lower-bound sense},\\
(L-v)/|L|& L\ne0,\ \text{upper-bound sense},\\
v&L=0,\ \text{lower-bound sense},\\
-v&L=0,\ \text{upper-bound sense}.
\end{cases}
$$

A missing value or limit gives null pass status and margin. Pass uses the configured spec sense, including strict comparison support, although all declared default senses are inclusive. Gates switched off retain their rows and do not enter the summary. `feasible_known` requires no active, known failed gate. `feasible` additionally requires no active unknown gate. An active passing gate is tagged binding if $m<0.02$. Gate violation is the sum over active failed gates,

$$
V=\sum_{\rm active,\ failed}\min(10,-m).
$$

A screen worker skips simulations after an active design-only failure and adds 10 to $V$, while still calculating mass and cost. After the science stages, it runs DATA only if `feasible_known` is true. This predicate does not check the incumbent cost, even though the skipped-stage display mentions cost. The full worker and direct evaluator run DATA regardless of earlier gate outcomes. DATA switched off removes its effect on ranking, but does not by itself bypass the false-trigger computation. [Summaries and lazy evaluation][evalgates], [Worker functions][optrank], [Design-only exit][evalpre]

## 10. Search, ranking and architecture selection

### 10.1 Produce candidate vectors

Build the ordered list of unique applicable, free keys from the architecture declaration. The base vector contains every declared variable, including inapplicable ones. Choice values pass through. Numeric values are first clamped to $[l,h]$. Integers use Python's `round`, then `int`. For floats with nominal step $s$, use $l$ if $h-l\le s$. Otherwise use

$$
x_{\rm snap}=\min\!\left[\operatorname{round}\!\left(l+s\,\operatorname{round}[(x-l)/s],6\right),\,h\right].
$$

This snapping also applies to the base vector's pinned numeric values. The repair in §1 occurs later in evaluation and can move a free optical dimension continuously. For a unit sample $u$, a categorical variable selects zero-based index $\min(\lfloor u n_{\rm opt}\rfloor,n_{\rm opt}-1)$, otherwise snap $l+u(h-l)$. [Encoding and snap rules][optrank]

Start with the snapped base, then up to five warm starts, then $n_0=16+4n_{\rm free}$ shifted Halton samples. The warm-start default is on. For each architecture scan previous run JSON files newest first by last modification time. Copy only current free keys from that run's saved best design, snap numerics, and deduplicate against the base and earlier warm starts. Re-evaluate the warm starts under the current configuration. For coordinate $j$, the prime sequence is 2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, cycling by coordinate if necessary. With base-$b$ digits $a_\ell(i)$ starting at the least significant digit, and one shift $u_{0,j}$ drawn from seed `sample_seed` (20261203),

$$
\mathcal R_b(i)=\sum_{\ell\ge0}a_\ell(i)b^{-(\ell+1)},\qquad
u_{ij}=(\mathcal R_{b_j}(i)+u_{0,j})\bmod 1,\qquad i=1,\ldots,n_0 .
$$

Candidate memoisation uses the ordered free values as JSON, before optics repair. Duplicate vectors use the first saved evaluation. Each architecture has its own memo, counter, and history. Screening uses the screen evaluator in both overall fidelity modes. [Screening][optsearch], [Warm starts][optruns], [Memo and batches][optbatch]

### 10.2 Compare and refine

Sort ascending by the tuple below. For an infeasible design, mass and cost do not break violation ties.

$$
\operatorname{rank}(x)=
\begin{cases}
(0,C_{\rm total})&\text{feasible},\\
(1,V)&\text{evaluated and infeasible},\\
(2,\infty)&\text{error or no evaluation}.
\end{cases}
$$

From the ranked screen list take up to three distinct starts, moving `screened_out` results behind all others for this selection. For each start:

1. Set each float step fraction to $g_k=0.25$ of its configured width $h_k-l_k$.
2. Enumerate one-coordinate moves in the architecture key order. Categorical gives all other choices, integer gives snapped $x_k-1,x_k+1$, and float gives snapped $x_k\pm g_k(h_k-l_k)$. Omit unchanged values.
3. Evaluate the batch via the memo. Pick the best-ranked neighbour. Move only if its rank improves strictly, then continue with the same fractions.
4. If there is no improving move, halve each float fraction whose dimensional step exceeds $1.01$ times its nominal grid step. Stop the start if none qualify.
5. The start loop tests whether the evaluation count is below the budget before a batch. A batch can cross the budget, and the initial screen and final neighbour table still execute. Default budget is 1200 unique screen evaluations per architecture. Full checks have no shared screen counter.

Retain the best endpoint of the starts. Form its diagnostic neighbour table at each float's nominal step by setting $g_k=s_k/(h_k-l_k)$, with the same integer and categorical rules. Each row gives the attempted new value, feasibility, failed gates, and $\Delta C=C_{\rm neighbour}-C_{\rm screen\,best}$ for available costs. Bounds are marked for free numeric values within $10^{-9}$ of either endpoint. Explanations use the selected screening design and these comparisons. [Ranking][optrank], [Local search and fine checks][optsearch], [Explanation][optexplain]

### 10.3 Full-fidelity confirmation

If the requested output mode is full, form a deduplicated list from the screen optimum, the five best nonerror and nonscreened-out simulated screening results, and each fine neighbour that passed or has $V<0.05$ without an error. For the five stored screening results, the list takes their repaired result designs. It uses the proposed vectors for the optimum and neighbour entries. Full evaluation reruns the chain with its finer coverage step and always computes DATA. Among full passes, take the least expensive. If none pass, choose the best full result by rank. Screen mode returns the screening optimum. Neither mode searches all grid combinations or certifies a global optimum. [Shortlisting][optbatch], [Confirmation][optsearch]

Among architectures whose chosen `best` passes, the overall winner is the architecture with minimum chosen total cost. No passing architecture yields a null winner. Worker exceptions become error records with type and message. The search uses up to four process workers by default, processing architecture searches in sequence. It copies each selected best design to reprice it using the interpolated, discrete automatic, and S15 mass models. It keeps the cost model, uses the selected design's fidelity and skips DATA on the sensitivity pass. The sensitivity table reports cost and wet mass at that design. It does not feed winner selection. [Architecture winner][optwinner], [Mass sensitivity][optexplain]

## 11. Stored evaluation inputs and displayed outputs

Each scalar-stage key hashes the canonical JSON tuple `[stage, version, inputs]` with SHA-256, taking the first 24 hexadecimal characters. JSON sorts keys, uses compact separators and casts otherwise unsupported numeric values to float. JSONL stage results store inputs, outputs, timing (rounded to milliseconds) and UTC creation time. Lookups try the process's in-memory index and refresh the appended complete lines on a miss before computing. Stage results use these input keys:

| Stage and version | Key inputs used by the calculation |
| --- | --- |
| Coverage, `coverage_n+ranges-2` | $h_1$ to 0.1 km, $f_1$ to 0.01 mm, integer columns/rows, orientation-rotation flag, fidelity |
| Access, `ote-v2-port-1` | $h_2$ to 0.1 km, steering and Sun bounds to 0.01°, duration to 0.001 day |
| Yield, `S14-generalised-5` | Sensor and route, $h_1$ to 0.1 km, each range weight to 6 decimals, range edge to 0.01 km, $D_1$ and $N_1$ to 0.001, integer head count, $f_1$ to 0.01 mm, raw centroid/attitude/orbit and centroid limits, GSD to 4 decimals (fixed 0.9 external), access shares to 4 decimals (none external), cut multiplier to 4 decimals, and the S14 constants/scenario object |
| False triggers, `er-v3-texture-1` | Sensor tag, integer head count, $I_0$ rounded to nearest 10 e⁻/s/px, and drift speed to two significant digits |

The yield calculator uses the rounded values on cache misses and the unrounded fixed absolute-latitude grid for interpolation. The outer Monte Carlo, gate limits and cost are applied outside these stage caches. Coverage's same-fidelity calibration includes a separate lookup of the reference. The reference cache totals can include records from older runs. [Cache implementation][cache], [Coverage][covout], [Access][access], [Yield inputs][scirate], [False trigger inputs][detection]

The run key is the first 16 hex digits of SHA-256 of sorted-key JSON of `[opt-4, fidelity, merged config, sorted architecture IDs, budget, warm starts]`. If it exists the optimizer returns the saved JSON, otherwise it writes the result at completion. Run records contain the chosen best and screen best per architecture, abbreviated full confirmations, evaluation history, neighbour deltas, explanations, bounds, mass-model sensitivities and cache summary. Stage and run keys depend on embedded model-version strings. They do not hash dependency files. [Run key and persistence][optruns], [Stored result][optwinner]

The browser displays the chosen best values, renders binding margins as percentages, and uses the unscaled worst 10° band exposure in the performance card. Cost, mass and $\Delta v$ stacks show only positive finite lines with width $100v_i/\sum_jv_j$ percent. The convergence plot traces running minimum violation until the first feasible screen evaluation and running minimum feasible cost thereafter. For plot size $300\times120$, horizontal coordinates are $40+(n-1)(300-40-36)/\max(1,n_{\max}-1)$ with $n_{\max}\ge2$. For the vertical raster, write $H=120-8-20$. Violation uses $8+H(1-v/v_{\max})$ with $v_{\max}\ge0.01$. Cost uses $8+H[1-(c-c_{\min})/d_c]$, where $d_c=\max(10^{-9},c_{\max}-c_{\min})$ with a replacement denominator of 1 if the spread is zero. These display calculations do not affect optimization. The what-if reports its cost difference from the chosen best. The web API presents nonfinite internal numbers as null. The assumptions buttons export the **current settings** to Markdown or CSV. Markdown also includes variable and gate settings and source descriptions. [Browser formatting and calculations][ui], [Exports][uiexport], [API conversion][server]

## 12. Event-response calculation behind lookup tables and DATA

This section follows the implementation that generates response grids and is called live for DATA. Optimizer science reads $p_{\rm detect}$ from stored tables (§5). It does not simulate each flash's pixel time series or use the raw energy reconstruction diagnostics. [Event response][erpixel], [Grid generator][ergrid], [Detection lookup][detection]

### 12.1 Electron counts and event generation

Define photon energy $E_\gamma=hc/(750\times10^{-9})$ with $h=6.626\times10^{-34}$ J s and $c=2.998\times10^8$ m/s. For luminous energy $E$ in J, range $d$ in km and aperture $D$ in m, detected flash electrons integrated over the full PSF are

$$
Q_{\rm flash}=\frac{E}{E_\gamma}\frac{\pi(D/2)^2}{2\pi(1000d)^2}(0.6)(0.5).
$$

For a 4×4 patch, draw independent centre coordinates $x_c,y_c\sim U[1.5,2.5]$ px. With PSF width 0.5 px, the fraction in a pixel is the product of the integrated Gaussian weights along the two axes. The weight along $x$ for pixel $j$ is $\Phi_{\rm N}((j+1-x_c)/0.5)-\Phi_{\rm N}((j-x_c)/0.5)$, with the corresponding $y$ expression. The patch can omit some flux. The flash start is $0.4-U[0,0.15]$ seconds. The step is $\Delta=5\times10^{-4}$ s and normal flash trial length 4.4 s. For age $t>0$, set $r(t)=1-e^{-t/0.002}$, then the code's unnormalised shape is one of

$$
\begin{aligned}
f_{\rm exp}(t)&=r(t)e^{-t/\tau_f},\\
f_{\rm double}(t)&=r(t)\left[\frac{0.3}{\tau_f/10}e^{-t/(\tau_f/10)}
+\frac{0.7}{\tau_f}e^{-t/\tau_f}\right],\\
f_{\rm power}(t)&=r(t)(1+t/\tau_f)^{-2.5}.
\end{aligned}
$$

The value is zero for $t\le0$. Divide the discrete waveform by $\Delta\sum_k f(k\Delta)$, then use step index $\lfloor(t_k-t_{\rm on})/\Delta\rfloor$ for the flash contribution. The response-table generator calls the default exponential shape. For pixel PSF weight $w_p$ and waveform sample $f_k^\ast$, electron count is Poisson with mean $\Delta(I_0+Q_{\rm flash}w_p f_k^\ast)$. A null trial has zero flash contribution. A synthetic particle trial adds its deposited charge at its preselected step.

With $I_{\rm ref}=7.5\times10^6$ e⁻/s, state $J=I_0$ initially, and per-pixel threshold $C_p=\max(0.08,\mathcal N(C_{\rm sensor},0.03^2))$,

$$
\tau_r(J)=\operatorname{clip}\big[\tau_{\rm ref}(I_{\rm ref}/\max(J,1))^\gamma,\Delta,\tau_{\rm cap}\big],
\qquad
J_{k+1}=J_k+\frac{\Delta}{\tau_r(J_k)}(Q_k/\Delta-J_k).
$$

The exponent $\gamma$ is 1 for linear response and 0.5 for the square-root variant. Set the log reference $L=\ln I_0$ for the table path. An optional reference-offset variant adds $U[-1,1]C_p$. At each time step, set $V=\ln\max(J_{k+1},1)$. Repeatedly emit an ON crossing if $V-L\ge C_p$ and raise $L$ by $C_p$, or emit an OFF crossing if $L-V\ge C_p$ and lower it by $C_p$. Each crossing is kept with probability 0.99 even though the reference is updated for a lost crossing.

For independent background activity the base rate is $r_{\rm BA}$ per pixel/s. Static heterogeneity draws $Z\sim\mathcal N(-\sigma_b^2/2,\sigma_b^2)$ and multiplies the rate by $e^Z$. A masked pixel satisfies $(Z+\sigma_b^2/2)/\sigma_b>\Phi_{\rm N}^{-1}(1-f_{\rm mask})$ and has both event polarities zeroed. In the telegraph variant the high state occurs with initial probability $f$, high/low ratio $g$, and rates $r_{\rm low}=r_{\rm pix}/(1-f+fg)$ and $gr_{\rm low}$. Transition probabilities per step are $\Delta f/(1-f)$ from low to high and $\Delta$ from high to low, for a 1 s high-state dwell. Sample $\operatorname{Poisson}(r\Delta/m)$ background incidents, with mean burst size parameter $m$. If $m>1$, multiply each pixel-step's incident count by one geometric draw at parameter $1/m$ when the count is positive. Default events are ON. The optional symmetric variant samples a binomial half split. Store step counts clipped to $[0,127]$.

| Sensor used in live calculations | $\tau_{\rm ref}$ (ms) | $C_{\rm sensor}$ | Dark current (fA) | $r_{\rm BA}$ (Hz/pixel) | $\sigma_b$ | $f_{\rm mask}$ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Nominal | 1 | 0.25 | 1 | 0.3 | 0 | 0 |
| Pessimistic | 3 | 0.30 | 5.55 | 1 | 0 | 0 |
| Measured (m636) | 0.27 | 0.25 | 1.1 | 0.03 | 0.5 | 0.02 |

These have a 1 s $\tau_{\rm cap}$, linear law, $m=1$ and telegraph fraction zero. [Sensor catalogue][ersensors], [Pixel simulation][erpixel]

### 12.2 Compute the null count environment

For each window $w\in\{0.05,0.20,0.80,2.0\}$ s, simulate 20 s of background-only shot response for 1008 pixels with $r_{\rm BA}=0$. Clip ON counts to one per pixel per step. First discard 0.5 s, then take disjoint windows of $n_w=\operatorname{round}(w/\Delta)$ steps using NumPy's exclusive upper stop at $n_{\rm steps}-n_w$. Pool counts across pixels. Let $p_{\rm emp}(k)$ be their normalized histogram with all counts of 400 or above included in bin 400. The shot term is an unnormalised pointwise maximum,

$$
p_{\rm shot}(k)=\max\big[p_{\rm emp}(k),\operatorname{PoisPMF}(k;1.5\bar k+10^{-12})\big],\qquad k=0,\ldots,400 .
$$

Here $\bar k$ is the empirical count mean before clipping into bins. For the analytic BA PMF use padded rate $r=1.5r_{\rm BA}$. If $r\le0$, mass is one at zero. Otherwise the implementation uses one of these distributions.

| Background case | Count PMF on bins 0–400 |
| --- | --- |
| Simple or bursty | $\operatorname{PoisPMF}(k;rw/m)$ |
| Telegraph | $(1-f)\operatorname{PoisPMF}(k;r_lw)+f\operatorname{PoisPMF}(k;r_lgw)$, with $r_l=r/(1-f+fg)$ |
| Static heterogeneous | Weighted Poisson mixture at $\lambda=rw\exp(\sigma_b z-\sigma_b^2/2)$ over 40 probabilists' Gauss–Hermite abscissae $z$. If masked, only $z\le\Phi_{\rm N}^{-1}(1-f_{\rm mask})$ contribute. If fewer than 10 survive, use a 200-point linear grid from −6 to that cutoff with normal-density weights. Normalise retained weights. |

Heterogeneity has precedence over telegraph in this PMF function. Convolve $p_{\rm shot}$ and $p_{\rm BA}$, then replace bin 400 by the total mass at or above 400. Call this $p$, retaining the unnormalised mass. [BA and shot environment][nullpmf]

### 12.3 Null tail, moving texture and trigger thresholds

For group side $s_g\in\{2,3\}$, group pixel count $n=s_g^2$, and threshold $m_t$, define $p_+$ as $p$ with bin zero set to zero. The null group tail keeps the three-contributing-pixel requirement,

$$
Q_0(m_t,n)=\sum_{j=3}^n {n\choose j}p(0)^{n-j}
\sum_{k\ge m_t}p_+^{*j}(k).
$$

Here $*$ is discrete convolution. The texture surrogate uses $d$ for dark current, $b=\max(I_0-d,0)$ and contrast ratio $\mathcal C$. Then

$$
I_{\rm lo}=d+\frac{2b}{1+\mathcal C},\quad
I_{\rm hi}=d+\frac{2b\mathcal C}{1+\mathcal C},\quad
\mu_{\rm tex}=n\frac{\ln(I_{\rm hi}/I_{\rm lo})}{C_{\rm sensor}}\min(1,wv_{\rm px}/1.5).
$$

The texture tail is $Q_{\rm tex}(m_t,n)=\sum_{k\ge m_t}[p^{*n} * \operatorname{PoisPMF}_{0:79}(\mu_{\rm tex})](k)$ when $\mu_{\rm tex}>0$. If $\mu_{\rm tex}\le0$ omit the extra convolution. This tail does not impose the null tail's three-pixel requirement. The template contrast is 2.0, template affected share is 0.01, and the original table drift-speed default is 0.41 px/s.

The total test count per hour is

$$
N_{\rm tests}=2n_H(1280)(720)\sum_w 3600/(w/5).
$$

At each $w,n$, start at threshold 3 and increment until $Q_0\le1/N_{\rm tests}$ or the count cap 400 is reached. Starting at the resulting null-only threshold, increment until $(1-f)Q_0+fQ_{\rm tex}\le1/N_{\rm tests}$ or 400, with $f=0.01$ if $\mu_{\rm tex}>0$, otherwise zero. Any final threshold $\ge400$ is set to $10^6$, disabling the window/group in practice.

At the chosen thresholds, the hourly texture check evaluates

$$
r_{\rm FT}(\mathcal C,f)=
\sum_w\sum_{s_g=2,3} n_H(1280)(720)\frac{3600}{w/5}
\left[(1-f)Q_0+fQ_{\rm tex}(\mathcal C)\right].
$$

The functions evaluate $(\mathcal C,f)=(2,0.01),(2,0.10),(1.2,1)$. The explorer returns the first two and uses the first for DATA. The design adaptation uses §9's quantised drift speed and measured background. The same envelope is used for threshold setting and rate estimation. [Group tails and thresholds][null], [Hourly texture aggregation][ertexture]

### 12.4 Generate and store detection probabilities

A flash trial checks all 2×2 and 3×3 groups in the 4×4 patch. Use a sliding window of $n_w$ samples, with ends $n_w,n_w+\max(1,\lfloor n_w/5\rfloor),\ldots$ through the trial length. Trigger if the summed clipped ON count reaches the chosen threshold and at least three individual pixels contributed. Retain the earliest end in time. For exact ties keep the result already selected by the loop, which traverses window order and then the group's enumerated patch positions.

The grid generator starts with backgrounds in $\{2000,6500,13000,25000,40000,60000\}$ e⁻/s/px, drops a level below 0.95 times the sensor dark rate, and drops levels over 45,000 for sensors whose dark rate is below 20,000. It loops over decay times 0.03, 0.1, 0.3, 1 s and energies $2000,5000,10^4,2\times10^4,4\times10^4,10^5,3\times10^5,10^6,3\times10^6$ J at reference range 3750 km. It generates 40 trials per energy cell. The starting seed is $100+7919(i+1)$ for zero-based sensor index $i$ in the generator's dictionary, incremented after each threshold calculation and after each trial batch. Record $p_{\rm detect}=k_{\rm detected}/40$. The 1-, 2- and 4-head generators keep 16 mm aperture. The 28- and 60-head generators set 35 and 50 mm. The six- and 15-head entries use the parent response generator. [Trigger implementation][erevents], [Grid and stored fields][ergrid], [Low-count generator][lowheads], [High-count generator][highheads]

The generator also records Wilson intervals and energy diagnostics. With $\widehat p=k/n$, $z=1.96$ and $D=1+z^2/n$, the interval is

$$
\operatorname{clip}\left(\frac{\widehat p+z^2/(2n)\ \pm\ z\sqrt{\widehat p(1-\widehat p)/n+z^2/(4n^2)}}{D},0,1\right).
$$

A zero sample returns $[0,1]$. To reconstruct raw energy for a detected trial, find the triggering group's first ON step inside the winning window. Accumulate un-clipped stored ON minus OFF counts per pixel from that step, multiply by $C_{p,\rm est}=C_p(1+\mathcal N(0,0.05^2))$, and clip below at zero to obtain $L^+_{kp}$. Stop at the first reset after the initial 0.05 s whose summed positive log levels are zero, or at the retained limit of 4 s/sample end. With one trial background estimate $\widehat I_0=I_0(1+\mathcal N(0,0.05^2))$,

$$
\widehat E=\frac{\Delta\sum_{k,p}(\exp L_{kp}^+-1)\widehat I_0}{Q_{\rm flash}(E=1\ {\rm J})}.
$$

Store median $\ln(\widehat E/E)$, its population standard deviation when more than two detections are available, median trigger lag, median onset error, and its 90th percentile when more than three detections are available. The trigger lag uses the trigger window end and the onset error uses the first ON step. None of these diagnostics changes the stored detection fraction.

Optional generator particle checks inject a random log-uniform charge in $[10^2,10^5]$ electrons along a rounded 1–5 px straight track in the patch. They compare clipped/unclipped finite-trigger fractions and calculate an upper-bound hourly rate using $\mathcal F A_{\rm sensor}n_H(3600)f_{\rm event}$ times the sum over windows of $5n_{\rm groups}Q_0(\max(0,m_t-k_{\max}),n)$ with its minimum active pixel count set to zero. $\mathcal F=5$ cm⁻²s⁻¹, $f_{\rm event}=0.05$, $A_{\rm sensor}=1280\cdot720(4.86\times10^{-4})^2$ cm², and $(n_{\rm groups},k_{\max})=(4,3),(9,5)$ for the two group sizes. The single-event charge proxy is $I_0\tau_{\rm cap}(e^{C_{\rm sensor}}-1)$. These outputs are saved for diagnostics and are outside the optimizer's gate path. [Event reconstruction][erevents], [Particle check][erparticle], [Grid diagnostics][ergrid]

## 13. How the watch station-keeping input table is generated

The live optimizer reads the checked-in table and interpolates §7's rate. This section follows the orbit propagation in `validation/keeping_study.py`, which is run separately to produce the table. [Study source][keepingstudy], [Input table][keepingdata]

### 13.1 Force model

Let $\mathbf r=(x,y,z)$ be the lunar-centred state position, $r=\|\mathbf r\|$, $\widehat{\mathbf r}=\mathbf r/r$ and $u=z/r$. Along with $\mathbf a_0=-\mu\mathbf r/r^3$, add for degree $j=2,3$

$$
\mathbf a_{J_j}=-\frac{\mu J_jR^j}{r^{j+2}}
\left(\big[-(j+1)P_j(u)-uP'_j(u)\big]\widehat{\mathbf r}+P'_j(u)\widehat{\mathbf z}\right),
$$

where $J_2=2.0330\times10^{-4}$, $J_3=8.476\times10^{-6}$, $P_2=(3u^2-1)/2$, $P'_2=3u$, $P_3=(5u^3-3u)/2$, $P'_3=(15u^2-3)/2$. For the rotating $C_{22}=2.24\times10^{-5}$ contribution, use $D_E=384400$ km, $\mu_E=398600.4418$ km³/s² and $\omega_E=\sqrt{(\mu_E+\mu)/D_E^3}$. Rotate by $-\omega_Et$ to $(x_b,y_b,z)$, set $Q=x_b^2-y_b^2$ and $K_{22}=3\mu R^2C_{22}$, and rotate this vector back by $+\omega_Et$,

$$
\mathbf a_{22,b}=K_{22}\left(\frac{2x_b}{r^5}-\frac{5x_bQ}{r^7},
-\frac{2y_b}{r^5}-\frac{5y_bQ}{r^7},
-\frac{5zQ}{r^7}\right).
$$

For a tilted circular perturber define $\mathbf e(t,\omega,\epsilon)=(\cos\omega t,\sin\omega t\cos\epsilon,\sin\omega t\sin\epsilon)$. With $\mathbf r_E=D_E\mathbf e(t,\omega_E,6.68^\circ)$, $\widehat{\mathbf s}=\mathbf e(t,2\pi/(365.25\,86400),1.54^\circ)$, $\mu_S=1.32712440018\times10^{11}$ km³/s² and $\mathrm{AU}=1.495978707\times10^8$ km,

$$
\begin{aligned}
\mathbf a_E&=\mu_E\left(\frac{\mathbf r_E-\mathbf r}{\|\mathbf r_E-\mathbf r\|^3}-\frac{\mathbf r_E}{D_E^3}\right),\\
\mathbf a_S&=\frac{\mu_S}{\mathrm{AU}^3}\big(3(\mathbf r\cdot\widehat{\mathbf s})\widehat{\mathbf s}-\mathbf r\big),\\
\dot{\mathbf r}&=\mathbf v,\qquad
\dot{\mathbf v}=\mathbf a_0+\mathbf a_{J_2}+\mathbf a_{J_3}+R_z(\omega_Et)\mathbf a_{22,b}+\mathbf a_E+\mathbf a_S .
\end{aligned}
$$

The lunar $R,\mu$ use the same numerical values as §2. [Acceleration implementation][keepingforces]

### 13.2 Propagate, correct and aggregate

The table altitudes are 100, 200, 300, 500, 750, 1000, 1500, 2000, 3000, 4000, 5000, 7000, 10000, 15000, 20000, 25000 and 30000 km. For each altitude run polar orbits at RAAN $0^\circ,45^\circ,90^\circ,135^\circ$. Controlled runs repeat each node at eccentricity triggers 0.02, 0.05 and 0.10. Initial circular radius is $a_0=R+h$, and initial state at the node uses $\mathbf r_0=a_0(\cos\Omega,\sin\Omega,0)$ and $\mathbf v_0=\sqrt{\mu/a_0}\widehat{\mathbf z}$. Initial period is $T_0=2\pi\sqrt{a_0^3/\mu}$.

Integrate each segment through one nominal period or the remaining mission time using SciPy DOP853 with relative tolerance $10^{-8}$ and absolute tolerance $10^{-6}$. The 24 uniformly spaced samples within each segment exclude its starting state. Impact and escape events terminate at the minimum member radius $R$ or maximum radius 60,000 km. At an event, record the affected members within $10^{-3}$ km of these boundaries and redo the segment for the survivors. For each state form two-body osculating elements

$$
\mathbf j=\mathbf r\times\mathbf v,\qquad
\mathbf e=\mathbf v\times\mathbf j/\mu-\mathbf r/r,\qquad
a=(2/r-\|\mathbf v\|^2/\mu)^{-1}.
$$

Average $a$ and $\mathbf e$ over the 24 samples to obtain $\bar a,\bar{\mathbf e}$. If $\|\bar{\mathbf e}\|>\min(e_{\max},0.5h/a_0)$ for a controlled orbit, replace the endpoint elements by

$$
a'=a_{\rm end}-(\bar a-a_0),\qquad \mathbf e'=\mathbf e_{\rm end}-\bar{\mathbf e}.
$$

The end-state plane normal and position direction are retained for reconstruction. Set $\mathbf P=\mathbf e'/\|\mathbf e'\|$ when $\|\mathbf e'\|>10^{-12}$, otherwise the endpoint position direction. Let $\mathbf Q=\widehat{\mathbf j}\times\mathbf P$, $\nu=\operatorname{atan2}(\widehat{\mathbf r}\cdot\mathbf Q,\widehat{\mathbf r}\cdot\mathbf P)$, $p=a'(1-\|\mathbf e'\|^2)$ and $r'=p/(1+\|\mathbf e'\|\cos\nu)$. Then

$$
\begin{aligned}
\mathbf r'&=r'(\cos\nu\mathbf P+\sin\nu\mathbf Q),\\
\mathbf v'&=\sqrt{\mu/p}\left[-\sin\nu\mathbf P+(\|\mathbf e'\|+\cos\nu)\mathbf Q\right],\\
\Delta v_{\rm corr}&=1000\frac{\sqrt{\mu/a_0}}{2}
\left(\|\bar{\mathbf e}\|+|\bar a-a_0|/a_0\right)\quad\mathrm{m/s}.
\end{aligned}
$$

Book the cost at the end of the segment. This is the applied analytic cost proxy, independent of the Cartesian velocity difference after reconstruction. Plane drift is tracked as $\arccos(\operatorname{clip}(\widehat{\mathbf j}_{\rm end}\cdot\widehat{\mathbf j}_0,-1,1))$ in degrees. There is no plane control.

Runs last 1 yr below 750 km, 2 yr through 1000 km on this altitude grid, and 5 yr at and above 1500 km. Full-run rates divide total booked correction cost by run duration for survivors. For $T=0.5,1,2,3,4,5$ yr, also calculate $\sum_{t_{\rm burn}\le T+10^{-9}}\Delta v_{\rm corr}/T$ if the member survived its run and $T$ falls within it. If $T$ exceeds the run, use its full-run rate. Lost members produce missing rates. For each altitude, threshold and time, take the NaN-aware mean or maximum over the four nodes and round to three decimals for the stored tables.

The generator also records uncontrolled fates, maximum mean eccentricities and plane changes, the two-body surface-impact eccentricity $1-R/a_0$, the Hill-radius fraction $a_0/[D_E(\mu/(3\mu_E))^{1/3}]$, and tide scale ratio $(\mu_E/D_E^3)a_0^3/\mu$. Those diagnostics do not enter sizing. [Elements and correction policy][keepingcontrol], [Table aggregation][keepingaggregate]

## 14. Checked-in numerical inputs and validation helpers

| Input | How it enters the live chain |
| --- | --- |
| [Observed background sample][npz] | Supplies correlated range, earthshine and latitude of the sampled reference observations in §5. Its near/far column is carried but unused. The runtime treats the archive as a fixed numerical input. The identical Git blob also appears in the payload simulator, where it is read for calibration. A generator for the archive was not located in the checked-in Python analysis. [Payload calibration reader][payloadcal] |
| [Parent response table][ertable] | Supplies the six-head 16 mm and 15-head 25 mm response grids for the three sensor families. The live path reads probabilities and grid coordinates. |
| [Architecture-trade response data][higherdata] | Supplies the 28- and 60-head entries at 35 and 50 mm. |
| [Explorer validation data][validdata] | Supplies the 1-, 2- and 4-head entries at 16 mm and the watch station-keeping table. Fresh validation-case response data in the same folder do not enter the main lookup. |
| [Default parameter and source registry][assumptions], [Reference catalog][sources] | Map configured numbers to the project studies and hardware sources. The formulas above were traced to their executable definitions. |

The dedicated validation generator produces nominal and pessimistic comparisons at $(n_H,D_{\rm mm},N_1)=(10,20,1),(20,30,1),(4,12,1),(6,16,2)$. It uses the grid energies and decays in §12, 40 trials per cell by default, nominal reference backgrounds $(6500,13000,25000,40000)$ and pessimistic $(40000,60000)$. For the $f/2$ geometry, replace each background $I$ by $d+(I-d)/4$ for the relevant dark rate $d$. It uses seed $900+7919(i+1)$ for the sorted comparison case index $i$, plus 50,000 when the trial count is not 40, incrementing after each threshold calculation and after each trial batch. Outputs are validation detection fractions and Wilson intervals. [Validation generator][validation]

The comparison helper is separate from the live optimizer. Its intended comparison uses the table from the fresh runs and the lookup shortcut on the same population. It maps the reference range through the same-altitude emission inversion and forward calculation at 3000 km, uses $I_0=d+\mathrm{es}/N_1^2$ and $x_{\rm tab}=x+2\ln(3750/d_i)$ for the direct table, and uses §5.2 for the shortcut. Its confirmable weighting is $w_i(s_{\rm nom})\Phi_{\rm N}[(y_i-\ln(3.5\cdot0.9))/k_w]$. For any two probability vectors $p_{\rm direct},p_{\rm lookup}$, the flash difference is $(\sum p_{\rm lookup}-\sum p_{\rm direct})/\sum p_{\rm direct}$ and the pair-yield proxy difference replaces each summand by its confirmability-weighted probability. Its $E_{50}$ uses 120 log-energy edges and the geometric midpoint of the first qualifying bin. At this revision, `compare.py` calls `S.population()` without the now-required constants argument. The missing argument blocks the comparison as written. The committed comparison JSON is a saved result. [Comparison code][validationcompare], [Population signature][scipop], [Existing comparisons][validationout]

The reproduction tests exercise reference localisation and manoeuvres, Fisher precision, science/timeline comparisons, cutoff selection, steered GSD, pinning and bounds, workbook and QuickCost examples, and imaging capacity. Older trade comparisons patch parts of the newer calculation to match historical assumptions. These tests are separate from optimization. [Reproduction tests][tests]

## Numerical spot checks

These values use the literal direct-evaluation reference design and the default allocations. They can be checked without running the cached coverage, detection or Monte Carlo stages.

| Calculation | Reference value |
| --- | ---: |
| Circular period at $h_1=3000$ km | 8.127657 h |
| Drift for $f_1=16$ mm at $h_1=3000$ km | 0.409425 px/s |
| Slant range at $65^\circ$ emission | 3733.800025 km |
| Localisation semi-major axis, nadir / edge | 0.555754 / 1.282243 km |
| Capture at 3000 km / 300 km for $v_\infty=0.8$ km/s | 628.848 / 783.866 m/s |
| Nadir GSD with 3.2 µm pitch, 1067 mm focal length, at 300 km | 0.899719 m/px |
| Effective data link at 2 Mbit/s, 4 h/day and 0.8 efficiency | 23.04 Gbit/day |
| Default workbook bus/payload ratios, Ekpo / Trailblazer / LADEE | 7.474737 / 3.928311 / 2.585472 |
| Default annual survival and 3.5 yr survival, one spacecraft | 0.97035 / 0.900014 |
| Default probability both independent spacecraft survive 3.5 yr | 0.810026 |

[Geometry][geo], [Imager][imager], [Data conversion][evalgates], [Workbook ratios][paramass], [Reliability][evalchain]

[payloadcal]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/01_Payload/event_stream_simulator/analysis/event_stream_sim/eventsim/calibrate.py#L19-L64

[commit]: https://github.com/jcnazareno/LETO/tree/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer
[arch]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/architectures.py#L15-L41
[cli]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/__main__.py#L46-L86
[server]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/server.py#L33-L149
[asmmerge]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/assumptions.py#L454-L479
[asmquick]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/assumptions.py#L42-L85
[asmdetail]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/assumptions.py#L130-L220
[asmconstants]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/assumptions.py#L307-L335
[busdefaults]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/assumptions.py#L336-L361
[variables]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/assumptions.py#L374-L418
[gates]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/assumptions.py#L420-L451
[assumptions]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/assumptions.py
[sources]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/sources.py
[evalpre]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/evaluate.py#L27-L190
[evalchain]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/evaluate.py#L192-L251
[evalgates]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/evaluate.py#L253-L318
[geo]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/models/geometry.py#L13-L89
[imager]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/models/geometry.py#L93-L126
[access]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/models/geometry.py#L130-L183
[covhelpers]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/architecture_trade/coverage_n.py#L25-L71
[bands]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/architecture_trade/bands.py#L18-L27
[fish]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/architecture_trade/ratemodel.py#L44-L64
[coverage]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/models/coverage.py#L24-L102
[covout]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/models/coverage.py#L105-L156
[capacity]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/models/capacity.py#L22-L52
[detection]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/models/detection.py#L33-L110
[hardware]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/models/hardware.py#L8-L55
[scipop]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/models/science.py#L39-L76
[scinorm]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/models/science.py#L79-L109
[scirate]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/models/science.py#L112-L157
[rangemap]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/models/science.py#L160-L183
[failure]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/models/science.py#L186-L226
[jointconst]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/supporting_studies/analysis/flash_crater_models/joint_model.py#L41-L52
[dettable]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/supporting_studies/analysis/flash_crater_models/joint_model.py#L60-L110
[tri]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/supporting_studies/analysis/flash_crater_models/joint_model.py#L201-L209
[ersensors]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/supporting_studies/analysis/flash_crater_models/event_response.py#L56-L117
[erpixel]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/supporting_studies/analysis/flash_crater_models/event_response.py#L112-L234
[nullpmf]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/supporting_studies/analysis/flash_crater_models/event_response.py#L237-L291
[null]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/supporting_studies/analysis/flash_crater_models/event_response.py#L294-L360
[erevents]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/supporting_studies/analysis/flash_crater_models/event_response.py#L364-L408
[erparticle]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/supporting_studies/analysis/flash_crater_models/event_response.py#L412-L442
[ertexture]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/supporting_studies/analysis/flash_crater_models/event_response.py#L445-L459
[ergrid]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/supporting_studies/analysis/flash_crater_models/event_response.py#L463-L508
[ertable]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/supporting_studies/data/flash_crater_models/event_response.json
[npz]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/supporting_studies/data/flash_crater_models/observed_background_samples.npz
[highheads]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/architecture_trade/heads_detect.py#L15-L35
[higherdata]: https://github.com/jcnazareno/LETO/tree/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/architecture_trade/data
[lowheads]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/validation/heads_lowcount.py#L19-L42
[keepingstudy]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/validation/keeping_study.py
[keepingforces]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/validation/keeping_study.py#L48-L112
[keepingcontrol]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/validation/keeping_study.py#L115-L240
[keepingaggregate]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/validation/keeping_study.py#L243-L321
[keepingdata]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/validation/data/keeping.json
[validation]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/validation/detect_validation.py#L33-L77
[validationcompare]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/validation/compare.py#L28-L63
[validationout]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/validation/data/compare.json
[validdata]: https://github.com/jcnazareno/LETO/tree/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/validation/data
[tests]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/tests/test_reproduce.py
[keeplive]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/models/keeping.py#L28-L79
[mass]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/models/mass_cost.py#L27-L123
[paramass]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/models/parametric_mass.py#L22-L95
[massaggregate]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/models/mass_cost.py#L187-L202
[quickcost]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/models/quickcost.py#L26-L43
[cost]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/models/mass_cost.py#L126-L184
[busI]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/architecture_trade/yields.py#L53-L57
[learning]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/architecture_trade/duration_cost.py#L47-L49
[optrank]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/optimizer.py#L36-L128
[optbatch]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/optimizer.py#L146-L216
[optsearch]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/optimizer.py#L218-L320
[optwinner]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/optimizer.py#L322-L358
[optexplain]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/optimizer.py#L365-L427
[optruns]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/optimizer.py#L430-L495
[cache]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/leto_orbit/cache.py#L15-L98
[ui]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/orbit_trade_explorer.html#L329-L466
[uiexport]: https://github.com/jcnazareno/LETO/blob/b5f34a00f5ec612441ec12bba5cbf02fc993e4b2/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/orbit_trade_explorer.html#L254-L275
