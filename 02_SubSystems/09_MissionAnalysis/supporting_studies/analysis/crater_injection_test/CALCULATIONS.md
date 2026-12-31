# Crater-injection test: calculation chain

This file explains, step by step, how the crater-injection test turns a lunar image into the two numbers the impact-energy proposal needs:

- the **crater confirmation curve** $c(D)$: the chance that the TriScape200 crater camera (300 km, 0.9 m pixels) finds a new crater of diameter $D$ by comparing its image with an archived LROC NAC "before" image;
- the **diameter error** $\sigma_{\ln D}(D)$: how well it then measures $D$.

Both enter the joint yield model as placeholders ([`joint_model.py`](../flash_crater_models/joint_model.py) lines 49 and 150–151, and line 349):

$$c(D) = c_{max}\,\Phi\!\left(\frac{\ln D - \ln(k\cdot \mathrm{GSD})}{w}\right),\qquad c_{max}=0.85,\ k=3.5\ \text{px},\ w=0.15,\ \mathrm{GSD}=0.9\ \text{m}$$

$$\sigma_{\ln D} = \sqrt{a^2 + (b/D_{px})^2},\qquad a = 0.03,\ b = 0.35\ \text{px}$$

$\Phi$ is the standard normal cumulative distribution and $D_{px} = D/\mathrm{GSD}$ is the diameter in camera pixels. The test estimates $c_{max}$, $k$, $w$, $a$ and $b$ under the assumed camera response and the tested image-pair conditions. See the [dated paired-image evidence](../../outputs/lroc_lola_update/lroc_lola_update.md) for the registration and illumination limits on using the fits in mission yield.

Line numbers refer to the files on branch `main` as of 14 December 2026. File names without a folder are in this folder (`crater_test.py`, `real_tiles/…`, `real_pairs/…`).

---

## 1. Main assumptions

**Crater model (injection modes)**

| # | Assumption | Value | Where |
|---|---|---|---|
| A1 | New craters are fresh simple bowls with a parabolic floor, a raised rim and ejecta height falling as $(r/R)^{-3}$ | depth 0.20 D, rim 0.04 D (kit default); 0.14 D / 0.028 D (central case for real tiles and pairs) | `crater_test.py` 152–157, 48–50; `real_tiles_run.py` 52–54 |
| A2 | Ejecta change albedo by a halo that is uniform inside the rim and decays exponentially outside, to 10% of its amplitude at the halo extent | +10% to 3 R (kit); +7.5% to 3 R (central); −8% to 6 R ("dark", measured on real pairs) | `crater_test.py` 204; `real_pairs_run.py` 29–30 |
| A3 | Ground is locally flat around the crater; only the crater adds slopes | | `crater_test.py` 192–207 |
| A4 | Lunar-Lambert photometry with nadir viewing | L = 0.7 | `crater_test.py` 166–175 |
| A5 | Cast shadows from the crater's own relief | | `crater_test.py` 177–189 |
| A6 | The crater changes the scene multiplicatively: after = before × (crater shading × halo) | | `crater_test.py` 218 |

**Camera model**

| # | Assumption | Value | Where |
|---|---|---|---|
| A7 | Crater-camera pixel on the ground | 0.9 m (300 km, 3.2 µm, 1067 mm) | `crater_test.py` 48 |
| A8 | Optics blur is a Gaussian | σ = 0.6 camera pixel | `crater_test.py` 48, 232 |
| A9 | Signal per green pixel at 65° incidence, scaled with cos(incidence) for a fixed 0.34 ms exposure | 300 e⁻ | `crater_test.py` 48; `real_tiles_run.py` 55; `real_pairs_run.py` 191, 224 |
| A10 | Read noise | 15 e⁻ | `crater_test.py` 48 |
| A11 | RGGB Bayer mosaic with fixed relative channel signal for a grey Moon, bilinear demosaicking | R 0.90, G 1.00, B 0.75 | `crater_test.py` 223, 239–253 |
| A12 | Demosaicking reduces per-pixel noise variance by a fixed factor | 0.6 | `crater_test.py` 261 |

**Detection and statistics**

| # | Assumption | Value | Where |
|---|---|---|---|
| A13 | The detector knows the Sun incidence and azimuth exactly (matched filter built from the same crater model) | | `crater_test.py` 288–312 |
| A14 | Allowed false-alarm density; about 0.05 false candidates per flash error region of about 5 km² | 0.01 per km² | `crater_test.py` 50, 342–361 |
| A15 | The tail of the null-peak distribution is exponential, so the threshold can be extrapolated beyond the observed peaks | | `crater_test.py` 356–361 |
| A16 | A crater counts as found if any above-threshold peak lies within max(2 px, D_px) of its true position | | `crater_test.py` 446–447 |
| A17 | In the injection tests on single tiles, before and after are the same image apart from independent noise | | `crater_test.py` 418–419 |

---

## 2. The calculation chain

Sections 2.1–2.6 are the core kit (`crater_test.py`), used by every mode. Stage 2.7 covers what the real-tile and real-pair runs add on top, and stage 2.8 shows how the results feed the yield.

```
 NAC image ──► [2.1 input, crop, register] ──► before_src, after_src (source grid, ~0.5 m)
                                                     │
          [2.2 crater model] ──► ratio patch ──► inject into after_src
                                                     │
                   [2.3 camera model: resample, blur, noise, Bayer] ──► before, after (0.9 m)
                                                     │
                       [2.4 change map + matched filters] ──► Z map
                                                     │
          [2.5 threshold from null runs]  ──► thr ──► peaks ──► hit / miss, D_est
                                                     │
                     [2.6 statistics] ──► c_max, k, w, a, b  ──► [2.8 yield]
```

### 2.1 Image input and preparation

**Reading.** PDS3 `.IMG` files are read with a small label parser (`crater_test.py` 54–98). Values are cast to float; invalid and special pixels (LROC CDR special values at the bottom of the int16 range) become NaN (94–97). PNG and TIFF tiles are read with Pillow or tifffile; colour images are averaged to grey (101–114).

**Cropping.** `crop` cuts a square window of `--chip-m` (default 1500 m) around a centre and then trims to the largest NaN-free rectangle; if that is smaller than 32 pixels the NaNs are replaced by the median (117–131).

**Brightness matching.** When a separate after image is given, it is scaled so both have the same median (666):

$$A \leftarrow A\cdot\frac{\mathrm{median}(B)}{\mathrm{median}(A)}$$

**Co-registration (kit).** The after image is shifted onto the before image by **phase correlation** with parabolic sub-pixel peak refinement (134–148). This is the standard Kuglin–Hines method:

$$r = \mathcal{F}^{-1}\!\left[\frac{\mathcal{F}(a)\,\mathcal{F}(b)^*}{|\mathcal{F}(a)\,\mathcal{F}(b)^*|}\right],\qquad \delta = i + \frac{1}{2}\,\frac{r_{i-1}-r_{i+1}}{r_{i-1}-2r_i+r_{i+1}}$$

(137–144), then `ndimage.shift` with bilinear interpolation (148). It finds a single global translation only.

### 2.2 Crater model and injection

**Crater height profile** (`crater_height`, 152–157). With $x = r/R$, $d$ the depth fraction and $h$ the rim fraction, the height in units of $D$ is

$$\frac{z(x)}{D} = \begin{cases} -d + (d + h)\,x^2 & x \le 1 \quad\text{(parabolic bowl: } z(0) = -dD,\ z(R) = hD\text{)}\\[4pt] h\,x^{-3} & x > 1 \quad\text{(ejecta blanket)}\end{cases}$$

Line 155 computes $-2d + (2d+2h)x^2$ and line 157 divides by 2; line 156 is the ejecta term.

**Sun vector** (`sun_vector`, 160–163). With incidence $i$ from the vertical and azimuth $\alpha$ clockwise from image "up" (decreasing line), in (line, sample, up) coordinates:

$$\hat{s} = (-\sin i\cos\alpha,\ \sin i\sin\alpha,\ \cos i)$$

**Shading** (`shade`, 166–189). Surface normals from the height gradient (169–170):

$$\hat{n} = \frac{(-\partial z/\partial l,\ -\partial z/\partial s,\ 1)}{\lVert\cdot\rVert}$$

Cosines of incidence and emission for nadir viewing (172–173): $\mu_0 = \max(\hat n\cdot\hat s, 0)$, $\mu = n_z$.

**Lunar-Lambert reflectance** (McEwen 1991), normalised to flat ground (174–176):

$$R = 2L\,\frac{\mu_0}{\mu_0+\mu} + (1-L)\,\mu_0,\qquad R_{flat} = 2L\,\frac{\cos i}{\cos i + 1} + (1-L)\cos i,\qquad L = 0.7$$

**Cast shadows** by ray marching towards the Sun (177–188). For steps $t = 0.5, 1.0, 1.5, \dots$ grid cells along the horizontal Sun direction $\hat h$, a point $p$ is in shadow if

$$z(p + t\,\hat h) > z(p) + t\,\Delta x\,\tan(90^\circ - i)$$

(186). The march stops when the ray has risen above the full relief of the patch (187–188). The shaded ratio is $R/R_{flat}$ in lit cells and 0 in shadow (189).

**Halo** (204). With halo amplitude $A_h$ and extent $E$ (in radii):

$$H(x) = 1 + A_h\cdot\begin{cases}1 & x \le 1\\ \exp\!\left(-2.3\,\dfrac{x-1}{E-1}\right) & x > 1\end{cases}$$

so the halo falls to $e^{-2.3} \approx 10\%$ of its amplitude at $x = E$.

**Rendering** (`render_ratio`, 192–207). The patch spans max(E, 2.5) radii plus 3 pixels (196). It is computed on a grid 4× finer than the source pixels (198–202), multiplied by the halo (205) and box-averaged back to source pixels (206). This box average is the pixel integration of the source camera.

**Injection** (`inject`, 210–219). The patch multiplies the after image at the rounded crater position (218):

$$A'(l, s) = A(l, s)\cdot R_{crater}(l - l_0,\ s - s_0)\,H(\cdot)$$

Craters whose patch would leave the image are skipped (216–217).

**Placement** (`run_injection`, 428–438). Craters of one diameter are placed nine at a time on a 3 × 3 grid with a margin of $3D_{max} + 30$ m and a random jitter of ±3 source pixels (428, 434–438), so they do not overlap. Each group of nine gets its own noise realisation (440).

### 2.3 Camera model (`degrade`, 226–253)

The same function turns both before and after into crater-camera images.

1. **Anti-alias and resample.** With $s = \mathrm{GSD}_{dst}/\mathrm{GSD}_{src}$ (about 1.8 for 0.5 m NAC pixels): a Gaussian pre-filter of $\sigma = 0.42\,s$ source pixels (230), then bilinear zoom by $1/s$ (231). Together these approximate integration over the 0.9 m pixel.
2. **Optics blur.** Gaussian, $\sigma = 0.6$ camera pixels (232).
3. **Normalise** to median 1 (233), so the image is in units of mean signal.
4. **Bayer mosaic.** RGGB pattern: R at (even, even), B at (odd, odd), G elsewhere (240–242), with channel gains $g_c$ = 0.90 / 1.00 / 0.75 (223).
5. **Noise.** Electrons per pixel $N = a\cdot N_e\cdot g_c$ with $N_e = 300$ e⁻ (243); shot noise and read noise (245):
   $$N' = \mathrm{Poisson}(N) + \mathcal{N}(0,\ 15\ e^-)$$
6. **Flat-field** each pixel back to signal units: $N'/(N_e g_c)$ (246).
7. **Demosaic.** Bilinear interpolation by normalised convolution of each sparse colour plane with the standard kernels (248–252):
   $$k_{R,B} = \begin{bmatrix}\tfrac14&\tfrac12&\tfrac14\\\tfrac12&1&\tfrac12\\\tfrac14&\tfrac12&\tfrac14\end{bmatrix},\qquad k_G = \begin{bmatrix}0&\tfrac14&0\\\tfrac14&1&\tfrac14\\0&\tfrac14&0\end{bmatrix}$$
8. **Luminance** $Y = (R + 2G + B)/4$ (253).

With `--no-bayer`, steps 4–8 become plain Poisson + read noise on one channel (234–238).

**Expected pixel noise** (`noise_sigma`, 257–261), used to normalise the difference image:

$$\sigma^2(\ell) = 0.6\left(\frac{\ell}{N_e} + \left(\frac{\sigma_{read}}{N_e}\right)^2\right)$$

where $\ell$ is the local signal in units of the mean and 0.6 is the assumed variance reduction from demosaicking (A12).

### 2.4 Change detection (`change_map`, 264–279, and `Templates`, 288–312)

**Templates** (288–312). For 60 diameters log-spaced from 0.8 to 20 m (292), the crater ratio patch is placed on a flat background of 1 (295–298), run through the noise-free camera model (299) and turned into an expected relative change $T_j = m/\mathrm{median}(\text{border}) - 1$ (300). All templates are padded to a common window (301–308). Every third template, normalised to unit L2 norm, is a **detection filter** (310–312), giving 20 filters.

**Normalised difference** (268–271). The before image is lightly smoothed ($\sigma$ = 0.5 px) to reduce its noise (268). Then

$$q = \frac{A - \tilde B}{\sqrt{\sigma^2(\tilde B) + \sigma^2(A)}},\qquad q \leftarrow q - \mathrm{median}(q)$$

**Matched filtering** (273–276). Each filter is cross-correlated with $q$ (FFT convolution with the flipped kernel, 274) and converted to a robust z-score:

$$F_j = q \star \hat T_j,\qquad Z_j = \frac{F_j - \mathrm{median}(F_j)}{1.4826\cdot\mathrm{MAD}(F_j)}$$

The detection statistic is the maximum over sizes, $Z = \max_j Z_j$ (279). This is the classical matched filter for a known signal in white noise, with the noise level estimated robustly from the image itself.

**Relative change and weights for sizing** (277–279):

$$r = \frac{A}{\tilde B} - 1 - \mathrm{median}(\cdot),\qquad w = \left(\frac{\tilde B}{\sigma_q}\right)^2$$

**Peaks** (`peaks`, 282–285). Local maxima of $Z$ in a 7 × 7 neighbourhood that exceed the threshold.

### 2.5 Threshold, hits and diameter estimate

**Threshold from null runs** (`calibrate_threshold`, 342–361). Six times, before and after are degraded with fresh noise and *no* crater (347–348). All local maxima in the interior (10 px margin) are collected (349–350) and the searched area is summed (351). The target number of false peaks is

$$N_t = \text{fa} \times \text{area} = 0.01\ \text{km}^{-2}\times\text{area}$$

(353). If $N_t \ge 5$, the threshold is the $N_t$-th highest null peak (354–355). Otherwise (always the case for 0.25 km² tiles) an exponential tail is fitted to the top 200 null peaks (357–359),

$$\ln N(>T) = c_0 + c_1 T$$

and solved for $N(>T) = N_t$ (360). The result is never below the highest observed null peak (361). On the real tiles this gives thresholds of 6.3–6.9 in robust-z units.

**Hit test** (442–447). Each injected crater's position is converted to camera pixels (444); it is found if any peak above threshold lies within $\max(2, D_{px})$ camera pixels (446–447).

**Diameter estimate** (`Templates.fit`, 314–339). Around the strongest nearby peak (450–451), for each of 3 × 3 integer offsets (318–320) and each of the 60 templates, a weighted least-squares amplitude and $\chi^2$ are computed (325–328):

$$a_j = \mathrm{clip}\!\left(\frac{\sum w\,r\,T_j}{\sum w\,T_j^2},\ \tfrac13,\ 3\right),\qquad \chi^2_j = \sum w\,(r - a_j T_j)^2$$

The offset with the lowest $\chi^2$ is kept (330–331). The minimum over $\ln D$ is refined with a parabola through the three neighbouring templates (334–338):

$$\ln \hat D = x_j + \frac12\,\frac{\chi^2_{j-1}-\chi^2_{j+1}}{\chi^2_{j-1}-2\chi^2_j+\chi^2_{j+1}}\,\Delta x$$

The error recorded per crater is $e = \ln(\hat D/D)$ (474).

### 2.6 Statistics (`summarize`, 461–483)

**Per-diameter completeness** (466–469): found $k$ of $n$, $p = k/n$, with the **Wilson score interval** at 95% (365–370).

**Confirmation curve fit** (`fit_confirmation`, 373–384). Maximum likelihood for Bernoulli outcomes $h_i \in \{0, 1\}$:

$$-\ln \mathcal{L} = -\sum_i \Big[h_i \ln c(D_i) + (1-h_i)\ln\big(1-c(D_i)\big)\Big],\quad c(D) = c_{max}\,\Phi\!\left(\frac{\ln D - \ln(k\cdot 0.9)}{w}\right)$$

(376–379). The parameters are fitted as logit($c_{max}$), ln $k$, ln $w$ (377) with Nelder–Mead from $c_{max}$ ≈ 0.85, $k$ = 3.5, $w$ = 0.2 (380–381). A second fit fixes $w$ = 0.15 for comparison with the placeholder (472).

**Uncertainty** (`bootstrap_fit`, 387–394). Non-parametric bootstrap: 100 resamples of the trials with replacement (473), refit, and the 16th and 84th percentiles as the ±1σ range.

**Diameter error fit** (`fit_diameter_error`, 397–412). The errors are split into quantile bins of $D_{px}$ (at most 8, at least 15 trials per bin on average; 400). In each bin with at least 5 trials the robust spread is $1.4826\cdot\mathrm{MAD}(e)$ (406). Then a bounded least-squares fit (410):

$$\sigma_{\ln D}(D_{px}) = \sqrt{a^2 + (b/D_{px})^2}$$

The median of all $e$ is reported as the bias (411).

### 2.7 What the real-image runs add

#### Real NAC tiles (`real_tiles/real_tiles_run.py`)

- **Images.** Four 0.5 m/px NAC tiles from the CraterDANet dataset whose source images have native pixels of 0.60–0.84 m; incidence from the LROC observation pages (22–24).
- **Sun azimuth fit** (`fit_az`, 27–49). For azimuths 0–340° in 20° steps, a crater template of each labelled crater's size (8–30 px) is rendered (39) and its normalised cross-correlation with the image is averaged over up to 250 craters (43–45):
  $$\rho(\alpha) = \frac{1}{N}\sum_{c}\frac{\sum (t - \bar t)(p - \bar p)}{\lVert t-\bar t\rVert\,\lVert p-\bar p\rVert}$$
  The best $\alpha$ is kept; the correlation at $\alpha + 180°$ is stored as a check that the answer is unambiguous (46–47).
- **Signal scaling** (55): $N_e = 300 \cdot \cos i / \cos 65°$, i.e. a fixed exposure.
- **Run** (56–59). Image normalised to median 1, then `run_injection` with 10 diameters × 45 craters, seed 13, and the crater shape given on the command line (0.20, 0.14 or 0.10 depth fraction).
- **Pooling.** The trials of all tiles for one crater shape (`data/crater_injection_test/real_tiles_trials.csv`) are fitted together with the same `fit_confirmation` and `fit_diameter_error`. The script that did the pooling is not in the repository, but refitting the stored trials with those two functions reproduces the stored pooled values exactly (checked 14 December 2026).

#### Real new-crater pairs (`real_pairs/`)

- **Windows** (`cut_windows.py`, 55–80). The predicted crater position in each NAC image is found by inverting a bilinear map from the image's corner coordinates with Newton iteration (55–62); a ±1500-pixel window is cut around it (76–79).
- **Registration** (`real_pairs_run.py` 41–110). Two standard steps:
  1. global **affine** fit: ORB features, cross-checked descriptor matching and RANSAC, tried for all four flips of the after image; the flip with the most inliers wins (41–75);
  2. **residual shift field**: phase correlation of 192-pixel tiles (78–89), then a cubic polynomial in (line, sample) fitted to the tile shifts by iteratively re-weighted least squares with 3σ clipping (92–106), and bicubic resampling (107). The RMS tile shift after refinement is the registration quality (110).
- **Brightness** (74, 138): medians matched over the valid area, then both images normalised to median 1.
- **Sun azimuth** (141–149): the azimuth whose 12-pixel crater template gives the largest 99.9th-percentile filter response in the before image.
- **Anomaly detector** (114–123). A second detector that does not assume the crater shape. The after image is gain-matched locally with 30-pixel Gaussian smoothing (115–116), the difference is noise-normalised as in 2.4 (117), and a **scale-normalised Laplacian of Gaussian** (Lindeberg 1998) is applied at $\sigma$ = 1, 1.5, 2.5, 4, 6 and 10 camera pixels (28, 119–120):
  $$F_\sigma = -\sigma^2\,\nabla^2 G_\sigma * q,\qquad Z = \max_\sigma \frac{|F_\sigma - \mathrm{median}|}{1.4826\,\mathrm{MAD}}$$
  The absolute value makes it find both brightening and darkening (122).
- **Threshold from the real pair** (`null_and_crater`, 152–171; `thr_from_peaks`, 126–132). Same rule as 2.5, but the null peaks come from the real before/after pair (four noise repeats) with the crater's surroundings (120 m) masked (161). Real differences between the two images (registration residuals, lighting, real changes) therefore raise the threshold. For comparison the noise-only threshold is computed with before = before (231).
- **Real crater found?** (162–170). The maximum $Z$ within $\max(4, 3 D_{px})$ of the located crater, compared with the threshold, in each of 4 repeats.
- **Halo profile** (`halo_profile`, 174–186). Relative change $A/B - 1$ (after local gain matching, 178–179) averaged in rings of $r/D$ (edges 0, 0.5, …, 20; 175, 184), minus the background at 16–20 D (183). The halo extent is the outermost ring with |change| > 2% (186).
- **Injection into real pairs** (`inject_run`, 189–211). Only for pairs with refined RMS shift < 0.3 px (234). Depth 0.14, rim 0.028 and four halo models (29–30); 6 repeats × 2 groups of 8 craters on the D grid 1.8–6.5 m (31, 193–195), at least 130 m apart and 150 m from the real crater (199–203). Detection with the anomaly detector at the pair's own threshold; a crater is found if the maximum Z within $\max(3, 1.5 D/0.9)$ camera pixels exceeds it (209–210).
- **Pooled fit** (248–255). `fit_confirmation` over all usable pairs, and over the well-registered ones (refined RMS < 0.11 px).

### 2.8 From the curve to mission yield

`real_pairs/real_pairs_yield.py` puts the fitted $(k, w, c_{max})$ into the joint model (11–14, 21–23) and multiplies the expected pairs per year by the 2.5-year mission (23). Inside [`joint_model.py`](../flash_crater_models/joint_model.py) the curve enters twice:

- as the chance that a flash's crater is confirmed, `p_crater` (150–151), in the true-pair sum (`yield_terms`, 176–198, line 190);
- in the rate of *unrelated* confirmable new craters inside an error region (`unrelated_rate`, 165–168), which sets the false-pair term (194):
  $$\lambda_{site} = \pi r_{95}^2\, T_{archive}\,\frac{N_{10}}{A_{Moon}}\int s\,e^{-s(\ln D - \ln 10)}\,c(D)\,d\ln D$$

---

## 3. Results

### 3.1 Reproduction check (14 December 2026)

| Run | Stored result | Rerun here | Match |
|---|---|---|---|
| `selftest` (synthetic terrain, 55°) | k = 3.5 px, w = 0.08, b = 0.43 px, bias +2% (README) | k = 3.55 px, w = 0.081, c_max = 1.00, b = 0.433 px, bias +2.1% | yes |
| Real tile M1183658592LE, depth 0.14 | k = 3.410 px, w = 0.0931, b = 0.516 | identical to all digits | yes |
| Pooled real tiles, refit from stored trials | see 3.2 | identical | yes |
| `real_pairs_yield.py` | `real_pairs_yield.json` | identical | yes |

The real-pair run itself was not repeated: it needs the full NAC images, which are not in the repository and cannot be downloaded from this environment. Its numbers below are from `data/crater_injection_test/real_pairs_summary.json`.

### 3.2 Injection into four real NAC tiles (before = after + noise)

1,800 injected craters per shape (900 for depth 0.10), Sun incidence 62–82°.

| Crater shape | k (50% point) | 50% diameter | Width w | c_max | Diameter error b | Bias |
|---|---|---|---|---|---|---|
| Placeholder | 3.50 px | 3.15 m | 0.15 | 0.85 | 0.35 px | 0 |
| depth 0.20 | 3.26 px (3.23–3.27) | 2.9 m | 0.12 | 0.99 | 0.48 px | +3.1% |
| **depth 0.14 (central)** | **3.58 px (3.56–3.60)** | **3.2 m** | **0.10** | **0.99** | **0.46 px** | **+2.8%** |
| depth 0.10 | 4.19 px (4.16–4.22) | 3.8 m | 0.09 | 1.00 | 0.48 px | +1.5% |

The fitted $a$ is always about 0, so the diameter error is $b/D_{px}$ only. Per tile (depth 0.14), k ranges from 3.41 px (67.5° incidence) to 3.69 px (81.7°, where the signal is only about 100 e⁻ and the plateau drops to 0.97).

### 3.3 Real new craters (8 catalogued craters of 2.5–9.8 m)

| Crater | D | Registration after refinement | Threshold (anomaly / bowl; noise-only ≈ 6) | Found, anomaly detector | Found, bowl filter | Halo |
|---|---|---|---|---|---|---|
| C1 | 2.5 m | 0.155 px | 13.0 / 5.8 | 0/4 | 0/4 | dark, −11%, to 3 D |
| C2 | 2.8 m | 0.444 px | 16.6 / 11.3 | not located | – | – |
| C3 | 3.2 m | 0.096 px | 6.7 / 6.1 | **4/4** | 0/4 | dark, −9%, to 3 D |
| C4 | 3.5 m | 0.117 px | 12.3 / 9.4 | 1/4 | 0/4 | dark, −12%, to 6 D |
| C5 | 4.0 m | 0.056 px | 6.6 / 6.1 | **4/4** | **4/4** | bright, +23%, to 1.5 D |
| C6 | 4.8 m | 0.952 px | 29.5 / 35.7 | not located | – | – |
| C7 | 6.2 m | 0.065 px | 8.2 / 5.6 | **4/4** | **4/4** | dark, −6%, to 4 D |
| C8 | 9.8 m | 0.736 px | 62.2 / 52.6 | not located | – | – |

Registration is the deciding factor: pairs registered to about 0.1 NAC pixel have thresholds near the noise-only value and their craters of 3.2 m and more are found every time. Pairs at 0.12–0.16 px have about twice the threshold; three pairs could not be registered well enough at all.

### 3.4 Injection into the real pairs (depth 0.14, anomaly detector)

| Halo model | Subset | k | 50% diameter | w | c_max |
|---|---|---|---|---|---|
| **dark (−8% to 6 R)** | **well registered (C3, C5, C7)** | **3.63 px** | **3.3 m** | **0.21** | **1.00** |
| dark | all usable (C1, C3, C4, C5, C7) | 3.85 px | 3.5 m | 0.26 | 0.68 |
| weak (−4% to 4 R) | well registered | 5.35 px | 4.8 m | 0.12 | 0.73 |
| kit (+7.5% to 3 R) | well registered | 5.20 px | 4.7 m | 0.14 | 0.61 |
| none | well registered | 5.41 px | 4.9 m | 0.11 | 0.61 |

At the incidences of these pairs (31–52°, shorter shadows than the 62–82° tiles), a crater with no strong halo is much harder to find than in the low-Sun tiles of 3.2, where long shadows carry the signal; here the halo carries most of it.

### 3.5 Effect on yield (Option A pairs in 2.5 years, nominal factors)

| Sensor | Placeholder | Real tiles, depth 0.14 (c_max 0.85) | Pairs, well registered (c_max 0.85) | Pairs, well registered (c_max 1.0) | Pairs, all usable (fit) |
|---|---|---|---|---|---|
| Nominal | 294 | 282 | 277 | 325 | 202 |
| Measured IMX636 | 384 | 354 | 367 | 431 | 267 |
| Pessimistic | 93 | 93 | 89 | 104 | 68 |

**Bottom line.** The 50% point of the placeholder (3.5 px, 3.15 m) is confirmed within 4% by both real-image tests (3.58 px on tiles, 3.63 px on well-registered pairs). The transition is sharper on tiles (0.10) and broader on real pairs (0.21) than the assumed 0.15. The diameter error is about 0.46 px / D_px, a third worse than the assumed 0.35 px, with a +3% bias. The plateau c_max is not pinned down: about 1.0 when registration is good, 0.68 over all usable pairs, against an assumed 0.85. The yield swings from −31% to +11% around the placeholder depending on registration quality, which makes registration (not crater size) the main open driver.
