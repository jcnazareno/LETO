# LETO Structures (`05_Structure`) — Verbatim Q&A Study Log

This file stores every **verbatim user question** and every **verbatim assistant answer** starting from the Mid-Term Pitch preparation session (beginning with *"1. Why did we use Heritage Missions as inputs to Structures?"*). All source citations use clickable `file:///` Markdown links so clicking any reference opens the source file directly.

- **Scope:** Mid-Term Pitch defense & Phase B Structures design review
- **Governing Rules:** [AGENTS_Structures.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/AGENTS_Structures.md)

## Table of Contents

- [Turn 1 — Heritage Missions, LUMIO/NELIOTA & Spacecraft Category](#turn-1--heritage-missions-lumioneliota--spacecraft-category)
- [Turn 2 — Primary-Source Audit, Mass Comparison & Deliverable 1 (`STR-001`–`STR-009`) Derivation](#turn-2--primary-source-audit-mass-comparison--deliverable-1-str-001str-009-derivation)
- [Turn 3 — `AGENTS_Structures.md`, Mass Budget Categories, S15 vs. Interpolation, Residual Alignment, `Al-eq`, & `STR-008` Break-Up](#turn-3--agents_structuresmd-mass-budget-categories-s15-vs-interpolation-residual-alignment-al-eq--str-008-break-up)
- [Turn 4 — Nominal Dry Bus Derivation (Ekpo 2019), Newly Uploaded ECSS Handbooks / `STR-008` Assurance, & Morphological Matrix Tool Walkthrough](#turn-4--nominal-dry-bus-derivation-ekpo-2019-newly-uploaded-ecss-handbooks--str-008-assurance--morphological-matrix-tool-walkthrough)
- [Turn 5 — Break-Up Analysis Scope, ECSS Verification Methods (R/A), Tab 1 Deliverable Functions & Tab 2 Heritage Review](#turn-5--break-up-analysis-scope-ecss-verification-methods-ra-tab-1-deliverable-functions--tab-2-heritage-review)
- [Turn 6 — Workbook Wording & Tab 1 Fixes, `ECSS-E-ST-10-02C`, Phase B Scope, & Tab 2 Category 1 (Flight Missions) PDF Audit](#turn-6--workbook-wording--tab-1-fixes-ecss-e-st-10-02c-phase-b-scope--tab-2-category-1-flight-missions-pdf-audit)

---

## Turn 1 — Heritage Missions, LUMIO/NELIOTA & Spacecraft Category

### User Question (Verbatim)

```text
THe first round of presentations just happened today. Most of the teams were criticized heavily because they could not explain the numbers on their slides that were presented, specifically the process behind it because it was honestly done by AI. 

I am not scared for my part. I have uploaded the LETO Mid Term PItch presentation pdf that we are going to present in the "LETO_MidTermPitch". I present mainly the stakeholders and the subsystme structures slide (and any backupslide relevent to both). Could you help me prepare for it?

Perhaps we could begin with the heritage source as inputs? Why were they used? And why did we use those exact mission because NELIOTA and LUIMIO were not used so I am questioning our process too - and these are missions that also do lunar impact flash monitoring right? Also, why considering satellite of that specific category and not others like cubesats and such because LUMIO is also a cube sat? What drove a specific category and from where?
```

### Assistant Answer (Verbatim)

I read your full [LETO_MidTermPitch.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_MidTermPitch/LETO_MidTermPitch.pdf) (including your **Slide 7 & Backup 27** on Stakeholders, **Slide 15** on Structures, **Backup 26** on `STR-001`–`STR-009`, and **Backup 28** on the Morphological Matrix) plus your team's [lumio_comparison_research.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/supporting_studies/outputs/lumio_comparison_research_2026-10-29/lumio_comparison_research.md).

That exact question — *"Why Lunar Trailblazer / SMART-1 / LADEE instead of NELIOTA or LUMIO, and why a ~180 kg spacecraft instead of a CubeSat?"* — is one of the best possible professor questions. Here is the exact, airtight engineering chain behind it.

---

### 1. Why did we use Heritage Missions as inputs to Structures?

Heritage missions serve **two concrete jobs** on your Slide 15 — neither of them is "copying a science mission":

1. **Initial Mass Scaling (`initialMassBudgetEstimation.xlsx` → feeding Mission Analysis):**
   - Before CAD exists, you cannot weigh a spacecraft. Mission Analysis (`Slide 9` & `Backup 23`) needed a realistic **Bus-to-Payload mass ratio** to estimate dry mass, wet mass, and launch cost across orbit/constellation trades.
   - Instead of guessing, we extracted real printed masses from comparable lunar small satellites, stripped off ESA margins to avoid double-counting, and derived source-backed scaling ratios (`Lunar Trailblazer = 3.93×`, `LADEE = 2.59×`, plus `Ekpo 2019 = 7.47×` conservative bound), then applied ESA's margin policy (`+20%` payload, `+10%` bus, `+20%` system dry margin, `+2%` propellant residuals).
2. **Proving Structural Solutions & Failure Modes (`Morphological Matrix`, Slide 28):**
   - Heritage missions tell Structures which load paths, tank supports, and optical mounts actually survived lunar launches — and what went wrong (e.g., SMART-1's 70.6 kg motorized solar-wing penalty; LADEE's composite outgassing forcing optics covers through transit; Lunar Trailblazer's mass overrun when trying to mate two modular buses around propellant tanks).

---

### 2. Why did we NOT use NELIOTA or LUMIO as Structures heritage?

The key distinction to state clearly in Q&A is: **NELIOTA and LUMIO are *science* comparators (Slide 4), not *structural* comparators (Slide 15).** A structure does not care *what* phenomenon a camera looks at — it cares about **mass class, payload size, propellant volume (`Δv`), launch loads, and lifetime**.

- **Why NOT NELIOTA?**
  - Look at **Slide 4**: NELIOTA is a **1.2 m ground-based telescope in Greece** — not a spacecraft. It has no rocket launch loads, no propellant tank, no spacecraft bus, and no mass budget. It belongs on Slide 4 (existing science) and Slide 7 (`STK-001A` stakeholder), not in Structures.
- **Why NOT LUMIO?**
  1. **No flight heritage yet:** Per [lumio_comparison_research.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/supporting_studies/outputs/lumio_comparison_research_2026-10-29/lumio_comparison_research.md) (Sec. 1), LUMIO only entered Phase C in March 2026 (potential launch 2028). Its own form factor still has unresolved public discrepancies (`12U/12UXL ~28–30 kg` at ESA vs. `16U` at ASI) and no flight-verified mass table.
  2. **LUMIO is a CubeSat because of competition rules, not free optimization:** Per [lumio_comparison_research.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/supporting_studies/outputs/lumio_comparison_research_2026-10-29/lumio_comparison_research.md) (Sec. 5), LUMIO came out of ESA's 2017 LUCE CubeSat call, which fixed a `< 12U / < 24 kg` cap up front. Even with only *one* flash camera and *no* crater imager, LUMIO already had to break out of a standard 12U box with external protrusions (`12UXL` / `16U`).
  3. **Completely different structural/propulsion regime:** LUMIO sits in an Earth–Moon L2 halo orbit (`35,000–85,000 km`), needs only **`~80–200 m/s`** of Δv (a few kilograms of fuel), and runs a 1-year single-string mission. Its dispenser rails, tiny tank, and 28 kg bus do not scale to LETO.

---

### 3. What drove LETO's `~180 kg` Spacecraft Category (and why a CubeSat cannot do it)?

You can trace LETO's spacecraft category in **3 clean steps straight from your own pitch slides**:

1. **Mission Objectives (`Slide 6 & 8`: `MO-001`, `MO-002`, `MO-006`) → Dual Optical Payload (`Slides 11 & 12`):**
   - Unlike LUMIO (1 camera, farside flashes only, no craters), LETO must survey the **entire Moon including both poles** *and* **photograph fresh ~2–3 m craters at `0.54 m/px`**.
   - That forces **two separate optical payloads** totaling **`14.22 kg` margined** (before baffles and harness; `~15–20 kg` range):
     - **8 event-camera heads** (`2×4` IMX636 array, `11 kg` margined, **Slide 11**), plus
     - **1 crater-imaging telescope** (`115 mm` aperture, `1,070 mm` focal length, `3.22 kg` margined, **Slide 12**).
   - Add **3 star trackers + 4 reaction wheels** (`Slide 13`) for `SYS-012` no-single-point-failure redundancy and **3.7-year radiation shielding** (`Slide 26`). That hardware alone exceeds the volume and mass capacity of a 12U/16U CubeSat (`20 × 20 × 30 cm`, `~28 kg` total wet mass).
2. **Two-Phase Lunar Orbit (`Slide 9 & 19`: `2,700 km` Watch → `180 km` Crater Imaging) → Huge Propellant Mass (`Slide 16`):**
   - Entering polar lunar orbit at `2,700 km`, maintaining it for 3.6 years, and then lowering down to `180 km` for crater imaging requires **`~1,400–1,500 m/s` of Δv** — roughly **10× LUMIO's Δv**.
   - By the Tsiolkovsky rocket equation (`Isp ≈ 300 s`), pushing a `~113 kg` dry spacecraft through `~1,400 m/s` takes **`~67 kg` of chemical propellant alone** (`~37%` of wet mass) — more than **double the entire wet mass of LUMIO just in fuel**.
3. **Resulting Mass Class → Matching Heritage Missions (`Slide 15`):**
   - Payload (`~15–20 kg`) + Bus scaling (`~113 kg` dry with ESA margins) + Propellant (`~67 kg`) = **`180.2 kg` wet mass** (Minisat / ESPA-class rideshare, `150–250 kg`).
   - That is why we selected **NASA Lunar Trailblazer** (`~210 kg` wet, polar lunar orbit, `~20 kg` optical payload, `~1,000 m/s` chemical propulsion — near-twin), **ESA SMART-1** (`367 kg`, polar lunar orbit, `18.9 kg` payload, full published 12-line subsystem mass table), and **NASA LADEE** (`375 kg`, chemical lunar orbiter, `1,135 m/s` bipropellant, precision optical pointing).

---

### Two Quick Slide Catches Spotted on Your Deck (Before You Present!)

1. **Slide 15 (`Subsystem: Structures`):** Under `Morphological Matrix`, the bullet still reads `"• X Combinations of Architectures"`. If you can still edit before presenting, change `"X"` to `"8 Decisions, 39 Alternatives"` (or be ready to state it clearly out loud!).
2. **Slide 26 (`Structures Requirements Table` — Backup):** Row `STR-006` currently reads `0.02 mrad (40 µrad, 1σ)` — note that `0.02 mrad = 20 µrad` while `40 µrad = 0.04 mrad` (ADCS Slide 13 updated the alignment allocation to `40 µrad`; either way, Concept 2's `7.5 µrad` beats both easily!).

---

### Where should we go next in your prep?
Tell me which piece you want to walk through next:
1. **The Mass Numbers on Slide 15 (`≈ 113 kg` dry / `≈ 180.2 kg` wet)** — exact step-by-step math behind how your mass budget script and Mission Analysis produced them (and why `STR-001` says `118.1 kg` / `28.6 kg`).
2. **Your 9 Structures Requirements (`Backup Slide 26`)** — why each `STR-001` to `STR-009` exists and how it traces to `SYS` / `MR`.
3. **Your Stakeholders slides (`Slide 7` & `Backup Slide 27`)** — how to defend the 4 groups, traceability, and why `STK-001` is zoomed in.
4. **1-minute spoken scripts + mock professor grilling** for Slide 7 and Slide 15.

---

## Turn 2 — Primary-Source Audit, Mass Comparison & Deliverable 1 (`STR-001`–`STR-009`) Derivation

### User Question (Verbatim)

```text
1. You said for Lumnio that "Its dispenser rails, tiny tank, and 28 kg bus do not scale to LETO.". How do you know this? Where does this root from?
2. Please do not use lumio_comparison_research.md, this cannot be trusted. Surely something in the sources in 00_Organizaton says something about it? Or now? Critically analyze any information available and missing.
3. You do not provide a calculation to show me "That hardware alone exceeds the volume and mass capacity of a 12U/16U CubeSat (20 × 20 × 30 cm, ~28 kg total wet mass).". Please quote the variables you are using to calculate the "mission object - dual optical payload" that you are exlpaining. Does that refer to the payload in total? Or only part of it?
4. Do not only use the mid-term presentation although this contains currently update information. Cross-reference with the repository and also do cross-check to see any clashes in information. Any missing information from the presentation should be looked at the repository because the presentation is based on what should currently be in the repository.
5. Please summarize that explanation in a clear output with a clear pattern to understand in simple word. Quote where information is from a source - not from you..
6. Keep it at "X" combinations. Because were are talking about 250 alternatives right?
7. Please do not use the submitted LETO_SRR.pdf as most values are outdated now. Simply use the LETO MTP Presentation first, then cross-check with the Repository if the values there match, then check the repository again for anything missing, and if what you are not finding what you are missing, pull the latest update from the LETO_LaTeX Report and read from there (please include this in the AGENT.md so that you can look at it everytime you want to find a source of information).


As a next step, let us define first how we made the first output: the deliverable "sub system requirements". What the inputs are and how they were used and quoting htem verbatim when refering to them.

Please structure and organize your explanations. For each statement not belonging to your own words or thinking - please link the file to it and give the section and page number (the latter if possible).

Also, did you change anything in 02_Thermal? BEcause it is orange right now on my explorer. You are not allowed to touch this or any other sub systems other than 05_structure and 10_LaunchAndDeployment.
```

### Assistant Answer (Verbatim)

### 0. Immediate Check: `02_Thermal` Was NOT Touched

No — **I did not modify, add, or delete anything in `02_Thermal` or any subsystem outside `05_Structure` and `10_LaunchAndDeployment`**.

- **Proof from Git history**:
  - My last commit (`85050b2`) touched only `05_Structure` (`morphologicalMatrixStructures.xlsx` + your 7 ECSS PDFs) and `10_LaunchAndDeployment` (`launcherStructuralTradeOff.xlsx`).
  - `git diff --name-only` right now shows **only** `AGENTS.md` modified (per your Item 7 request below).
- **Why `02_Thermal` is orange in Explorer**: A previous `git pull origin main` left an unfinished merge sitting staged in `.git/MERGE_HEAD`, containing Tarık's commits from `origin/main` (`d03ee7e` through `15e1d2a`, ~100 files inside `02_Thermal`, with zero conflict markers left). Because you told me not to touch `02_Thermal`, I left that staged merge completely untouched.

---

### 1. `AGENTS.md` Updated (Item 7)

I updated [AGENTS.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/AGENTS.md) to codify two permanent rules:
1. **4-Step Source-of-Truth Lookup Order**:
   1. [LETO_MidTermPitch.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_MidTermPitch/LETO_MidTermPitch.pdf) first,
   2. Cross-check values against the repository (`00_OrganizationalMatters/` & `02_SubSystems/*`) and flag clashes,
   3. Search the repository for missing details,
   4. Fall back to the latest [LETO_LaTeXReport](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_LaTeXReport/).
   - Explicitly **excludes** outdated `LETO__SRR.pdf` and untrusted `lumio_comparison_research.md`.
2. **Subsystem Write-Scope Boundary**: Only edit files inside `02_SubSystems/05_Structure/` and `02_SubSystems/10_LaunchAndDeployment/` (plus `AGENTS.md` when asked); all other subsystems are strictly read-only.

---

### 2. Why Not NELIOTA, LUMIO, or a CubeSat? (Items 1, 2, 3, 5)

Below, every sourced statement is clearly labeled **[Source]** with clickable link, section, and page/slide number; my own calculation or synthesis is labeled **[Engineering Synthesis]**.

#### A. What Is Available vs. Missing in `00_OrganizationalMatters/` vs. Primary Papers (Items 1 & 2)

1. **What `00_OrganizationalMatters/` DOES say**:
   - **[Source]** [Concept Proposal.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_ProjectDescription/Lunar%20Impact%20Flash%20Monitoring%20with%20Event%20Camera%20Concept%20Proposal.pdf), p. 16:
     - *"ESA's NELIOTA programme has measured flash temperatures and impactor masses since 2017 [2]."*
     - *"ESA's LUMIO mission, a 12U CubeSat to be stationed in a halo orbit around the Earth–Moon L2 point, is designed to observe farside flashes with a conventional frame camera [3], [4]."*
     - ***"The mission is not restricted to a CubeSat form factor: platform class, aperture, mass and power are to be sized to the payload, and the team must decide whether a single large-aperture spacecraft or a constellation of smaller spacecraft better serves the science."***
   - **[Source]** [LETO_MidTermPitch.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_MidTermPitch/LETO_MidTermPitch.pdf), Slide 4 (*Existing Missions*): lists **NELIOTA** (`1.2 m telescope, Greece`, `Nearside only`, `Craters: Not measured`) and **LUMIO** (`12U CubeSat, Earth–Moon L2`, `Farside, 35 000–85 000 km away`, `CCD, 2 bands`, `Craters: Not measured`).
   - **[Source]** [01_introduction.tex](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_LaTeXReport/chapters/01_introduction.tex), Sec. 1.3–1.4 (lines 50–65): states LUMIO observes only the lunar far side at a GSD > 5 km, citing `cervone2022lumio`.

2. **What is MISSING from `00_OrganizationalMatters/` (Critical Gap Analysis)**:
   - None of the documents inside `00_OrganizationalMatters/` print LUMIO's mass budget, propellant mass, Δv, structural frame, or deployer constraints.
   - *(Warning for Q&A)*: Slide 4's footer in [LETO_MidTermPitch.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_MidTermPitch/LETO_MidTermPitch.pdf) still cites `supporting_studies/lumio_comparison`. If asked where your LUMIO numbers come from, cite the **supervisor-selected peer-reviewed papers** below instead.

3. **Where *"dispenser rails, tiny tank, and 28 kg bus"* ACTUALLY root from (Primary Sources Only — Zero `lumio_comparison_research.md`)**:
   - **Why NELIOTA is not a structural heritage mission — [Source]** [NELIOTA (Bonanos et al., 2018).pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/01_ExternalResources/AB_SupervisorSelectedResources/NELIOTA%20First%20temperature%20measurement%20of%20lunar%20impact%20flashes.pdf), Abstract (p. 1) & Sec. 2 (p. 2): NELIOTA is a ground observatory using *"the 1.2-m Kryoneri telescope"* in Greece — it is not a spacecraft at all.
   - **Why LUMIO is a CubeSat (and its exact mass, propellant, and Δv) — [Source]** [LUMIO (Cervone et al., 2022).pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/01_ExternalResources/AB_SupervisorSelectedResources/LUMIO%20A%20CubeSat%20for%20observing%20and%20characterizing%20micro-meteoroid%20.pdf):
     - **CubeSat form factor was a competition constraint** (Sec. 1, p. 309): *"LUMIO was one of the proposals submitted to the SysNova LUnar CubeSats for Exploration (LUCE) call by the European Space Agency (ESA)..."*
     - **Carried inside a mothership deployer** (Sec. 3, p. 311): *"After the launch, the LUMIO spacecraft is carried inside its mothership to a Lunar parking orbit. During the transfer the spacecraft is switched off inside its deployer..."* (1-year operational life at Earth–Moon L2).
     - **Small Δv** (Table 1, p. 312): total worst-case Δv = `174.0 m/s` unmargined / **`201.8 m/s` margined** (Artemis-2 case; CLPS case `119.5 m/s` margined).
     - **Exact Phase A mass budget** (Table 3, p. 314):
       - Payload (`LUMIO-Cam`, 1 camera): `2.37 kg` nominal / **`2.84 kg` margined** (+20%)
       - Structure (`ISIS 12U structure`): `3.37 kg` nominal / **`3.71 kg` margined** (+10%)
       - Total Dry Mass (incl. 20% system margin): **`25.34 kg`**
       - Propellant (`0.47 kg` RCS + `2.81 kg` main): `3.28 kg` nominal / **`3.35 kg` margined** (+2%)
       - **Total Wet Mass: `28.69 kg`**
     - **Already volume-limited on LUMIO** (Sec. 4.7, p. 316): *"the option of using the 12U XL structure has been left open, in order to tackle possible volume challenges caused by the Lumio-Cam baffle length..."*
   - **Exact LUMIO-Cam & 12U XL size — [Source]** [Meteoroids detection with the LUMIO lunar CubeSat (Topputo et al., 2023).pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/01_ExternalResources/AB_SupervisorSelectedResources/Meteoroids%20detection%20with%20the%20LUMIO%20lunar%20CubeSat.pdf):
     - Sec. 2.1 (p. 3): *"a 12-unit CubeSat of the so-called XL form-factor, i.e., 12 blocks of 12.2×12.2×12.2 cm³ size"* (= **`21.79 L`** total exterior volume).
     - Table 4 (p. 5) & Fig. 6 (p. 6): LUMIO-Cam (just **one** `50.8 mm` aperture, `127 mm` focal-length camera with a `150 mm` baffle) occupies an entire **`3U` length (`366 mm`)** inside the CubeSat.
   - **Where "dispenser rails" and standard 12U dimensions root from — [Source]** [SOA_NASA.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/SOA_NASA.pdf):
     - Table 6-1 (p. 171): standard `12U` CubeSat outer dimensions = **`226.3 × 226.3 × 366 mm`** (**`18.74 L`** total exterior volume), average structure mass = **`1.84 kg`**.
     - Sec. 6.2.2 (p. 173) & Sec. 6.2.3 (p. 174): *"The box that houses the CubeSats in the launch vehicle is called a dispenser (or deployer)... CubeSat dispensers have also been standardized with two constraint systems: rail-or tab-type... anodized aluminum rails and specific weight, center of gravity, and external dimensions for a successful canister or dispenser deployment."*
   - **Critical Missing Info to Admit Openly**:
     1. **LUMIO has not flown yet** — `Cervone et al. (2022)` and `Topputo et al. (2023)` report a **2020–2021 Phase A study**, not flight-proven heritage.
     2. **LETO's exact camera/baffle/tank CAD dimensions (`L × W × H`) are still `[OPEN]`/`[TBD]`** ([LETO_MidTermPitch.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_MidTermPitch/LETO_MidTermPitch.pdf) Slide 11: *"OPEN: baffle still to be designed"*; [subSystemRequirementsStructures.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/subSystemRequirementsStructures.xlsx) `STR-005` Comments).

---

#### B. Explicit Calculation: Why LETO Cannot Fit in a 12U CubeSat (Item 3)

First, an honest correction to my earlier shorthand: I wrote `20 × 20 × 30 cm` (`12 L`, the rough 10 cm-cube rule of thumb). The actual published outer volume of a standard `12U` CubeSat is **`226.3 × 226.3 × 366 mm = 18.74 L`** ([SOA_NASA.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/SOA_NASA.pdf), Table 6-1, p. 171), and LUMIO's `12U XL` is **`12 × 12.2³ cm³ = 21.79 L`** ([Topputo et al., 2023](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/01_ExternalResources/AB_SupervisorSelectedResources/Meteoroids%20detection%20with%20the%20LUMIO%20lunar%20CubeSat.pdf), Sec. 2.1, p. 3).

Second, to answer your question directly: **"dual optical payload" refers to LETO's entire scientific payload** ($m_P = m_E + m_C$) — i.e., **Instrument 1** (the 8-head event-camera suite + its 3 kg processing/bias electronics) plus **Instrument 2** (the high-resolution crater-imaging telescope).

##### 1. Exact Variables & Mass Calculation (Comparing LETO Arch A vs. LUMIO 12U)

- **[Source for variables & equations]** [LETO_MidTermPitch.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_MidTermPitch/LETO_MidTermPitch.pdf) (Slides 9, 11, 12, 15), [CALCULATIONS.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/CALCULATIONS.md) (§7.1–7.4, lines 484–594), full-fidelity Arch A run [7fd05afa425211c1.json](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/cache/runs/7fd05afa425211c1.json), and [ESA-SREPA2011097](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/ESA-SREPA2011097-Margin_philosophy_for_science_assessment_studies.pdf) (Sec. 2.1.1, pp. 5–6).

| Item | Exact Formula / Variables Used | LETO Arch A Value | LUMIO 12U ([Cervone 2022](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/01_ExternalResources/AB_SupervisorSelectedResources/LUMIO%20A%20CubeSat%20for%20observing%20and%20characterizing%20micro-meteoroid%20.pdf), Table 3, p. 314) | Ratio (LETO / LUMIO) |
| --- | --- | ---: | ---: | ---: |
| **Event-camera suite ($m_E$)** | $n_H = 2 \times 4 = 8$ heads, $D_1 = 22.5\text{ mm}$ (Slide 9 & JSON; Slide 11 prints `22 mm`). Per head: $m_H = 0.5 + 0.4(D_1/25)^3 = 0.7916\text{ kg}$ + `3.0 kg` processing/bias (`CALCULATIONS.md` §7.2) | `9.33 kg` nom / **`11.20 kg`** (+20%)* | — | — |
| **Crater imager ($m_C$)** | `GMAX3265`, $f_2 = 1{,}070\text{ mm}$, $D_2 = 115\text{ mm}$ (Slide 12). $m_C = 12.1(115/190)^3$ (`CALCULATIONS.md` §7.2) | `2.68 kg` nom / **`3.22 kg`** (+20%) | — | — |
| **Total Science Payload ($m_P$)** | $m_P = m_E + m_C$ (entire payload) | `12.02 kg` nom / **`14.42 kg`** (+20%) | `2.37 kg` nom / **`2.84 kg`** (+20%) | **5.1×** |
| **Dry Bus + System Margin** | Interpolated heritage bus (`72.61 kg` nom → `79.87 kg` +10%) + 20% ESA system margin (`18.86 kg`, `R-M1-1`) | **`98.72 kg`** (bus + sys margin) | **`22.50 kg`** (bus + sys margin) | **4.4×** |
| **Total Dry Mass ($m_{\rm dry}$)** | $m_{\rm dry} = (1.20\,m_P + 1.10\,m_{\rm bus}) \times 1.20$ | **`113.14 kg`** (Slide 15: `≈ 113 kg`) | **`25.34 kg`** | **4.5×** |
| **Total Δv** | Capture `637.0` + lowering `525.2` + station-keeping `22.3` + corr/disposal `40.0` + 10% margin `122.5 m/s` (`7fd05afa425211c1.json`) | **`1,347.0 m/s`** | **`201.8 m/s`** (Table 1, p. 312) | **6.7×** |
| **Propellant ($m_{\rm prop}$)** | $m_{\rm prop} = m_{\rm dry}\big(e^{\Delta v/(g_0 I_{\rm sp})}-1\big)\times 1.02$ at $I_{\rm sp} = 300\text{ s}$ (`CALCULATIONS.md` §7.4) | **`67.01 kg`** | **`3.35 kg`** | **20.0×** |
| **Total Launch Wet Mass** | $m_{\rm wet} = m_{\rm dry} + m_{\rm prop}$ | **`180.16 kg`** (Slides 9, 14, 15: `180.2 kg`) | **`28.69 kg`** | **6.3×** |

*\*Note: If evaluated at Slide 11's printed `D = 22 mm`, $m_E = 8(0.7726)+3.0 = 9.18\text{ kg}$ nom → `11.02 kg` margined (rounded to `11 kg` on Slide 11), making total margined payload `14.22 kg`.*

##### 2. Physics-Based Lower-Bound Volume Calculation (**[Engineering Synthesis]** from Sourced Numbers)

Because exact CAD box dimensions (`L × W × H`) for the camera baffles and tanks are still `[OPEN]`/`[TBD]`, we cannot yet sum an exact packed spacecraft volume. However, **propellant volume alone already proves a 12U/16U CubeSat is physically impossible**:

- **Propellant tank volume alone**: For $m_{\rm prop} = 67.01\text{ kg}$ of MON + MMH bipropellant (Slide 16; typical bulk mixture density $\rho_{\rm mix} \approx 1{,}150\text{ kg/m}^3$, or even using pure-MON upper bound $1{,}440\text{ kg/m}^3$), plus the mandatory **+10% tank volume margin** from **[Source]** [ESA-SREPA2011097](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/ESA-SREPA2011097-Margin_philosophy_for_science_assessment_studies.pdf) (`R-M1-10`, p. 6: *"The volume of the tanks of the propulsion modules shall be sized for the total propellant mass (including margins) plus at least 10 %"*):
  $$V_{\rm tank} = \frac{67.01\text{ kg}}{1{,}150\text{ kg/m}^3} \times 1.10 = 0.0641\text{ m}^3 = \mathbf{64.1\text{ L}} \quad (\ge 51.2\text{ L even at } 1{,}440\text{ kg/m}^3)$$
- **Compare against an entire 12U CubeSat box**:
  - Standard `12U` exterior volume = **`18.74 L`** ([SOA_NASA.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/SOA_NASA.pdf), Table 6-1, p. 171).
  - LUMIO `12U XL` exterior volume = **`21.79 L`** ([Topputo et al., 2023](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/01_ExternalResources/AB_SupervisorSelectedResources/Meteoroids%20detection%20with%20the%20LUMIO%20lunar%20CubeSat.pdf), Sec. 2.1, p. 3).
  - **Result**: LETO's propellant tanks **alone** (`~64 L`) are **~3× larger than the entire outside box of a 12U CubeSat**, before adding 8 event cameras + baffles, a `115 mm` aperture / `1,070 mm` focal-length crater telescope, 3 star trackers, 4 reaction wheels, batteries, and avionics.

##### 3. Clear Summary Pattern to Say Aloud (Item 5)

1. **Science gap drives hardware**: Unlike NELIOTA (ground telescope, nearside only) and LUMIO (12U CubeSat at L2, farside flashes only, zero crater imaging, carried by a mothership), LETO must monitor the **whole Moon** AND fly down to **180 km** to image fresh craters ([LETO_MidTermPitch.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_MidTermPitch/LETO_MidTermPitch.pdf), Slides 4, 9, 11–12).
2. **Hardware + Δv drives spacecraft class**: That mission requires `14.4 kg` of optical payload (`5×` LUMIO), `1,347 m/s` of Δv (`6.7×` LUMIO), and `67 kg` of propellant (`20×` LUMIO, `~64 L` tank volume alone), giving **`180.2 kg` wet mass** ([7fd05afa425211c1.json](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/cache/runs/7fd05afa425211c1.json); Slide 9 & 15).
3. **Spacecraft class selects heritage**: `180.2 kg` places LETO in the **Microsatellite class (`60–200 kg`)** ([Ariane 6 MLS Manual](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/10_LaunchAndDeployment/10A_LADResourcesDataLiterature/Ariane%206%20Users%20Manual%20for%20Multi-Launch%20Service.pdf), Sec. 1.3, p. 17) — which is why our structural heritage uses flown lunar micro/smallsats (**Lunar Trailblazer ~210 kg, SMART-1 366.9 kg, LADEE 375.5 kg** in [initialMassBudgetEstimation.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/initialMassBudgetEstimation.xlsx), Sheet 1 Table 3) rather than LUMIO or NELIOTA.

---

### 3. Cross-Check Table: Mid-Term Pitch vs. Repository vs. LaTeX Report (Item 4)

Following our new 4-step hierarchy, here are **every clash and missing link** found between [LETO_MidTermPitch.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_MidTermPitch/LETO_MidTermPitch.pdf), the repository (`02_SubSystems/*`), and [LETO_LaTeXReport](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_LaTeXReport/):

| # | Parameter | Mid-Term Pitch (MTP) | Repository (`02_SubSystems/*` & `00_*`) | LaTeX Report (`LETO_LaTeXReport`) | Impact / What to Know for Q&A |
| --- | --- | --- | --- | --- | --- |
| **1** | **`STR-006` alignment limit (unit typo!)** | Slide 13 (ADCS): `40 µrad`; **Slide 26 (`STR-006`): `0.02 mrad (40 µrad, 1σ)`** | [subSystemRequirementsStructures.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/subSystemRequirementsStructures.xlsx) (`STR-006`) & [CALCULATIONS.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/CALCULATIONS.md) (§2, line 77): **`20 µrad (0.02 mrad)`** | Not yet in Ch. 6 (`[TBD]`) | **Watch out!** `0.02 mrad = 20 µrad`, NOT `40 µrad` (`0.04 mrad`). Slide 26 updated `(20 µrad)` to `(40 µrad)` to match Slide 13 but left `0.02 mrad`. Know both numbers (`20 µrad` tighter repo spec vs. `40 µrad` ADCS Slide 13 allocation). |
| **2** | **Star tracker count & model** | Slide 13, Slide 25 (`ADC-008`), Slide 26 (`STR-006`): **3× `ST-16RT2`** | [subSystemRequirementsStructures.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/subSystemRequirementsStructures.xlsx) (`STR-005`/`STR-006`) & [CALCULATIONS.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/CALCULATIONS.md) (§7.2, line 530): **2× `ST-16RT2`**; `06_Adcs/Datasheets/` & `02_Thermal`: **Terma T1** | Not yet in Ch. 6 (`[TBD]`) | ADCS Slide 13 adds a 3rd star tracker for single-fault tolerance (`SYS-012`/`ADC-008`), and explicitly notes tracker choice is still `TBD` pending closed-loop simulation. |
| **3** | **Mission lifetime** | Slides 14, 19, 26: **`3.6 + 0.1 = 3.7 years`** | [7fd05afa425211c1.json](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/cache/runs/7fd05afa425211c1.json): **`3.7 yr`**; [systemRequirements.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_SystemRequirements/systemRequirements.xlsx) (`SYS-001`, `SYS-007`), [subSystemRequirementsStructures.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/subSystemRequirementsStructures.xlsx), `LETO Power Subsystem.xlsx` (`PWR-004`): **`3.5 years [TBR]`** | [05_system_requirements.tex](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_LaTeXReport/chapters/05_system_requirements.tex) (Table 5.1, lines 22 & 28): **`3.5 years [TBR]`** (`2.5 + 0.5 yr` in `SYS-002`/`003`) | Optimizer extended watch phase to `3.6 yr` + `0.1 yr` imaging (`3.7 yr`) to hit pair yield; `SYS-001`/`SYS-007` and repo tables still carry `3.5 yr [TBR]` until formal baseline freeze. |
| **4** | **Event-camera aperture & payload mass** | Slide 9: `D = 22.5 mm`; **Slide 11: `D = 22 mm`, `11 kg` margined**; Slide 12: `3.22 kg` margined | [7fd05afa425211c1.json](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/cache/runs/7fd05afa425211c1.json): **`D = 22.5 mm`**, `11.20 kg` + `3.22 kg` = `14.42 kg` margined; [initialMassBudgetEstimation.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/initialMassBudgetEstimation.xlsx) Sheet 3 still holds placeholder **`20 kg` nom (`24 kg` margined)** | Ch. 10 Table 10.1 is `[TBD]` | Minor rounding mismatch (`22` vs `22.5 mm`, `11` vs `11.2 kg`); your standalone Excel calculator still has the earlier `20 kg` test input (`214.9 kg` wet), whereas Gordon's optimizer ran your exact workbook equations on `12.02 kg` nom payload to get `180.2 kg`. |
| **5** | **Propulsion Δv, dry mass & propellant** | Slides 9, 14, 15: **`180.2 kg` wet / `113 kg` dry**; **Slide 16 (Propulsion): `~1,500 m/s`, `86.4 kg` MON+MMH** | [7fd05afa425211c1.json](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/cache/runs/7fd05afa425211c1.json): **`1,347 m/s`, `67.01 kg` prop** on `113.1 kg` dry; [thruster_tradeoff.m](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/04_Propulsion/Matlab/thruster_tradeoff.m) (lines 17–22, 43): uses **`140 kg` dry**, `h_high = 7,000 km`, `h_low = 160 km`, `+20%` Δv margin → `86.4 kg` prop (`~226 kg` wet)! | Ch. 4 & Ch. 6 `[TBD]` | Major cross-subsystem clash! Propulsion has not yet synced to the `113.1 kg` dry / `2,700 → 180 km` baseline (`67.0 kg` prop). |
| **6** | **Structures dry-mass cap** | Slide 15: `≈ 113 kg` dry; **Slide 26 (`STR-001`): `≤ 118.1 kg` dry / `≤ 28.6 kg` (`26.0 kg` nom) structure** | [7fd05afa425211c1.json](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/cache/runs/7fd05afa425211c1.json): **`113.1 kg` dry / `21.6 kg` nom (`23.8 kg` +10%) structure**; [subSystemRequirementsStructures.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/subSystemRequirementsStructures.xlsx) `STR-001` keeps `118.1 / 28.6 kg [TBR]` cap | Ch. 10 Table 10.1 `[TBD]` | **Not a violation — this is positive margin!** Your `28.6 kg [TBR]` cap comes from the earlier S15 bottom-up baseline (`26 kg` nom, [CALCULATIONS.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/CALCULATIONS.md) §7.3, line 546), and the `180.2 kg` baseline currently sits cleanly underneath it (`23.8 kg < 28.6 kg`). |
| **7** | **Power budget & sizing** | Slide 14: `180.2 kg`, `3.6 yr + imaging`, solar arrays + battery | [LETO Power Subsystem.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/03_Power/LETO%20Power%20Subsystem.xlsx): Power Budget rows are empty (`0 W`), Battery/Solar sheets evaluate to `#VALUE!`, `PWR-004` still says `3.5 years` | Ch. 6 & Ch. 10 `[TBD]` | Explains why solar-array area (`AD-06`) is still `[TBD]` for Structures! |
| **8** | **Flash energy error (`MSC-005` vs `MR-008`)** | Slide 24 (`PAY-007`): `≤ 25 % [TBR] (1σ)` | `missionRequirements.xlsx` (`MR-008`): `≤ 25 %` | [02_mission_objectives_and_deliverables.tex](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_LaTeXReport/chapters/02_mission_objectives_and_deliverables.tex) (`MSC-005`, line 79): **`≤ 33 %`** vs. [03_mission_requirements_and_design_drivers.tex](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_LaTeXReport/chapters/03_mission_requirements_and_design_drivers.tex) (`MR-008`, line 28): **`≤ 25 %`** | Internal requirements inconsistency inside the LaTeX report. |
| **9** | **Thermal altitudes & citations** | Slide 18: `2,700 km` observation (synced!) | `02_Thermal/simscape/observation2700km.md` & `imagingComparison.md` synced to `2,700 / 180 km` + `GMAX3265`; `thermalInputRegister.csv` still shows `3,000 km` / `260 km` metadata | Ch. 6 `[TBD]`; Slide 4 footer still mentions `lumio_comparison` and Slide 6 cites `LETO SRR §1.1` | Thermal updated its Simscape runs to match MTP, while its older input register retains `3,000/260 km`. |

---

### 4. Keeping `"X Combinations of Architectures"` on Slide 15 (Item 6)

**Yes — keep `"X Combinations of Architectures"` on Slide 15.** Just make sure you know the exact number behind `X` if a professor asks:

- **[Source]** [morphologicalMatrixStructures.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/morphologicalMatrixStructures.xlsx) (Tab `03_Morphological_Matrix`, Rows 2–9) and [LETO_MidTermPitch.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_MidTermPitch/LETO_MidTermPitch.pdf) (Slide 28):
  - There are **8 architectural decisions** (`AD-01` to `AD-08`) with `[4, 4, 5, 5, 5, 5, 5, 5]` options = **39 individual alternatives**.
  - **[Calculation]**: Picking 1 option per row gives **$4 \times 4 \times 5^6 = 250{,}000$ raw architectural combinations** (**250,000**, not 250!).
  - If `AD-01` (launcher interface, deferred pending launcher) and `AD-06` (solar array accommodation, equalized pending Power) are held fixed, the remaining 6 active rows give $4 \times 5^5 = \mathbf{12{,}500}$ combinations — which is why we screen incompatible options in Tab 4 before assembling **3 coherent candidate concepts**.

---

### 5. Next Step — How Deliverable 1 (`Subsystem Requirements`) Was Built

Deliverable 1 is [subSystemRequirementsStructures.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/subSystemRequirementsStructures.xlsx) (presented on [LETO_MidTermPitch.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_MidTermPitch/LETO_MidTermPitch.pdf), Slide 15 & Backup Slide 26: `STR-001` through `STR-009`).

#### Step 1: The Process (How Inputs Become Outputs) — **[Engineering Synthesis]**
1. **Screen every System Requirement (`SYS-001`–`SYS-012`)** in Sheet `01_System_Requirements` to separate which ones impose physical obligations on the spacecraft structure (**5 applicable**: `SYS-001`, `SYS-004`, `SYS-007`, `SYS-009`, `SYS-012`) from operational/software/RF ones (**6 not applicable**: `SYS-002`, `SYS-003`, `SYS-005`, `SYS-006`, `SYS-008`, `SYS-011`; plus retired `SYS-010`).
2. **Decompose each applicable `SYS` clause into verifiable structural "shall" requirements (`STR-001`–`STR-009`)** in Sheet `02_STR_Subsystem_Requirements`, keeping strict one-to-many traceability (`Trace (SYS)` column).
3. **Populate quantitative thresholds ONLY where a team/standard source exists** (and tag provisional ones `[TBR]`), while **explicitly keeping `[TBD]`** wherever an upstream decision is not yet frozen (launcher selection, CAD dimensions, radiation dose-depth allocation) so zero numbers are invented.

#### Step 2: Verbatim Master List of Inputs Used

- **Input A — Applicable System Requirements** ([systemRequirements.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_SystemRequirements/systemRequirements.xlsx), Sheet `System_Requirements`, Rows 2–12; identically printed in [05_system_requirements.tex](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_LaTeXReport/chapters/05_system_requirements.tex), Sec. 5.1, Table 5.1, lines 22–32):
  - **`SYS-001`** (Row 2 / line 22): *"The spacecraft shall operate for at least 3.5 years [TBR] after launch."*
  - **`SYS-004`** (Row 5 / line 25): *"The spacecraft shall comply with the launch provider guidelines for mass, launcher integration and launch-environment hardening"* (Verification printed verbatim: *"A: mass budget, A: Size budget, S: Vibration modes and launch atmosphere, R: Launcher Interface design"*).
  - **`SYS-007`** (Row 8 / line 28): *"Each electronic unit shall keep its required performance after the total ionising dose it receives in 3.5 years [TBR], multiplied by a design margin of 2 [TBR]."*
  - **`SYS-009`** (Row 10 / line 30): *"...(b) meeting lunar debris-mitigation and end-of-life disposal requirements (zero operational debris release, accidental break-up probability < 10⁻³, ephemeris provision, and disposal success probability > 0.9)..."*
  - **`SYS-012`** (Row 12 / line 32): *"The spacecraft shall fulfil all primary mission objectives independent of any single point failure."*

- **Input B — Standards & Regulations Behind `STR-001`, `STR-004`, `STR-008`**:
  - **ESA Margin Philosophy** ([ESA-SREPA2011097](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/ESA-SREPA2011097-Margin_philosophy_for_science_assessment_studies.pdf), Sec. 2.1.1, p. 5):
    - `R-M1-4` (`R-M2-42`): *"≥ 10 % for 'Off-The-Shelf' items requiring minor modifications (ECSS Category: C, see ECSS-E-ST-10-02C)"* — applied to Structures (`26.0 kg + 10% = 28.6 kg`).
    - `R-M1-1`: *"The total dry mass at launch of the spacecraft shall include an ESA system level mass margin of 20 % of the nominal dry mass at launch..."*
  - **ESA Space Debris Mitigation Standard** ([ESSB-ST-U-007](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_SystemRequirementsReport/AA_ResourcesForSRR/ESSB-ST-U-007_Issue_1_Revision_1_23_October_2025.pdf), Sec. 5.7.1, p. 50):
    - `5.7.1 a`: *"The spacecraft or launch vehicle orbital stage shall be designed not to release space debris into Lunar orbits during normal operations."*
    - `5.7.1 c`: *"The accidental break-up probability of a spacecraft or launch vehicle orbital stage in Lunar orbit shall be less than 10⁻³ until its end of life."*
  - **ECSS Structural Safety Factors** ([ECSS-E-ST-32-10C](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/05AA_ECSS_Handbooks/ECSS-E-ST-32-10C.pdf), Sec. 4.3.2, Table 4-3 p. 21 & Table 4-5 p. 23): for a Satellite verified with test, `FOSY = 1.1`, `FOSU = 1.25` (metallic parts), buckling `FOSU = 1.25` (or `FOSY = 1.25`, `FOSU = 2.0` if verified by analysis only).

- **Input C — Other Subsystems & Mission Analysis Inputs**:
  - **Mission Analysis S15 & Optimizer Mass Baseline**: [CALCULATIONS.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/CALCULATIONS.md) (§7.3 Table, line 546: S15 nominal structure = `26 kg`; §7.4 & [7fd05afa425211c1.json](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/cache/runs/7fd05afa425211c1.json): Arch A = `180.2 kg` wet / `113.1 kg` dry / `21.6 kg` nominal structure / `3.6 + 0.1 = 3.7 yr`).
  - **Payload & ADCS Alignment Allocation**: [CALCULATIONS.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/CALCULATIONS.md) (§2, line 77): *"combine it with residual alignment $\sigma_{\rm align} = 20\text{ }\mu\text{rad}$ by default"*; vs. [LETO_MidTermPitch.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_MidTermPitch/LETO_MidTermPitch.pdf) Slide 13: *"25 µrad tracker RSS with 40 µrad alignment = 47 µrad ≤ 48 µrad budget"* and *"3 units for redundancy"* (Slide 25 `ADC-008`).
  - **Launcher Selection Deferred**: [LETO_Meeting_06122026.txt](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_Meetings/LETO_Meeting_06122026.txt) (lines 431–449): team agreed it is too early to freeze Ariane 6 vs. Falcon 9 pending lunar transfer trajectory — while exact candidate values are already compiled in [launcherStructuralTradeOff.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/10_LaunchAndDeployment/10B_LADAnalysis/launcherStructuralTradeOff.xlsx).

#### Step 3: Requirement-by-Requirement Derivation Map (`STR-001`–`STR-009`)

| STR ID | Parent `SYS` Verbatim Driver | Additional Sourced Inputs Used | How We Derived the Requirement (**[Engineering Synthesis]**) | Status & Q&A Watch-Item |
| --- | --- | --- | --- | --- |
| **STR-001** *(Mass)* | `SYS-004`: *"comply with the launch provider guidelines for mass"* | S15 baseline `26.0 kg` nom ([CALCULATIONS.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/CALCULATIONS.md) §7.3, line 546); `+10%` bus maturity margin ([ESA-SREPA2011097](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/ESA-SREPA2011097-Margin_philosophy_for_science_assessment_studies.pdf) `R-M2-42`, p. 5) | Converted system mass constraint into a not-to-exceed structural cap: `118.1 kg [TBR]` dry / `28.6 kg [TBR]` (`26.0 × 1.10`) structure. | Current Arch A (`113.1 kg` dry / `23.8 kg` margined structure) sits safely **below** this cap. |
| **STR-002** *(Stowed Envelope)* | `SYS-004`: *"...launcher integration"* + Verification *"A: Size budget"* | Launcher deferred ([LETO_Meeting_06122026.txt](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_Meetings/LETO_Meeting_06122026.txt), lines 431–449); candidate envelopes in [launcherStructuralTradeOff.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/10_LaunchAndDeployment/10B_LADAnalysis/launcherStructuralTradeOff.xlsx) `KPI-02` | Kept `[TBD] mm × [TBD] mm × [TBD] mm` honestly until launcher is frozen, explicitly including stowed appendages and baffles. | Candidate envelopes already documented (`Ø1,490 mm` Ariane 6 MAS-H vs. `1,041 × 1,207 × 1,168 mm` SpaceX Full Plate). |
| **STR-003** *(Launcher Interface)* | `SYS-004`: *"...launcher integration"* + Verification *"R: Launcher Interface design"* | Candidate adapters in [launcherStructuralTradeOff.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/10_LaunchAndDeployment/10B_LADAnalysis/launcherStructuralTradeOff.xlsx) `KPI-04` (`PAS 610 S`, `PAS 381 S`, SpaceX 15"/24") | Mandates a bolt-on/clamp-band separation interface compatible with the selected adapter `[TBD]` without modifying provider hardware. | Closes immediately once `10_LaunchAndDeployment` picks the launcher. |
| **STR-004** *(Static Strength & Buckling)* | `SYS-004`: *"...launch-environment hardening"*; `SYS-012`: *"independent of any single point failure"* | Candidate QSLs in [launcherStructuralTradeOff.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/10_LaunchAndDeployment/10B_LADAnalysis/launcherStructuralTradeOff.xlsx) `KPI-05`/`06` (e.g., `±9.0 g` axial / `±4.5 g` lateral Ariane 6 Microsat); [ECSS-E-ST-32-10C](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/05AA_ECSS_Handbooks/ECSS-E-ST-32-10C.pdf) Tables 4-3 & 4-5 (pp. 21, 23) | Primary structure cannot be made redundant, so `SYS-012` is met by **positive Margin of Safety (`MoS ≥ 0`)** against yield, ultimate, and buckling under worst-case launch + maneuver loads. | Load factors & safety factors stay `[TBD]` until launcher & verification route (test vs. analysis-only) are chosen. |
| **STR-005** *(Accommodation & FOV)* | `SYS-004`: *"launcher integration"*; `SYS-012`: *"fulfil all primary mission objectives"* | Payload (`8` event heads + crater camera, Slides 11–12), ADCS (star trackers, Slide 13), Propulsion (`67 kg` prop) | Requires structural mounting for all PBS items while keeping camera FOVs unobstructed and thruster plumes clear per ICD `[TBD]`. | Physical unit sizes & baffles still `[TBD]` across Payload/Propulsion/Bus. |
| **STR-006** *(Alignment Stability)* | `SYS-001`: *"operate for at least 3.5 years [TBR]"*; `SYS-012`: *"fulfil all primary mission objectives"* | [CALCULATIONS.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/CALCULATIONS.md) §2 (`20 µrad` / `0.02 mrad`); [LETO_MidTermPitch.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_MidTermPitch/LETO_MidTermPitch.pdf) Slide 13 (`40 µrad`, 3 trackers), Slide 19 (`3.7 yr`) | Translates `MR-006` flash localization & `ADC-001` into a thermo-elastic angular stability limit between event cameras, crater imager, and star trackers over full mission life. | **Known clash**: Slide 26 prints `0.02 mrad (40 µrad)` + `3` trackers + `3.7 yr`; Excel prints `0.02 mrad (20 µrad)` + `2` trackers + `3.5 yr`. |
| **STR-007** *(Radiation Shielding)* | `SYS-007`: *"total ionising dose it receives in 3.5 years [TBR], multiplied by a design margin of 2 [TBR]"*; `SYS-001` | Mission lifetime (`3.5 yr` in `SYS-007` vs. `3.7 yr` on Slide 19 & Slide 26) | Allocates the physical Al-equivalent wall/housing thickness (`[TBD] mm`) needed so avionics survive TID × 2. | Wall thickness `[TBD]` awaits the finalized lunar radiation dose-depth curve. |
| **STR-008** *(Debris & Containment)* | `SYS-009`: *"zero operational debris release, accidental break-up probability < 10⁻³"* | [ESSB-ST-U-007](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_SystemRequirementsReport/AA_ResourcesForSRR/ESSB-ST-U-007_Issue_1_Revision_1_23_October_2025.pdf), Sec. 5.7.1 a & c (p. 50) | Translates ESA's Zero-Debris lunar orbit rule into structural hardware: captive fasteners, non-fragmenting separation/deployment mechanisms, no structural break-up through disposal. | Fully traceable to `STK-004B` → `SYS-009` → `ESSB-ST-U-007` Sec. 5.7.1! |
| **STR-009** *(Vibrational Modes)* | `SYS-004`: *"launch-environment hardening"* + Verification *"S: Vibration modes and launch atmosphere"* | Candidate frequencies in [launcherStructuralTradeOff.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/10_LaunchAndDeployment/10B_LADAnalysis/launcherStructuralTradeOff.xlsx) `KPI-09`/`10` (Ariane 6 Microsat: `> 60 Hz` axial / `> 30 Hz` lateral; SpaceX: `> 40 Hz` all modes) | Sets minimum stowed first lateral and first axial natural frequencies (`[TBD] Hz`) to prevent resonance coupling with the rocket. | Closes immediately once `10_LaunchAndDeployment` freezes the launcher. |

Whenever you are ready, we can walk through **Deliverable 2 (`initialMassBudgetEstimation.xlsx` — how `≈ 113 kg` dry and `≈ 180.2 kg` wet were computed)** with the same strict verbatim sourcing!

---

## Turn 3 — `AGENTS_Structures.md`, Mass Budget Categories, S15 vs. Interpolation, Residual Alignment, `Al-eq`, & `STR-008` Break-Up

### User Question (Verbatim)

```text
1. Please do not use the AGENTS.md file directly under LETO, but create a new one specifically for 05_Structure called AGENTS_Structures.md. Revert AGENT.md back to before you changed it.
2. I like the way this explanation method is so far with the use of the sources and the links to it and the table and pages being references and the italic format and the quotations - basically how you just explained it just now - please note everything in your method of that explanation down. Please ensure this method is documented in the AGENTS_Structures.md file too.
3. I do not get where the following came from that you explained: "Dry Bus + System Margin	Interpolated heritage bus (72.61 kg nom → 79.87 kg +10%) + 20% ESA system margin (18.86 kg, R-M1-1)	98.72 kg (bus + sys margin)	22.50 kg (bus + sys margin)	4.4×". What is bus and dry bus? Is this under payload? How is mass (mass budget) separated into categories again in astronautics / satellites?
4. For Input C "Mission Analysis S15 & Optimizer Mass Baseline": Firstly, isn't the wet, dry, and nominal structure mass interpolated from the intial budget mass estimation in structures? IF yes, how was it interpolated? We will talk about it how the initial budget mass estimation works later - but I feel the input was kind of a loop, no? Where is even this 26 kg nominal structure(you called it an S15 baseline - what is even S15?) from and why is it not from structures and should it not be from structures? Correcty and Critically assess my thinking. For "Payload & ADCS Alignment Allocation", what is residual alignment? I have never heard of it and why is it related as an input for structures?
5. For the clash, we just need to update the correct excel / excel files to what CALCULATIONS.md states which is 20 µrad / 0.02 mrad. Please ignore the backupslides for structures subsystem requirements.
6. You said for STR-007's "How we derived the requirement": "Allocates the physical Al-equivalent wall/housing thickness". Why suddenly the choice of Al = Aluminum? We did not trade-off in materials up to this point - especially since the morphological matrix had not been made at this point of discussion about the sub system requirements.
7. For STR-008, do we calculate later on the break-up probability? Where? And how and where exactly do we get this formula from? Also the ECSS?
8. Another feedback: I am not sure if I already stated this but, please store all the questions verbatim and the answers you gave verbatim in a file format in which I am also able to click the source and it opens it up for me - basically almost like copy of our chat for me to look back to. I believe it begain with you answer my questions after I mentioned about the Mid Term Pitch. For example, your first answer was to the question "1. Why did we use Heritage Missions as inputs to Structures?".
```

### Assistant Answer (Verbatim)

### 1. Root `AGENTS.md` Reverted & `AGENTS_Structures.md` Created

- **Root `AGENTS.md` reverted:** Restored [AGENTS.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/AGENTS.md) byte-for-byte back to its original pre-edit commit (`4eda803`, `doc-update-2026-12-02`) before any Structures-specific rules were added (`git diff 4eda803 -- AGENTS.md` is now completely empty).
- **Dedicated Structures guidance created:** Created [AGENTS_Structures.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/AGENTS_Structures.md) strictly inside `02_SubSystems/05_Structure/`. It records:
  1. The strict 4-step Source-of-Truth lookup order (`LETO_MidTermPitch.pdf` → cross-check with repository → search repository for missing details → fall back to latest `LETO_LaTeXReport`) and explicit exclusions (`LETO__SRR.pdf` and `lumio_comparison_research.md`).
  2. The strict Subsystem Write-Scope Boundary (`02_SubSystems/05_Structure/` and `02_SubSystems/10_LaunchAndDeployment/` only; never edit `02_Thermal`, other subsystems, or root `AGENTS.md`).
  3. The full Explanation, Citation & Verification Method (see Item 2 below).
  4. The Verbatim Q&A Study Log convention (see Item 8 below).

---

### 2. Documented Explanation & Citation Method (Saved in `AGENTS_Structures.md`)

Everything about the explanation style you liked is now formally locked into Section 3 of [AGENTS_Structures.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/AGENTS_Structures.md):

| Element | Standard Rule Documented in `AGENTS_Structures.md` |
| :--- | :--- |
| **Origin Tags** | Label every claim explicitly as **`[Source]`** (from a document), **`[Calculation]`** (explicit variables, formula, and math), or **`[Engineering Synthesis]`** (own reasoning or critical assessment) so quoted facts and own thinking never mix. |
| **Clickable Links & Locators** | Every `[Source]` uses a clickable `file:///` Markdown link (forward slashes, `%20` for spaces) plus the exact **section, table, figure, slide, tab/row, or line number**, AND the **page number** wherever printed. |
| **Verbatim Quotes** | Quote primary passages word-for-word in **italics inside double quotation marks**: *"exact verbatim passage"*. Never edit text inside quotation marks; explicitly flag gaps if a value is missing from the sources. |
| **Structure & Tables** | Numbered sections matching your questions, horizontal dividers (`---`), compact comparison/traceability tables, plain English with expanded abbreviations, and preservation of `[TBR]`/`[TBD]` and verification codes (`A`/`T`/`R`/`I`/`S`). |
| **Clash & Honesty Check** | Explicitly report every clash between `LETO_MidTermPitch.pdf`, repository files, and Excel workbooks, and critically audit assumptions instead of hiding inconsistencies. |

---

### 3. Spacecraft Mass Budget Categories: What Are "Bus", "Dry Bus", and "Payload" (and Where Did `98.72 kg` Come From)?

#### A. Simple Definition: Is the Bus Under Payload?

**[Engineering Synthesis]** **No — the bus is NOT under the payload.** In astronautics, a spacecraft's physical hardware (with empty fuel tanks) is split into **two equal top-level halves sitting side by side**:

1. **Payload ($m_P$):** The scientific instruments that actually perform the mission and produce the science data. For LETO, that is the **8 IMX636 event-camera heads + bias/processing electronics + GMAX3265 crater imager** (`12.02 kg` nominal).
2. **Spacecraft Bus / Platform ("Dry Bus", $m_{\rm bus}$):** The "house" or carrier vehicle that keeps the payload alive, powered, pointed, cooled, connected to Earth, and structurally held together during launch and orbit. It contains **8 supporting subsystems**: Structure & Mechanisms, Electrical Power (EPS), Propulsion **dry hardware** (empty tanks, valves, pipes, thrusters — *zero fuel*), Attitude Determination and Control (ADCS), Telemetry, Tracking & Command (TT&C), On-Board Data Handling (OBDH), Thermal Control (TCS), and Wiring Harness.
3. **"Dry" vs. "Wet" Mass:**
   - **Dry mass** = the complete spacecraft with **empty propellant tanks** (Payload + Bus + Margins).
   - **"Dry bus"** = the bus hardware alone with **empty propellant tanks**.
   - **Wet mass (Launch Mass)** = **Total Dry Mass + Propellant Mass** (usable fuel + 2% unusable residual fuel trapped in pipes/tanks).

#### B. Official Standard Hierarchy (Verbatim Sources)

- **[Source]** [ESA-SREPA2011097-Margin_philosophy_for_science_assessment_studies.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/ESA-SREPA2011097-Margin_philosophy_for_science_assessment_studies.pdf), **Sec. 2.1.1 (pp. 5–6)** & **Sec. 2.2 (p. 7)**:
  - **`R-V-2` (p. 7)** explicitly separates spacecraft hardware into two halves: *"All equipment (including both platform and payload items)..."* (*"platform"* is ESA's synonym for *"bus"*).
  - **`R-M1-4` (p. 5)** applies equipment-level maturity margins: *"R-M2-42: ≥ 10 % for 'Off-The-Shelf' items requiring minor modifications"* (used for LETO bus subsystems) and *"R-M1-43: ≥ 20 % for new designed / developed items, or items requiring major modifications or re-design"* (used for LETO's new event-camera payload).
  - **`R-M1-2` (p. 5)**: *"The nominal dry mass at launch does not include the ESA system level mass margin, but shall include the design maturity mass margins to be applied at equipment level (R-M1-4)."*
  - **`R-M1-1` (p. 5)**: *"The total dry mass at launch of the spacecraft shall include an ESA system level mass margin of 20 % of the nominal dry mass at launch (this shall include the equipment level margin as specified in R-M1-4)."*
  - **`R-M1-3` (p. 5)**: *"This ESA system level mass margin shall: Be explicitly visible and traceable in the overall mass budget of the spacecraft composite; Be uniformly distributed among the dry mass of all modules or elements of the spacecraft composite; Not include any propellant residuals or unused propellant."*
  - **`R-M1-5` & `R-M1-6` (p. 5)**: *"The propellant calculation shall be based on the total dry mass at launch (as defined in R-M1-1)."* / *"A 2% of propellant residuals shall be added to the propellant calculated in R-M1-5."*
  - **`R-M1-7` (p. 5)**: *"Harness mass shall be considered to be at least 5 % of nominal dry mass."*
  - **`R-M1-9` (p. 6)**: *"The propulsion modules of the spacecraft shall be designed and sized for the total wet mass, including the previously mentioned margins."*
- **[Source]** [Mission Design Process Part 2.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/01_ExternalResources/AA_Lectures/Mission%20Design%20Process%20Part%202.pdf), **Slides 50–51** (*System Budgets*): establishes the same standard satellite budget separation (Mass, Power, $\Delta v$, Propellant, Link) rolled up from payload + bus subsystems + margins.

#### C. Complete LETO Architecture A Mass Tree (Showing Exactly Where `98.72 kg` Came From)

**[Source]** [7fd05afa425211c1.json](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/cache/runs/7fd05afa425211c1.json) (`architectures.A.best.spacecraft.parametric`) and [CALCULATIONS.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/CALCULATIONS.md), **§7.4, lines 582–592**:

| Level | Category | What Is Inside | LETO Arch A Value | ESA Rule (`ESA-SREPA2011097`, pp. 5–6) |
| :--- | :--- | :--- | ---: | :--- |
| **1a** | **Nominal Payload ($m_P$)** | 8× IMX636 event heads (`6.33 kg`) + bias/processing (`3.00 kg`) + GMAX3265 crater imager (`2.68 kg`) | `12.02 kg` | Unmargined science hardware |
| **1b** | **Payload Maturity Margin (+20%)** | `0.20 × 12.0158 kg` | `+2.40 kg` | `R-M1-4` (`R-M1-43`, p. 5) |
| **1** | **Margined Payload ($P_m$)** | `12.0158 + 2.4032 kg` | **`14.42 kg`** | Science half of dry spacecraft |
| **2a** | **Nominal Dry Bus ($m_{\rm bus}$)** | Structure (`21.61`) + EPS (`15.86`) + Propulsion dry (`10.88`) + ADCS (`7.54`) + TT&C (`5.05`) + OBDH (`5.05`) + Thermal (`2.58`) + Harness (`4.24`) − ST-16RT2 tracker delta (`0.214`) | `72.61 kg` | Unmargined platform hardware (`R-M1-7` 5% harness) |
| **2b** | **Bus Maturity Margin (+10%)** | `0.10 × 72.6065 kg` | `+7.26 kg` | `R-M1-4` (`R-M2-42`, p. 5) |
| **2** | **Margined Dry Bus ($B_m$)** | `72.6065 + 7.2606 kg` | **`79.87 kg`** | Platform half of dry spacecraft |
| **3** | **Nominal Dry Mass at Launch** | `P_m + B_m = 14.4189 + 79.8671 kg` | **`94.29 kg`** | `R-M1-2` (p. 5) |
| **4** | **ESA System-Level Margin (+20%)** | `0.20 × 94.2860 kg` (uniformly covers *both* payload and bus) | **`+18.86 kg`** | `R-M1-1` & `R-M1-3` (p. 5) |
| **5** | **Total Dry Mass at Launch ($m_{\rm dry}$)** | `94.2860 + 18.8572 kg` (empty of fuel) | **`113.14 kg`** (`≈ 113 kg` Slide 15) | `R-M1-1` (p. 5) |
| **6** | **Propellant Mass ($m_{\rm prop}$)** | Usable fuel for `Δv = 1,347 m/s` at `Isp = 300 s` via Tsiolkovsky + `2%` residuals | **`+67.01 kg`** | `R-M1-5` & `R-M1-6` (p. 5) |
| **7** | **Total Wet Launch Mass ($m_{\rm wet}$)** | `113.1433 + 67.0133 kg` | **`180.16 kg`** (`180.2 kg` Slides 9, 14, 15) | `R-M1-9` (p. 6) |

**[Engineering Synthesis]** **Why did my previous table print `98.72 kg`?** Only because that compact LETO-vs-LUMIO comparison table combined **Level 2 (`79.87 kg` margined dry bus) + Level 4 (`18.86 kg` ESA system margin) = `98.72 kg`** into one row (`14.42 + 98.72 = 113.14 kg` dry). Keeping Level 4 (`18.86 kg`) on its own separate line—exactly as shown above—is much clearer and strictly follows `R-M1-3` (p. 5), because that 20% ESA system margin protects *both* the payload and the bus uniformly.

---

### 4. Critical Assessment of the S15 (`26 kg`) vs. Interpolation Model & Explanation of "Residual Alignment"

#### A. How the Phase B Mass (`180.2 kg` / `113.1 kg` / `21.6 kg`) Was Interpolated from Structures

- **[Source]** [initialMassBudgetEstimation.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/initialMassBudgetEstimation.xlsx), **Sheet `02_Heritage_Data` (Rows 1–16)** and **Sheet `03_LETO_Mass_Calculator` (Rows 1–21)**:
  Your Structures workbook built **3 external heritage anchor points** `(Payload Mass P, Nominal Bus Mass B)` from primary literature in `05A_StructuresResourcesDataLiterature/`:
  1. **Ekpo (2019)**: `(9.5 kg payload, 71.01 kg nominal bus)` → bus-to-payload ratio $r_E = 7.47\times$.
  2. **NASA Lunar Trailblazer (Ehlmann et al., 2022)**: `(20.0 kg payload, 78.57 kg reconstructed nominal bus)` → $r_{\rm TB} = 3.93\times$.
  3. **NASA LADEE (Elphic et al., 2014)**: `(49.6 kg payload, 128.24 kg reconstructed nominal bus)` → $r_L = 2.59\times$.
- **[Source]** [CALCULATIONS.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/CALCULATIONS.md), **§7.4, Table on line 576**:
  To avoid an artificial jump when payload mass crosses `15 kg`, Gordon's `orbit_trade_explorer` linearly interpolates between your 3 workbook anchor points:
  *"Use anchors $(9.5, 9.5 r_E)$, $(20, 20 r_{\rm TB})$, $(49.6, 49.6 r_L)$. Between two anchors use $B = B_0 + (B_1 - B_0)(m_P - P_0)/(P_1 - P_0)$."*
- **[Calculation]** Plugging in Architecture A's nominal payload $m_P = 12.0158\text{ kg}$ (from [7fd05afa425211c1.json](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/cache/runs/7fd05afa425211c1.json)), which lies between Ekpo (`9.5 kg`) and Lunar Trailblazer (`20.0 kg`):
  $$B = 71.01 + (78.5662 - 71.01)\frac{12.0158 - 9.5}{20.0 - 9.5} = 71.01 + 7.5562 \times 0.23960 = 72.8205\text{ kg}$$
  - Effective bus-to-payload ratio: $72.8205 / 12.0158 = \mathbf{6.06\times}$ (`parametric.ratio = 6.0604`).
  - Harness (`5%` of unmargined dry, `R-M1-7`): $(12.0158 + 72.8205) \times 0.05 = \mathbf{4.2418\text{ kg}}$.
  - Structure & Mechanisms share (Ekpo's `22.38 / 71.01 = 31.5167%` of non-harness bus, `CALCULATIONS.md` line 561 & 585): $(72.8205 - 4.2418) \times \frac{22.38}{71.01} = \mathbf{21.61\text{ kg}}$ nominal (`23.78 kg` with `+10%` bus maturity margin).
  - Applying the `-0.214 kg` ADCS delta for the lighter `ST-16RT2` star trackers yields `72.61 kg` nominal bus → `113.14 kg` total dry → `180.16 kg` wet (`180.2 kg`).

#### B. What Is "S15" and Where Did the `26 kg` Nominal Structure (`118 kg` Dry) Come From?

- **[Source]** [simulation.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/01_Payload/simulation_explorer/simulation.md), **Sec. 16 (*"S15: Coarse system budget (revision 5)"*), lines 590–611**:
  - `S15` stands for **Study 15** in Gordon's earlier Phase A revision-5 simulation document — written *before* Structures created `initialMassBudgetEstimation.xlsx`.
  - Verbatim model disclaimer (**line 594**): *"Generic small-spacecraft allocations by subsystem, with 20% margin on the payload and 10% on the bus. These are assumptions, not selected components."*
  - Verbatim **Table 13 (*Bottom-up dry-mass allocation (S15)*, lines 600–611)** for Option A: Payload `20.5 kg`, Propulsion (dry) `15 kg`, ADCS `10 kg`, Power `13 kg`, Data handling `4 kg`, Telecom `6 kg`, Thermal `5 kg`, Harness `6 kg`, **Structure `26 kg`** → **`Dry, with margins: 118 kg`** (`20.5 × 1.20 + 85.0 × 1.10 = 24.6 + 93.5 = 118.1 kg`).
- **[Source]** [CALCULATIONS.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/CALCULATIONS.md), **§7.3, line 557**: *"The S15 branch has no workbook system margin or propellant residual factor."*

#### C. Critical Assessment of Your Thinking (`[Engineering Synthesis]`)

Let's evaluate both parts of your instinct honestly:

1. **Was there a circular math loop? No.**
   The Phase B mass numbers flow strictly **one-way**:
   `External Heritage Papers (05A_)` → **Structures (`initialMassBudgetEstimation.xlsx`)** → **Mission Analysis (`orbit_trade_explorer` linear interpolation)** → **`180.2 kg` wet / `113.1 kg` dry / `21.6 kg` nominal structure**.
   Nothing feeds back in a loop into the heritage anchor points.
2. **Did you catch a real process flaw in `STR-001`? YES — spot on.**
   The `26.0 kg` nominal / `28.6 kg [TBR]` margined cap written into `STR-001` did **not** come from Structures' heritage workbook; it was inherited from Gordon's older Phase A `S15` rough assumption (`simulation.md` line 594), which lacked the 20% ESA system margin and assumed a heavier `20.5 kg` payload.
3. **Should the mass cap (`STR-001`) come from Structures? Partially — here is the standard systems-engineering split:**
   - **Top-down Mass Requirement / Allocation (`STR-001` cap):** Belongs to **Systems Engineering / Mission Analysis** (constrained by the launcher and $\Delta v$ budget). Systems Engineering tells Structures: *"Your subsystem shall not exceed X kg."*
   - **Bottom-up Mass Estimate (CBE — Current Best Estimate):** Belongs to **Structures** — first your parametric estimate (`21.61 kg` nominal / `23.78 kg` +10% margin from `initialMassBudgetEstimation.xlsx`), and later your Concept 2 analytical sizing (`22.97 kg` with 10% margin in Tab 5) and CAD mass budget — to *prove* you stay below the top-down cap.
   - **Practical verdict:** Keeping `28.6 kg [TBR]` in `STR-001` right now is safe *only* because it is a conservative upper cap marked `[TBR]` (giving `+4.8 to +5.6 kg` headroom above our `23.8 kg` / `23.0 kg` estimates). Once the team fills in `[TBD]` in `LETO_LaTeXReport` Ch. 10 Table 10.1 and freezes the Phase B system mass budget, Systems Engineering should replace the legacy `S15` cap in `STR-001` with the official Phase B allocation.

#### D. What Is "Residual Alignment" ($\sigma_{\rm align}$) and Why Is It a Structures Input (`STR-006`)?

- **[Source]** [CALCULATIONS.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/CALCULATIONS.md), **§2, lines 77–82**:
  *"With no selected star tracker, $\sigma_{\rm att} = 48$ µrad by default. Otherwise convert the cross-boresight tracker accuracy from arcseconds and combine it with residual alignment $\sigma_{\rm align} = 20$ µrad by default,"*
  $$\sigma_{\rm att} = \sqrt{(4.8481368\,\sigma_{\rm tracker,arcsec})^2 + \sigma_{\rm align}^2}$$
- **[Source]** [simulation.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/01_Payload/simulation_explorer/simulation.md), **Sec. 9 (`S8`), line 293**:
  *"The angular error combines 0.1-pixel centroiding and 48 µrad of attitude and boresight knowledge in quadrature, multiplied by the slant range and stretched by 1/cos(emission) along the view."*
- **[Engineering Synthesis]** **Simple physical explanation:**
  - To pinpoint a lunar impact flash inside the `0.6–1.3 km` search box (`MR-002` / `SYS-003`), LETO must know the exact direction its event cameras are looking at the moment of the flash.
  - The **ADCS Star Trackers** (`2× ST-16RT2`, `5.0 arcsec = 24.2 µrad` 1σ) look at background stars to determine the spacecraft's orientation. The **Payload Cameras** are bolted to the spacecraft structure some distance away (`~0.35 m`) and look at the Moon.
  - Any **permanent, fixed** angle difference from manufacturing or bolting is measured during ground testing and in-orbit star calibration and **subtracted out in software**.
  - **"Residual alignment" ($\sigma_{\rm align}$)** is the tiny **uncalibrated angle error left over** after calibration — caused mainly when sunlight heats one side of the satellite and eclipse cools it, making the spacecraft structure **expand, contract, or slightly warp (thermo-elastic distortion)** and twisting the camera slightly relative to the star tracker.
  - **Why it is a Structures input (`STR-006`):** Because the **Structure** physically holds both the star trackers and the cameras together, keeping that uncalibrated structural twist `≤ 20 µrad` (`0.02 mrad ≈ 0.00115°`, which projects to `~54 m` on the lunar surface from `2,700 km` altitude) directly drives our optical bench, material CTE, and mounting-architecture choices!

---

### 5. Excel Alignment Consistency Audit (`20 µrad / 0.02 mrad`)

I scanned **every active sheet and cell** across all 5 Excel workbooks in `05_Structure` and `10_LaunchAndDeployment`. **Good news: no Excel edits are needed — every active Excel file ALREADY matches `CALCULATIONS.md` (`20 µrad / 0.02 mrad`)!**

| Workbook | Sheet & Cell(s) Audited | Current Value in Excel | Status vs. `CALCULATIONS.md` (`20 µrad`) |
| :--- | :--- | :--- | :--- |
| [subSystemRequirementsStructures.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/subSystemRequirementsStructures.xlsx) | `02_STR_Subsystem_Requirements`, Cells `C7` & `H7` (`STR-006`) | `<= 0.02 mrad (20 µrad, 1σ) [TBR]` | **Already synced** |
| [DRAFT_pbsStructures.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/DRAFT_pbsStructures.xlsx) | `02_Structure_PBS_Detail`, Cell `J6` | `<= 0.02 mrad (20 µrad, 1σ) [TBR]` | **Already synced** |
| [morphologicalMatrixStructures.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/morphologicalMatrixStructures.xlsx) | `01_Deliverable_Functions` (`D14`), `03_Morphological_Matrix` (`B8`), `04_Integrated_Concepts` (`F19`, `C22`), `05_Quantitative_TradeOff` (`C79`, `I79`, `B93`) | `<= 20.0 urad (0.02 mrad, 1σ) [TBR]` | **Already synced** |
| [initialMassBudgetEstimation.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/initialMassBudgetEstimation.xlsx) | All sheets | No alignment requirement printed | N/A |
| [launcherStructuralTradeOff.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/10_LaunchAndDeployment/10B_LADAnalysis/launcherStructuralTradeOff.xlsx) | All sheets | No alignment requirement printed | N/A |

*(Zero active Excel cells contain `40 µrad` or `0.04 mrad` — only Backup Slide 26 of `LETO_MidTermPitch.pdf` still printed `40 µrad`, which we are ignoring as requested.)*

---

### 6. Why Does `STR-007` Say `"mm aluminum-equivalent"` Before Any Material Trade-Off?

Your critical thinking here is very sharp — subsystem requirements **must** remain solution-neutral and must not pre-select a material before the Morphological Matrix. **That is actually why `STR-007` says `"aluminum-equivalent"` rather than `"aluminum"`!**

- **[Source]** [ECSS-E-ST-10-12C.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/05AA_ECSS_Handbooks/ECSS-E-ST-10-12C.pdf) (*Space engineering — Methods for the calculation of radiation received and its effects, and a policy for design margins*):
  - **Clause 6.2.2.1 a.1 (pp. 49–50)**: *"Assume that the influence of material type is negligible, and the different materials can be approximated to the equivalent mass of a single material type (such as aluminium) by a proportional change in density."*
  - **Table 6-2 (p. 49)**: All four standard ECSS dose-depth geometries (*Finite slab*, *Semi-infinite slab*, *Solid spherical*, *Spherical shell*) are normalized in aluminum (`Al`).
  - **Clause 6.3.2.3 a.3 (p. 55)**: *"Approximate the walls of the satellite to those of an aluminium box providing the equivalent areal mass."*
- **[Engineering Synthesis]** **Simple explanation:**
  - `"mm aluminum-equivalent"` (`mm Al-eq`) is **NOT a material choice** — it is the **standard ECSS unit of radiation shielding depth** (`1 mm Al-eq = 0.27 g/cm²` of areal mass), just as `"horsepower"` is a unit of power even though no horse is inside a car.
  - Because `STR-007` is written in `mm Al-eq`, it stays **100% material-neutral** at the requirements stage. Later, in the Morphological Matrix (`AD-04` / `AD-08`) and Tab 5 Row 80, *any* candidate material—aluminum, carbon-fiber composite (CFRP), titanium, or tantalum spot-shielding—is converted into `mm Al-eq` using its density ratio:
    $$t_{\rm Al,eq} = t_{\rm mat} \cdot \frac{\rho_{\rm mat}}{\rho_{\rm Al}}$$
    For example, `1.0 mm` of CFRP (`1,600 kg/m³`) gives `1.0 × 1600 / 2700 = 0.59 mm Al-eq`, so a composite bus can still satisfy `STR-007` by adding thicker walls or local vault shielding.

---

### 7. For `STR-008`, Do We Calculate Accidental Break-Up Probability (`< 10⁻³`) Later? Where, How, and From What Source?

#### A. What ESA's Standard Specifies (and Where the Formula Comes From)

- **[Source]** [ESSB-ST-U-007_Issue_1_Revision_1_23_October_2025.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_SystemRequirementsReport/AA_ResourcesForSRR/ESSB-ST-U-007_Issue_1_Revision_1_23_October_2025.pdf):
  - **Sec. 5.7.1 c (p. 50)**: *"The accidental break-up probability of a spacecraft or launch vehicle orbital stage in Lunar orbit shall be less than 10⁻³ until its end of life."*
  - **Sec. 5.7.1 d (p. 51)**: *"The determination of accidental break-up probability of a spacecraft or launch vehicle orbital stage in Lunar orbit shall quantitatively model all known failure modes for the release of stored energy, capable of causing an accidental break-up, and those from external sources. NOTE: Failure modes from external sources include failures due to impacts with space debris and meteoroids."*
  - **Annex A (p. 59), Annex B (pp. 65–66), and Bibliography (p. 80):** `ESSB-ST-U-007` does **not** print one closed-form equation inside the standard itself. Instead, it refers to ESA's companion verification handbook **`ESSB-HB-U-002 Issue 3`** (*Space Debris Mitigation Compliance Verification Guidelines*), splitting the calculation into two halves:
    1. **Internal stored-energy failures** (propellant tank rupture, battery thermal runaway, reaction-wheel burst): quantitative reliability / Failure Modes and Effects Analysis (FMEA) per **`ECSS-Q-ST-30`** and `ESSB-HB-U-002` Annex C/E.
    2. **External micrometeoroid/debris impact break-up**: ballistic-limit wall penetration + statistical Poisson impact probability $P_{\rm breakup} = 1 - \exp(-F \cdot A_{\rm crit} \cdot T)$ (where $F$ is penetrating particle flux, $A_{\rm crit}$ is the vulnerable area of stored-energy components like tanks/batteries, and $T$ is mission lifetime) using **`ECSS-E-ST-10-04`** (ESA MASTER flux model) and **ESA DRAMA / MIDAS** (`MIT-COL-MAN-00309-OPS-SD`, Bibliography p. 80).
- **Repository Gap Check:** `ESSB-HB-U-002 Issue 3`, `ECSS-E-ST-10-04`, and `ECSS-Q-ST-30` are **not** currently in the LETO repository (`AA_ResourcesForSRR/` contains only `ESSB-ST-U-007`).

#### B. Do We Calculate Break-Up Probability in Our Course Report (and Whose Job Is It)?

- **[Source]** [Space Mission Design - Report Guide WS26_27.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_ReportGuidelines/Space%20Mission%20Design%20-%20Report%20Guide%20WS26_27.pdf), **p. 8**:
  - **Structure required scope (p. 8):** *"Material choice, CAD of the entire spacecraft (including subsystems and their names), static and modal simulation, interfaces, mass budget."*
  - **Mission Analysis required scope (p. 8):** *"For all Earth-orbiting missions, show compliance with the ESA Space Debris Mitigation Requirements (ESSB-ST-U-007), including the disposal strategy, the propellant reserved for disposal, the post-mission orbital lifetime and the collision avoidance capability."*
- **[Source]** [05_system_requirements.tex](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_LaTeXReport/chapters/05_system_requirements.tex), **Table 5.2, lines 66–67**:
  - *"Consolidated regulatory compliance requirement in Table~\ref{tab:srr-system-requirements}; allocated to Systems Engineering (registration), Mission Analysis/Propulsion (EOL disposal), and Telecom (spectrum/EMC)."*
  - *"R: Registration filing, SDMP/SDMR & spectrum allocation; A: EOL disposal & break-up analysis; T: RF emission & EMC testing."*
- **[Engineering Synthesis]** **Practical answer for Structures:**
  - **No — Structures does NOT run a full probabilistic ESA DRAMA/MIDAS break-up calculation in Phase B.**
  - Under the team's `SYS-009` allocation, **Mission Analysis / Propulsion** owns EOL disposal and any quantitative break-up analysis (`A`), while **Structures (`STR-008`)** verifies compliance by **Review of Design (`R`)** and structural integrity (`A`): zero-debris clamp-band / hold-down mechanisms, captive fasteners, positive Margins of Safety on tank supports, and handing off the spacecraft outer surface area and wall thickness from our CAD model if a formal Phase C/D break-up assessment is later performed.

---

### 8. Clickable Verbatim Q&A Study Log Created

I created [LETO_Structures_QA_Log.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/LETO_Structures_QA_Log.md) strictly inside `02_SubSystems/05_Structure/`.

- **What it contains:** Every user question **verbatim** and every assistant answer **verbatim**, starting from your first Mid-Term Pitch question (*Turn 1*, whose answer begins with *"1. Why did we use Heritage Missions as inputs to Structures?"*), followed by *Turn 2* (the full primary-source audit & `STR-001`–`STR-009` derivation), and *Turn 3* (this exact prompt and complete answer).
- **Clickable sources:** All `file:///` links are preserved and clickable in VS Code / Markdown preview so clicking any cited paper, PDF, Excel workbook, or analysis file opens it directly.
- **Ongoing rule:** Recorded in Section 4 of [AGENTS_Structures.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/AGENTS_Structures.md) so every future Structures Q&A turn gets appended verbatim automatically.

---

## Turn 4 — Nominal Dry Bus Derivation (Ekpo 2019), Newly Uploaded ECSS Handbooks / `STR-008` Assurance, & Morphological Matrix Tool Walkthrough

### User Question (Verbatim)

```text
1. I get that the nominal payload can be calculated by the payload sub system. But where do the value you show for nominal dry bus come from: "Structure (21.61) + EPS (15.86) + Propulsion dry (10.88) + ADCS (7.54) + TT&C (5.05) + OBDH (5.05) + Thermal (2.58) + Harness (4.24) − ST-16RT2 tracker delta (0.214)". Is this from the initial mass budget estimation we did?
2. I have uploaded ESSB-HB-U-002 Issue 3, ECSS-E-ST-10-04, and ECSS-Q-ST-30 into the "05AA_ECSS_Handbooks" folder. If we do not calculate it, then why is it a sub system requirement? Or how do we assure this? Because the system requirements are used to create deliverable functions and then those are used to find 3 relevant architecture concept alternatives and compare them with each other right? Or did I misunderstand something?

When answered, please also move on to the tool: Morphological Matrix.

Please update the LETO_Structure_QA_Log.md
```

### Assistant Answer (Verbatim)

### 1. Where Did the Nominal Dry Bus Breakdown (`72.61 kg`) Come From?

**Short answer:** **Yes — those numbers come directly from your `initialMassBudgetEstimation.xlsx` method**, executed inside Mission Analysis's `orbit_trade_explorer` for Architecture A's `12.02 kg` nominal payload, plus one `−0.214 kg` star-tracker mass swap!

Here is the exact 4-step trace so you can defend every single decimal place:

#### Step 1 — Heritage Subsystem Split (Ekpo, 2019 → Your Workbook Sheet 2)
- **[Source]** [Parametric_System_Engineering_Analysis_of_Capability-Based_Small_Satellite_Missions.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/Parametric_System_Engineering_Analysis_of_Capability-Based_Small_Satellite_Missions.pdf) (S. C. Ekpo, *IEEE Systems Journal*, Vol. 13, No. 3, Sept. 2019, **Table VII: *"HAM MASS BUDGET ANALYSIS FOR A PLANETARY MISSION"*, PDF p. 7 / journal p. 3552**):
  Prints the planetary small-satellite nominal mass split: Structure `22.38 kg`, Electrical power `16.42 kg`, Propulsion `11.27 kg`, Attitude control `7.81 kg`, Communications `5.23 kg`, Command and data handling `5.23 kg`, Thermal control `2.67 kg` (Bus subtotal = **`71.01 kg`**) + Payload `9.50 kg` = `80.51 kg` total.
- **[Source]** [initialMassBudgetEstimation.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/initialMassBudgetEstimation.xlsx), **Sheet 2 (`02_Source_Numbers_&_Margins`), Table 1 (Rows 1–11)**:
  Your workbook imports those exact 7 Ekpo bus numbers into Column B (`B2:B8`, summing to `71.01 kg` in `B9`) and computes each subsystem's **Normalized Bus Share** in Column D (`=B2/$B$9`, e.g., Structure = `22.38 / 71.01 = 31.517%`).

#### Step 2 — Interpolated Base Bus Mass ($B = 72.8205\text{ kg}$)
- **[Source]** [initialMassBudgetEstimation.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/initialMassBudgetEstimation.xlsx), **Sheet 2, Table 2 (Rows 13–16)** and [CALCULATIONS.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/CALCULATIONS.md), **§7.4, Table on line 576**:
  *"Use anchors $(9.5, 9.5 r_E)$, $(20, 20 r_{\rm TB})$, $(49.6, 49.6 r_L)$. Between two anchors use $B = B_0 + (B_1 - B_0)(m_P - P_0)/(P_1 - P_0)$."*
- **[Calculation]** Using Architecture A's nominal payload $m_P = 12.0158\text{ kg}$ (between Ekpo `9.5 kg` and Lunar Trailblazer `20.0 kg`):
  $$B = 71.01 + (78.5662 - 71.01)\frac{12.0158 - 9.5}{20.0 - 9.5} = \mathbf{72.8205\text{ kg}}$$

#### Step 3 — Subtract `5%` Wiring Harness (`R-M1-7`) & Split the Remaining Bus by Ekpo's Fractions
- **[Source]** [ESA-SREPA2011097-Margin_philosophy_for_science_assessment_studies.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/ESA-SREPA2011097-Margin_philosophy_for_science_assessment_studies.pdf), **Rule `R-M1-7` (p. 5)**: *"Harness mass shall be considered to be at least 5 % of nominal dry mass."*
- **[Source]** [CALCULATIONS.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/CALCULATIONS.md), **§7.4 (lines 584–586)**:
  $$m_{\rm harness} = (m_P + B)\,f_h, \qquad m_j = (B - m_{\rm harness})\,\frac{w_j}{\sum_\ell w_\ell}$$
- **[Calculation]** (matching [7fd05afa425211c1.json](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/cache/runs/7fd05afa425211c1.json) `parametric.subsystems_kg` to the last decimal):
  - Harness: $m_{\rm harness} = (12.0158 + 72.8205) \times 0.05 = \mathbf{4.2418\text{ kg}}$
  - Remaining non-harness bus: $B - m_{\rm harness} = 72.8205 - 4.2418 = \mathbf{68.5787\text{ kg}}$

| Bus Subsystem | Ekpo Table VII (PDF p. 7) | Normalized Share (`Sheet 2 Col D`) | Calculation (`68.5787 × Share`) | LETO Arch A Value (`7fd05afa...json`) |
| :--- | ---: | ---: | :--- | ---: |
| **Structure & Mechanisms** | `22.38 kg` | `31.517%` | `68.5787 × 22.38 / 71.01` | **`21.61 kg`** |
| **Electrical Power (EPS)** | `16.42 kg` | `23.124%` | `68.5787 × 16.42 / 71.01` | **`15.86 kg`** |
| **Propulsion (dry hardware)** | `11.27 kg` | `15.871%` | `68.5787 × 11.27 / 71.01` | **`10.88 kg`** |
| **Attitude Control (ADCS)** | `7.81 kg` | `10.998%` | `68.5787 × 7.81 / 71.01` | **`7.54 kg`** |
| **Communications (TT&C)** | `5.23 kg` | `7.365%` | `68.5787 × 5.23 / 71.01` | **`5.05 kg`** |
| **On-Board Data Handling (OBDH)** | `5.23 kg` | `7.365%` | `68.5787 × 5.23 / 71.01` | **`5.05 kg`** |
| **Thermal Control (TCS)** | `2.67 kg` | `3.760%` | `68.5787 × 2.67 / 71.01` | **`2.58 kg`** |
| **Subtotal (7 Subsystems)** | `71.01 kg` | `100.000%` | Sum of rows above | **`68.58 kg`** |
| **+ Wiring Harness (`R-M1-7`)** | — | `5% of (m_P + B)` | `(12.0158 + 72.8205) × 0.05` | **`+4.24 kg`** |
| **Base Bus ($B$)** | — | — | `68.5787 + 4.2418` | **`72.82 kg`** |

#### Step 4 — Where the `−0.214 kg` ST-16RT2 Star Tracker Delta Comes From
- **[Source]** [CALCULATIONS.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/CALCULATIONS.md), **§2 Table (lines 94–99)** & **§7.2 (lines 527–533)**:
  *"If a tracker is selected, compare two units against the reference catalog unit (default NST), $\Delta m_{\rm ADCS} = 2(m_{\rm sel} - m_{\rm ref})$."*
  - `ST-16RT2` = `0.243 kg/unit`, `0.5 W/unit` (line 97)
  - Reference `NST` = `0.35 kg/unit`, `1.5 W/unit` (line 99)
- **[Calculation]**
  $$\Delta m_{\rm ADCS} = 2 \times (0.243 - 0.35) = \mathbf{-0.214\text{ kg}}$$
  *(And for power: `+2` extra event heads above the 6-head reference add `+2.0 W`, while `2× ST-16RT2` save `2 × (0.5 − 1.5) = −2.0 W`, so $\Delta P = 0.0\text{ W}$ and $\Delta m_{\rm power} = 0.0\text{ kg}$.)*
- **Final Nominal Dry Bus:** $72.8205 - 0.2140 = \mathbf{72.61\text{ kg}}$ (`bus_nominal_kg = 72.6065 kg`).

> **[Engineering Synthesis] Note on Sheet 3 of your Excel workbook:** [initialMassBudgetEstimation.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/initialMassBudgetEstimation.xlsx) **Sheet 3 (`03_LETO_Mass_Calculator`, Row 2)** still has the earlier example input `20 kg` typed in (giving `78.57 kg` nominal bus / `23.21 kg` nominal structure in Case A). Gordon's optimizer implements **your exact workbook formulas**, just fed with Architecture A's updated `12.02 kg` payload, linear interpolation, and the `−0.214 kg` star-tracker adjustment!

---

### 2. Your 3 Newly Uploaded Handbooks & Why `STR-008` Is Still a Valid Structures Requirement

#### A. Audit of the 3 Newly Uploaded Files in `05AA_ECSS_Handbooks/` (Exact Break-Up Formulas Now in Our Repo!)

1. **[Source]** [ESSB-HB-U-002.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/05AA_ECSS_Handbooks/ESSB-HB-U-002.pdf) (*ESA Space Debris Mitigation Compliance Verification Guidelines*, `Issue 3 Rev. 0`, `27 June 2025`):
   - **Lunar break-up compliance — Sec. 4.7.3 & 4.7.4 (p. 105):**
     *"The requirement aims at determining the accidental break-up probability quantitatively by considering all known failure modes for the release of stored energy, including those from external sources such as impacts with space debris and meteoroids."*
     It points to **two verification halves**:
     - **Half 1 — Internal stored energy (Sec. 4.3.2, pp. 28–29):**
       1. *"FMECA, in accordance with ECSS-Q-ST-30-02 [RD011], to identify all components storing energy which can lead to an accidental break-up scenario and assess their failure modes and likelihood"* (e.g., pressure vessels, batteries, tanks).
       2. *"Fault-Tree Analysis (FTA), when the likelihood of a combination of failures is not negligible, to compute the accidental break-up probability... using one of the methods from ECSS-Q-ST-30 [RD013]."*
     - **Half 2 — External micrometeoroid / orbital debris (MMOD) impact (Annex C, pp. 131–138):**
       - Collision cross-section (**Annex C.2.2, Eq. `[C-1]`, p. 132**): $A_{\rm Coll} = \frac{\pi}{4}(D_t + D_p)^2$ (where $D_t$ is spacecraft maximum extent and $D_p$ is particle diameter; catastrophic threshold `> 1 cm` per **Annex C.2.3.1, p. 132**).
       - Component perforation vulnerability (**Annex C.2.4.2, pp. 133–134**): Ballistic Limit Equations (BLE) on vulnerable stored-energy components via ESA `DRAMA/MIDAS` or `ESABASE2/Debris`.
       - Cumulative collision probability over mission steps (**Annex C.3, Eqs. `[C-4]` & `[C-5]`, p. 136**):
         $$P_{\rm coll}(\Delta t) = 1 - (1 - \mathrm{ACP})^{\Delta t / \mathrm{yr}}, \qquad P_{\rm cumulative}(t_{\rm total}) = 1 - \prod_{i=1}^{n}\left(1 - P_i(\Delta t_i)\right)$$

2. **[Source]** [ECSS-E-ST-10-04C.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/05AA_ECSS_Handbooks/ECSS-E-ST-10-04C.pdf) (*Space engineering — Space environment*, `Second issue`, `15 November 2008`):
   - **Lunar applicability — Clause 10.2.2.1 NOTE 1 & 10.2.4 (pp. 70–72):** Notes that Earth space debris *"does not need to be considered"* above `36,786.0 km`, while the interplanetary meteoroid model applies directly to *"the moon distance"* (replacing Earth gravity/shielding with Moon parameters per **Clause 10.2.4.4b, p. 72**).
   - **Poisson impact probability — Clause 10.2.5 Eqs. `(10-2)`–`(10-3)` (pp. 72–73) & Annex J.3.1 Eqs. `(J-2)`–`(J-3)` (p. 175):**
     $$N = F \cdot A \cdot T \quad (10\text{-}2), \qquad P_0 = e^{-N} \quad (\text{J-}2), \qquad Q = 1 - P_0 = 1 - e^{-N} \quad (\text{J-}3)$$
     where $F$ is flux of penetrating meteoroids, $A$ is exposed vulnerable area, $T$ is mission time, $P_0$ is probability of zero hits, and $Q$ is probability of at least one hit.

3. **[Source & Honest Catch!]** [ECSS-Q-ST-30-11C.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/05AA_ECSS_Handbooks/ECSS-Q-ST-30-11C.pdf) (*Space product assurance — Derating - EEE components*, `Rev. 2`, `23 June 2021`):
   - **Scope (Clause 1, p. 10):** Covers electrical/thermal **derating of EEE electronic components** — *not* the parent dependability/FTA standard **`ECSS-Q-ST-30C`** or FMECA standard **`ECSS-Q-ST-30-02C`** cited by `ESSB-HB-U-002` Sec. 4.3.2! Good catch to note right now so you don't cite `-30-11C` as an FMECA/FTA standard in your report or defense.

#### B. Did You Misunderstand Something? Why Is `STR-008` a Structures Requirement & How Do We Assure It?

**[Engineering Synthesis]** **No — you did NOT misunderstand at all!** Your understanding of the design chain (`System Requirements` → `Subsystem Requirements` → `Deliverable Functions` → `Morphological Matrix` → `3 Concepts` → `Trade-Off`) is **100% right**.

Here is why `STR-008` **must** remain a Structures subsystem requirement even though Structures does not run a full DRAMA/FMECA simulation in Phase B:

1. **Read the exact wording of `STR-008`** ([Source]: [subSystemRequirementsStructures.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/subSystemRequirementsStructures.xlsx), **Sheet 2, Row 9, Cell `C9`**):
   *"The spacecraft structure and separation/deployment mechanisms shall release zero operational debris during launch separation, appendage deployment, and mission operations, and shall prevent structural fragmentation under nominal and end-of-life disposal loads (supporting accidental break-up probability < 10⁻³)."*
   - Notice the phrase ***"supporting accidental break-up probability < 10⁻³"***! No single subsystem can prove `< 10⁻³` alone: Propulsion controls tank burst/passivation, Power controls battery runaway, Mission Analysis controls disposal, and **Structures** controls the **mechanical failure modes** (zero-debris separation rings, captive fasteners, hold-down mechanisms, and intact load-carrying containment walls).
2. **Not every requirement is verified by a probabilistic calculation — ECSS explicitly allows Review of Design (`R`) + deterministic Analysis (`A`):**
   - Look at `STR-008` **Cell `F9`**: *"R: Mechanism & fastener retention review (SDMP/SDMR); A: Structural break-up & containment check."*
   - We assure `STR-008` by **designing out debris & fragmentation modes**, and verifying positive Margins of Safety (`STR-004` static/buckling analysis + Phase B FEM) so no wall, bracket, or tank mount fails under launch or EOL loads!
3. **`STR-008` DOES directly feed your Deliverable Functions, Screening, and 3-Concept Trade-Off:**
   - **Tab 1 (`01_Deliverable_Functions`, Row 18):** `STR-008` generates **`F6`** (*"Prevent operational debris release... and maintain structural containment..."*) and constrains **`F1.2`** (clean separation) and **`F3.4`** (appendage deployment).
   - **Tab 4 (`04_Integrated_Concepts`, Rows 5 & 8):** `STR-008` **screens out** `AD-06 Alt 5` (motorized rotating solar wings, citing `>10%` small-sat mechanism failure rate in `SOA_NASA.pdf` p. 181) and locks **`AD-01`** to a captive circular separation ring (zero debris release).
   - **Tab 5 (`05_Quantitative_TradeOff`, Block 3, Row 87 — `F6 (STR-008)`):** `STR-008` is evaluated across all 3 concepts as a **qualitative engineering criterion** (explicitly permitted by [Space Mission Design - Report Guide WS26_27.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_ReportGuidelines/Space%20Mission%20Design%20-%20Report%20Guide%20WS26_27.pdf), **printed Page 4 / PDF p. 5**: *"use qualitative criteria... only where a quantity cannot reasonably be estimated, and state this explicitly"*), distinguishing Concept 2's monolithic ductile aluminum enclosure (fewest fasteners, zero honeycomb delamination) from Concept 1 (Al-honeycomb) and Concept 3 (multi-part brittle CFRP stack).
   - And if a professor asks *"How WOULD you calculate `< 10⁻³` quantitatively if required?"*, you can now point straight to `ESSB-HB-U-002` Sec. 4.7.3–4.7.4 / 4.3.2 / Annex C + `ECSS-E-ST-10-04C` Eq. `(10-2)`–`(J-3)`!

---

### 3. Next Step — Tool Walkthrough: Morphological Matrix (`morphologicalMatrixStructures.xlsx`)

Now let's walk through **Tools: Morphological Matrix** on your Slide 15 with the exact same primary-source traceability we used for Deliverable 1 (`STR-001`–`STR-009`).

#### A. What Is a Morphological Matrix & Where Does the Method Come From?

- **[Source]** [Mission Design Process Part 1.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/01_ExternalResources/AA_Lectures/Mission%20Design%20Process%20Part%201.pdf) (Prof. Alessandro Golkar, WS 26/27):
  - **Slide 19 (*"Architecture is the embodiment of concept"*):** *"Architecture can be defined as a set of **architectural decisions** (on functions, forms, and relationships)."*
  - **Slide 21 (*"Step 1) Identify System Form and Function"*):** *"Function is: What the system does (in a solution-neutral statement form)."*
  - **Slide 23 (*"Step 3) Define Architectural Decisions"*):** Defines the **Morphological Matrix** as *"A Tool to Define Architecture of an Engineering System"* with three core columns: **`Delivered functions` | `Architectural Decisions` | `Alternatives`**.
  - **Slides 24–25:** Selecting one compatible alternative per row creates an **`Integrated Concept`** (Slide 24); comparing competing alternatives constitutes a **`Trade Study`** (Slide 25).
  - **Slide 63 (*"Solution Neutral Expression of Function"*):** *"Functions should (initially) be expressed as solution neutral statements, having no solution of specific function or form either explicit or implicit in the statement."*
  - **Slide 73 (*"Concept and Parameter Selection"*):** *"Products based on the same concept are continuously connected. Products based on different concepts are disjoint."*
  - **Slide 81 (*"Occam's Razor"*):** *"Do not include plurality if it is not necessary. In systems architecture terms: Good concepts are simple, lean, elegant."*
- **[Source]** [Space Mission Design - Report Guide WS26_27.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_ReportGuidelines/Space%20Mission%20Design%20-%20Report%20Guide%20WS26_27.pdf), **printed Page 4 (PDF p. 5), *"Trade-off Analysis"***:
  *"A trade-off is a documented comparison of alternative solutions against criteria derived from the requirements, leading to a justified selection... Each trade-off shall: compare at least two realistic alternatives that could meet the requirements; use evaluation criteria derived from the mission requirements and design drivers, each with a unit... give numerical values for every alternative and criterion, obtained from calculations, simulations, datasheets or cited references; use qualitative criteria such as Technology Readiness Level (TRL) or heritage only where a quantity cannot reasonably be estimated, and state this explicitly... state the selected option and how it is carried into the baseline."*

#### B. Exact Inputs Into the Morphological Matrix (Matching Your Slide 15 Flowchart Arrows)

Look at your [LETO_MidTermPitch.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_MidTermPitch/LETO_MidTermPitch.pdf), **Slide 15 (*"Subsystem: Structures"*)** — three arrows enter the `Tools: Morphological Matrix` box:

| Input Arrow on Slide 15 | Exact Repository Sources Used | Where It Enters `morphologicalMatrixStructures.xlsx` |
| :--- | :--- | :--- |
| **1. `Del. Subsystem Requirements`** (`STR-001`–`STR-009`) | [subSystemRequirementsStructures.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/subSystemRequirementsStructures.xlsx) (Sheet 2) | **Tab 1 (`01_Deliverable_Functions`)**: Converts the 9 `STR` statements into solution-neutral functions (`F0` intent + `F1`–`F6`, Rows 2–18). |
| **2. `Input: Heritage Missions`** (`Lunar Trailblazer`, `LADEE`, `SMART-1`) + SOA / Composites literature | `05A_StructuresResourcesDataLiterature/`: [Ehlmann et al., 2022](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/NASAs_Lunar_Trailblazer_Mission_A_Pioneering_Small_Satellite_for_Lunar_Water_and_Lunar_Geology.pdf), [Hine et al., 2010](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/The%20Lunar%20Atmosphere%20and%20Dust%20Environment%20Explorer.pdf), [Racca et al., 2002](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/SMART%201%20mission%20description%20and%20development%20status.pdf), [SOA_NASA.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/SOA_NASA.pdf), [Esha & Hausmann, 2023](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/Material_Characterization_Required_for_Designing_S.pdf) | **Tab 2 (`02_Heritage_ProjDevMissions`, Rows 1–7)** maps how each heritage mission solved `F1`–`F5`, what worked, and what failed → populates flight-proven rows **`AD-01`–`AD-08`** in **Tab 3 (`03_Morphological_Matrix`)**. |
| **3. `Input: Other Subsystems`** (`Launcher`, `Payload`, `ADCS`, `Propulsion`, `Power`, `Thermal`) | [launcherStructuralTradeOff.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/10_LaunchAndDeployment/10B_LADAnalysis/launcherStructuralTradeOff.xlsx), [CALCULATIONS.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/CALCULATIONS.md), [thermalModelDefinition.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/02_Thermal/thermalModelDefinition.md), Power trade study | **Tab 4 (`04_Integrated_Concepts`)** pre-screens impossible options and freezes open external interfaces (`AD-01`, `AD-06`) as control variables; **Tab 5 (`05_Quantitative_TradeOff`, Block 1)** loads exact numeric limits (`180.2 kg`, `9 g / 4.5 g`, `60 / 30 Hz`, `0.50–0.65 m²` radiator, `11.35 K`, `20 µrad`, `3.0 mm Al-eq`). |

#### C. Step-by-Step Pipeline Across All 5 Tabs of [morphologicalMatrixStructures.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/morphologicalMatrixStructures.xlsx)

| Tab | Sheet Name | What It Does | Key Numbers / Outputs |
| :--- | :--- | :--- | :--- |
| **Tab 1** | `01_Deliverable_Functions` | Translates `STR-001`–`STR-009` into **solution-neutral functions** (`Mission Design Process Part 1`, Slide 63) so no hardware shape or material is pre-chosen. | **`F0`** (Top-level intent, `STR-001`–`009`) + 6 Level-1 functions: **`F1`** Launcher interface/separation (`STR-003, 008`), **`F2`** Load carrying & stiffness (`STR-004, 009`), **`F3`** Accommodation of tanks/bus/FOV/arrays (`STR-002, 005, 008`), **`F4`** Optical alignment stability (`STR-006`), **`F5`** Radiation attenuation (`STR-007`), **`F6`** Zero debris & containment (`STR-008`). |
| **Tab 2** | `02_Heritage_ProjDevMissions` | Benchmarks **3 lunar flight missions** (`SMART-1`, `LADEE`, `Lunar Trailblazer`) + **3 authoritative references** (`NASA SmallSat SOA 2025`, `Esha & Hausmann 2023`, `Ariane 6 MLS & SpaceX Rideshare Guides`) against `F1`–`F5`. | Captures real lessons learned (e.g., `Lunar Trailblazer` p. 9 warning against 2-bus modular mass overrun; `LADEE` p. 8 composite outgassing; `Esha & Hausmann` p. 10 honeycomb moisture entrapment; `SOA_NASA.pdf` p. 181 `>10%` smallsat mechanism failures). |
| **Tab 3** | `03_Morphological_Matrix` | Lists **8 Architectural Decisions (`AD-01`–`AD-08`)** — each tied to a function and `STR` — with **4 or 5 distinct alternatives** per row, every option tagged with its heritage mission, report, or `[General Idea]`. | **Raw combination count `[Calculation]`:** `AD-01` (`4`) × `AD-02` (`4`) × `AD-03` (`5`) × `AD-04` (`5`) × `AD-05` (`5`) × `AD-06` (`5`) × `AD-07` (`5`) × `AD-08` (`5`) = $4^2 \times 5^6 = \mathbf{250{,}000}$ raw combinations! |
| **Tab 4** | `04_Integrated_Concepts` | **Table 1 (Rows 1–8)** filters the `250,000` combinations using functional screening (`Occam's Razor`, Slide 81), grouping continuous sizing variants (`Disjoint concepts`, Slide 73), and locking undecided external interfaces as control variables. **Table 2 (Rows 10–22)** synthesizes **3 genuinely disjoint integrated concepts** (one coherent path per load-path & material family). | **Screened out:** `AD-01 Alt 4` (4-point LEO mounts), `AD-03 Alt 5` (open truss), `AD-06 Alt 5` (motorized solar wings). **Not carried separately:** `AD-02 Alt 4` (curved cylinder), `AD-04 Alt 3` (non-metallic core). **Grouped:** `AD-03 Alt 3+4` (monocoque / semi-monocoque outer box). **Control variables:** `AD-01` (`Ø610 mm` ring `[TBR]`) & `AD-06` (identical solar arrays `[TBD]`). **Result → 3 Disjoint Concepts:** **Concept 1** (Central-Cylinder Al-Honeycomb, SMART-1 family), **Concept 2** (Machined-Al Outer Box + Isolated CFRP Bench, Trailblazer/SOA family), **Concept 3** (Modular CFRP-Honeycomb Octagon + Cruciform, LADEE family). |
| **Tab 5** | `05_Quantitative_TradeOff` | Compares Concepts 1, 2, and 3 using **Block 1** (editable inputs), **Block 2** (live Excel physics formulas per `F0`–`F5`, zero subjective weights, per `Report Guide` p. 4), and **Block 3** (qualitative criteria per `F3.2/F4/F6/Programmatic`). | **Preliminary winner: Concept 2** — meets `STR-001` (`26.51 kg` vs. `28.6 kg [TBR]`), `STR-004` (`MoS_buck = +0.83`), `STR-009` (`253 Hz` axial / `156 Hz` lat), `STR-005` (`0.53 m²` flat radiator face), **wins `STR-006`** (`7.5 µrad` vs. `20 µrad`; Concept 1 fails at `191.3 µrad`), and **wins `STR-007`** (`1.6 mm Al-eq` inherent shielding vs. `0.8` / `0.59`). *(We can walk through Tab 5's exact equations next if you'd like!)* |

#### D. Mandatory Cross-Check & Clash Audit (`LETO_MidTermPitch.pdf` Slides 15 & 28 vs. Repository)

| Item Checked | `LETO_MidTermPitch.pdf` (Slides 15 & 28) | `morphologicalMatrixStructures.xlsx` (Tabs 1–5) | Verdict / Defense Tip |
| :--- | :--- | :--- | :--- |
| **`AD-01`–`AD-08` Table (Slide 28 vs. Tab 3)** | All 8 rows, `Related STR` tags, and all 38 alternatives match Tab 3 word-for-word. | Identical across Tabs 3 (`Rows 2–9`). | **Synced.** *(Minor slide typo on Slide 28 subtitle: `"Developed Morphological Matrix developed based on..."` — harmless, just good to spot.)* |
| **`"X Combinations of Architectures"` (Slide 15)** | Prints placeholder `"X Combinations of Architectures"`. | Exact combinatoric product = $4 \times 4 \times 5^6 = \mathbf{250{,}000}$ raw combinations (NOT `250`!). | **Important Q&A catch!** Earlier you mentioned `250` — make sure if asked in Q&A, you say **`250,000` raw combinations** ($4 \times 4 \times 5^6$), reduced to **3 disjoint concepts** by functional screening, physical compatibility, and control variables! |
| **Terminology (`"Deliverable Functions"`)** | Slide 15 prints `"Deliverable Functions"`. | Tab 1 is titled `01_Deliverable_Functions`. | **Small lecture note:** Prof. Golkar's `Mission Design Process Part 1.pdf` **Slide 23** uses **`"Delivered functions"`** (or *"externally delivered function"*, Slide 45). Both mean the same thing; knowing Prof. Golkar's exact phrasing helps if he asks. |
| **Trade-Off Status (`"IN-PROGRESS"` on Slide 15 vs. Tab 5 Winner)** | Slide 15 states `"IN-PROGRESS: 3 Architectures being reviewed"`. | Tab 5 already evaluates all 3 concepts quantitatively and provisionally selects **Concept 2** (`[TBR]`). | **Intentional & easy to defend!** Tell the professors: *"We built the full live analytical trade-off in Excel and Concept 2 (machined-aluminum box + isolated CFRP optical bench) currently leads, especially on the 20 µrad alignment requirement — we mark it 'In-Progress' on Slide 15 because Power, Propulsion, and Launcher interface inputs are still being frozen before we lock final CAD."* |

---

### 4. `LETO_Structures_QA_Log.md` Updated

Appended **Turn 4** (your exact verbatim prompt and this complete verbatim answer, with all clickable `file:///` links verified) to [LETO_Structures_QA_Log.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/LETO_Structures_QA_Log.md).

Whenever you are ready, we can move next to either **(a) a slow formula-by-formula check of Tab 5 (`05_Quantitative_TradeOff`)**, **(b) Deliverable 2: Initial Mass Budget Estimation (`initialMassBudgetEstimation.xlsx`)**, or **(c) your Stakeholders slide (Slide 7 & Backup 27)**!

---

## Turn 5 — Break-Up Analysis Scope, ECSS Verification Methods (R/A), Tab 1 Deliverable Functions & Tab 2 Heritage Review

### User Question (Verbatim)

```text
1. Do we really need to calculate the "Cumulative collision probability over mission steps (Annex C.3, Eqs. [C-4] & [C-5], p. 136)", create a Fault-Tree Analysis (FTA), calculate "Collision cross-section (Annex C.2.2, Eq. [C-1], p. 132)", calculate "Component perforation vulnerability (Annex C.2.4.2, pp. 133–134)", the "Poisson impact probability — Clause 10.2.5 Eqs. (10-2)–(10-3) (pp. 72–73) & Annex J.3.1 Eqs. (J-2)–(J-3) (p. 175)", and such given the complexity and time left for this project? Or only certain ones?
2. You said "ECSS explicitly allows Review of Design (R) + deterministic Analysis (A)". Where is this stated exactly in the ECSS? Anything in our ECSS Handbook folder?
3.  For the morphological matrix, we definitely have to look at 04_Integrated_Concepts and 05_Quantitative_TradeOff together again for correctness but slowly. We will do this when we are done discussing the first 3 tabs of the morphological matrix excel.

Let us discuss 01_Deliverable_Functions and 02_Heritage_ProjDevMissions in further detail about what is there so far.

Make sure to update LETO_Structures_QA_Log.md.
```

### Assistant Answer (Verbatim)

### 1. Do We Really Need to Calculate All of Those Break-Up / Collision Items?

**Short answer: No.** None of them is required for the Structures deliverables in the course guide. Only the first two bullets of the table below are things Structures should do now.

- **[Source]** [Space Mission Design - Report Guide WS26_27.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_ReportGuidelines/Space%20Mission%20Design%20-%20Report%20Guide%20WS26_27.pdf), p. 8, Structure: *"Material choice, CAD of the entire spacecraft (including subsystems and their names), static and modal simulation, interfaces, mass budget."* No debris or break-up calculation is listed for Structures.
- **[Source]** Same guide, p. 8, Mission Analysis: *"...show compliance with the ESA Space Debris Mitigation Requirements (ESSB-ST-U-007), including the disposal strategy, the propellant reserved for disposal, the post-mission orbital lifetime and the collision avoidance capability."* The debris compliance topic sits with Mission Analysis.
- **[Source]** [05_system_requirements.tex](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_LaTeXReport/chapters/05_system_requirements.tex), Table 5.2, lines 64–67: SYS-009 is *"allocated to Systems Engineering (registration), Mission Analysis/Propulsion (EOL disposal), and Telecom (spectrum/EMC)"* and lists *"A: EOL disposal & break-up analysis"*.

| Item you listed | Needed from Structures now? | Who owns it / why |
| :--- | :--- | :--- |
| Static + modal analysis, MoS, mass budget, CAD (already `STR-004`, `STR-009`, `STR-001`) | **Yes (required by the guide)** | Structures. |
| Zero-debris design: captive fasteners, separation ring, no loose parts (`STR-008` first half) | **Yes, by design review** | Structures. See Q2 for the exact ECSS wording. |
| FMECA / Fault-Tree Analysis (FTA) | **No** | [ESSB-HB-U-002.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/05AA_ECSS_Handbooks/ESSB-HB-U-002.pdf) Sec. 4.3.2 (p. 29) says FMECA identifies *"all components storing energy"* (tanks, batteries, wheels), and the FTA is done *"when the likelihood of a combination of failures is not negligible"*. The energy sources belong to Propulsion and Power. Structures only supplies its failure modes (tank support, fasteners). |
| Collision cross-section Eq. [C-1], cumulative probability Eqs. [C-4]/[C-5] (Annex C) | **No** | Orbit-dependent tracked-object collision analysis (ESA DRAMA/ARES tools): Mission Analysis. |
| Component perforation vulnerability (Annex C.2.4.2, ballistic limit equations) | **Not now (optional later)** | This is the only item that really uses Structures geometry (wall thickness over tanks). [ECSS-E-ST-32C.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/05AA_ECSS_Handbooks/ECSS-E-ST-32C.pdf) Clause 4.5.14 (p. 32) requires that tanks, batteries and pipes *"shall be protected from micrometeoroid and debris impact"* with a design *"based on a specified probability of survival"*. That is a Phase C-type task. |
| Poisson impact probability `N = F·A·T` (ECSS-E-ST-10-04C Cl. 10.2.5, Annex J.3.1) | **No** | It is only three lines of algebra, but it needs a lunar-orbit flux `F` that I have not verified in our files. A made-up number would be exactly what the professors criticised. |

**[Engineering Synthesis] Recommendation.** In the report, write one scope sentence: *"Quantitative accidental break-up probability (ESSB-ST-U-007 Sec. 5.7.1.c–d) is allocated to Mission Analysis/Propulsion (SYS-009). Structures provides geometry and wall thickness, and verifies zero debris release and containment by design review and structural analysis."*

**Two wording risks in our own workbooks (I have not edited either):**
1. [subSystemRequirementsStructures.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/subSystemRequirementsStructures.xlsx), Sheet 2, `F9` says *"A: Structural break-up & containment check"*. A reader can take this as a probability calculation. Consider *"A: structural strength/containment check (supports, does not demonstrate, break-up probability)"*.
2. [morphologicalMatrixStructures.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/morphologicalMatrixStructures.xlsx), Tab 5, `F87` says Concept 2 *"directly supports zero operational debris release and accidental break-up probability < 10^-3"*. This is a qualitative argument with no calculation behind it. Say "supports" and mark it qualitative.

---

### 2. Where Does ECSS Say Review-of-Design (R) + Analysis (A) Is Allowed?

**Correction to my earlier statement:** I wrote "ECSS explicitly allows Review of Design (R) + deterministic Analysis (A)" as a general rule. That was too broad. A subagent searched every PDF in `05AA_ECSS_Handbooks/` plus `ESSB-ST-U-007`. The real picture is below.

**A. The four verification methods are named in our files, but only listed, not defined**
- **[Source]** [ESSB-ST-U-007_Issue_1_Revision_1_23_October_2025.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_SystemRequirementsReport/AA_ResourcesForSRR/ESSB-ST-U-007_Issue_1_Revision_1_23_October_2025.pdf), Annex A Table A-1 (p. 62) and Annex B Table B-1 (p. 71): *"Verification methods: Test (T), Analysis (A), Review-of-design (ROD), Inspection (I)."*
- **[Source]** [ECSS-HB-32-24Apdf.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/05AA_ECSS_Handbooks/ECSS-HB-32-24Apdf.pdf), Clause 8.9.2 (p. 143): *"Verification is accomplished by one or more of the following verification methods: Test, Analysis including Similarity, Review-of-design, Inspection and in addition, Former Experience."*
- **Gap:** The formal definitions are in **ECSS-E-ST-10-02** (Verification). [ECSS-E-ST-32C.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/05AA_ECSS_Handbooks/ECSS-E-ST-32C.pdf) Clause 4.6.1 (p. 34) only refers to it: *"For general requirements on verification, verification programme and verification methods, see ECSS-E-ST-10-02."* **That standard is not in our folder.** Please upload it if you want a citable definition.

**B. Where R and/or A is explicitly named for debris requirements** ([ESSB-HB-U-002.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/05AA_ECSS_Handbooks/ESSB-HB-U-002.pdf)):

| Clause (page) | Requirement | Verbatim method |
| :--- | :--- | :--- |
| 4.2.1 (p. 26) | 5.2.1.a no debris released in normal operations | *"Review-of-design, or analysis, to ensure not to release any debris from the spacecraft during normal operations into Earth orbit."* |
| 4.7.1 (p. 104) | 5.7.1.a same, in lunar orbit | *"Review-of-design, or analysis, to ensure not to release any debris from the spacecraft during normal operations into Lunar orbit."* |
| 4.7.2 (p. 104) | 5.7.1.b no intentional break-up | *"Review-of-design, to show that the mission plan does not involve any intentional break-up in orbit."* |

The same clause 4.2.1 lists design measures, including *"To design retention mechanisms or containment structures for deployable appendages ... such that they do not release fragments in orbit."* This supports the first half of `STR-008` (zero debris, retention mechanisms).

**C. Where R is NOT enough: the `< 10⁻³` break-up probability itself**
- **[Source]** ESSB-HB-U-002 Clause 4.7.3 (p. 105): *"Analysis, to calculate the accidental break-up..."*.
- **[Source]** ESSB-ST-U-007 Sec. 5.7.1.d (p. 51): the determination *"shall quantitatively model all known failure modes for the release of stored energy..."*.
- So for the probability number, **no ECSS/ESA passage in our folder lets a design review replace the calculation.** What we can honestly claim is that Structures supports it, and Mission Analysis/Propulsion carry the calculation (see Q1).
- **[Source]** The closest supporting text is ESSB-HB-U-002 Annex F.2.2 (p. 171): *"It is normally desirable that the space system design follows best practice design rules, e.g. being compliant with the applicable ECSS standards with respect to tank pressurization ... space debris and meteoroids protection, such as to ensure that the contribution to the break-up probability is negligible."* This supports design-rule compliance as an argument. It is not a formal waiver.

**D. Structures' own verification wording (ECSS-E-ST-32C)**
- Clause 4.6.2.3a (p. 36): *"Static analysis shall be performed to verify that the structural responses ... conform to the structural requirements."*
- Clause 4.6.2.4a (p. 36): *"Modal analysis shall be performed to 1. verify that the structure conforms to the natural frequency requirements..."*
- Clause 4.3.4a (p. 24): *"The stability (i.e. no buckling) of the structure shall be verified for the design loads."*

These support the `S` / `A` verification of `STR-004` and `STR-009`.

---

### 3. Tab 1 `01_Deliverable_Functions` and Tab 2 `02_Heritage_ProjDevMissions`

Both are in [morphologicalMatrixStructures.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/morphologicalMatrixStructures.xlsx). I read every cell. **I did not reopen the heritage PDFs this turn.** The pages quoted from Tab 2 are the workbook's own citations, not re-verified by me.

#### A. Tab 1: what is there

**[Source]** The method comes from [Mission Design Process Part 1.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/01_ExternalResources/AA_Lectures/Mission%20Design%20Process%20Part%201.pdf):
- Slide 21: *"Function is: What the system does (in a solution-neutral statement form)"*.
- Slide 63: *"Functions should (initially) be expressed as solution neutral statements, having no solution of specific function or form either explicit or implicit in the statement"*.

The tab has 17 rows: **F0** (top level), **F1–F6** (Level 1) and 10 Level-2 rows (F1.1, F1.2, F2.1, F2.2, F3.1–F3.4, F4.1, F4.2). The "Level 0/1/2" labels are our own team convention. I found no lecture slide that prescribes them. **[Engineering Synthesis]**

| Function | Plain meaning | STR |
| :--- | :--- | :--- |
| F0 | Support, position and protect everything from launch to end of life | 001–009 |
| F1 (F1.1, F1.2) | Couple to the launcher, then separate cleanly | 003, 008 |
| F2 (F2.1, F2.2) | Carry launch loads (strength); keep natural frequencies high enough (stiffness) | 004, 009 |
| F3 (F3.1–F3.4) | Hold the tank, the bus electronics, external items and solar arrays | 002, 004, 005, 008 |
| F4 (F4.1, F4.2) | Keep cameras and star trackers aligned (≤ 20 µrad [TBR]) | 006 |
| F5 | Attenuate radiation (3.5 yr dose, design margin 2 [TBR]) | 007 |
| F6 | No debris release; keep containment | 008 |

**Coverage check:** all nine STR requirements map to at least one function, so nothing is orphaned. `STR-001` (mass) and `STR-002` (envelope) are constraints rather than functions, so they sit on F0/F3. That is acceptable.

**Issues to discuss, not yet changed:**
1. **Solution words leaking into function text.** Slide 63 says no solution *"either explicit or implicit"*.
   - F3.2 says *"with conductive thermal paths"*, which pre-selects conduction.
   - F3.1 says *"accommodating differential thermal expansion"*, which is a design consideration.
   - F4.1 says *"a shared ... reference"*. An independent decoupled bench is still arguably shared, but the word hints at one answer.
   - F6's operand column lists *"captive fasteners"*, which is a solution.
2. **F6 has no architectural-decision row in Tab 3.** AD-01 to AD-08 map to F1, F3.x, F2, F3.1, F3.4, F4 and F5. F2.2 (stiffness) and F6 (debris) have no row of their own. Stiffness follows from AD-03/AD-04, and F6 is handled as control variables plus a qualitative Block 3 row. Say this explicitly if a professor asks "where is F6 in your matrix?".
3. **Untraced numbers.** F0's *"~159-180 kg"* is a range. I traced 180.2 kg (Slide 15, optimizer JSON), but I have not traced where 159 kg comes from. Please confirm the source or drop it.
4. The lecture says **"Delivered functions"** (Slide 23). The slide deck and the tab say "Deliverable". Same meaning.

#### B. Tab 2: what is there

- **7 rows.** Group A, flight missions: **SMART-1**, **LADEE**, **Lunar Trailblazer**. Group B, references: **NASA SmallSat State-of-the-Art 2025**, **Esha & Hausmann 2023** (composites review), and the **Ariane 6 / SpaceX user guides**.
- **Columns:**
  - Column C is the relevance check.
  - Columns D–J are the questions on F1, F2, F2/F3.2, F3.1, F3.4, F4 and F5.
  - Columns K–L record what worked and what failed.
  - Column M gives the source, section and page.
- The three Group A missions match Slide 15 (*"NASA Lunar Trailblazer, NASA LADEE, ESA Smart-1"*).
- **Strengths:**
  - Every cell is a plain answer with a source column.
  - Weaknesses are recorded, for example the Trailblazer p. 9 lesson on the two-bus mass overrun, LADEE composite outgassing, and honeycomb moisture entrapment (Esha & Hausmann p. 10).
  - SMART-1's non-transferable electric-propulsion wings are flagged as such.

**Traceability clashes between Tab 2 and Tab 3 (and therefore Slide 28):**

| Tab 3 / Slide 28 tag | What Tab 2 itself says | Problem |
| :--- | :--- | :--- |
| AD-03 Alt 3 monocoque box tagged **[Mission: Lunar Trailblazer]** | Tab 2 `E4`: *"Detailed internal load-path framing — cylinder vs. box vs. monocoque — is not reported in this paper."* | The tag claims heritage that the cited paper does not state. Retag it as `[Report: NASA SmallSat SOA]` only, or `[General Idea]`. |
| AD-08 Alt 5 thickened housings tagged **[Mission: SMART-1; Mission: LADEE]** | Tab 2 `J2` and `J3`: *"Not reported structurally."* | The same issue. |
| AD-04 Alt 2 CFRP facesheet / **Al-honeycomb** tagged **[Mission: LADEE]** | Tab 2 `F3` only says *"carbon-composite modular structure"* | The honeycomb core material is not stated in Tab 2. Needs a page check in Hine et al. 2010. |

Also, Trailblazer is rated *"VERY HIGH (Near-Twin)"* but answers only 4 of the 7 structural questions, so the "near-twin" label rests on mass and mission, not on structural detail. NELIOTA and LUMIO are absent, which is consistent with our earlier discussion.

**Suggested next step:** spot-check the 3 flagged tags (and about 5 other cells) against the PDFs. Then you decide whether to fix the tags and the solution-neutral wording. I will not edit the workbook without your go-ahead. After that we can start Tab 3, then Tabs 4 and 5 together as you planned.

---

### 4. `LETO_Structures_QA_Log.md` Updated

Turn 5 (your verbatim prompt and this answer) is appended to [LETO_Structures_QA_Log.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/LETO_Structures_QA_Log.md).

---

## Turn 6 — Workbook Wording & Tab 1 Fixes, `ECSS-E-ST-10-02C`, Phase B Scope, & Tab 2 Category 1 (Flight Missions) PDF Audit

### User Question (Verbatim)

```text
1. Please fix wht wording risks you found in the workbook. Show me exactly what was there before and how you changed it.
2. I have uploaded ECSS-E-ST-10-02C.
3. Please once again also consider the complexity and time limitation of this project.
4. Please fix the functions that are solution orientated in what you explained: "Solution words leaking in. Lecture Slide 63 says functions must have no solution "either explicit or implicit", but:
   F3.2 says "conductive thermal paths".
   F3.1 says "accommodating differential thermal expansion".
   F4.1 says "shared ... reference".
   F6 lists "captive fasteners" as an operand.".
5. Please also fix F6 and F2.2.
6. Please fix also F0.
7. For those fixes in Tab1, please analyze what else in the 05_Structures folder is affected by it and adapt as well as update them correspondingly.
8. I think we need to go through 02_Heritage_ProjDevMissions again. First, analyze its contents and intentions of what should be there. Then, let us go through these categories one by one as you cite from the heritage mission pdf sources.
```

### Assistant Answer (Verbatim)

### 1. Wording Risks Fixed in the Workbooks (Exact Before → After)

Both wording risks flagged in Turn 5 have been surgically fixed and OOXML-validated across [subSystemRequirementsStructures.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/subSystemRequirementsStructures.xlsx) and [morphologicalMatrixStructures.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/morphologicalMatrixStructures.xlsx):

| File & Cell | Exact Text BEFORE | Exact Text AFTER |
| :--- | :--- | :--- |
| [subSystemRequirementsStructures.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/subSystemRequirementsStructures.xlsx) `02_STR_Subsystem_Requirements!F9` (`STR-008` Verification) | *"R: Mechanism & fastener retention review (SDMP/SDMR); A: Structural break-up & containment check"* | *"R: Zero-debris mechanism & fastener retention review (ECSS-E-ST-10-02C Cl. 5.2.2.4; ESSB-HB-U-002 Sec. 4.7.1, SDMP/SDMR); A: Structural strength & containment analysis under launch/EOL loads (supports — does not probabilistically verify — SYS-009 < 10⁻³ break-up probability, allocated to Mission Analysis / Propulsion)."* |
| [morphologicalMatrixStructures.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/morphologicalMatrixStructures.xlsx) `05_Quantitative_TradeOff!C87` (`F6` Goal) | *"Zero debris; break-up prob. < 10^-3"* | *"Zero debris (ROD); structural containment supporting < 10^-3 (qualitative)"* |
| [morphologicalMatrixStructures.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/morphologicalMatrixStructures.xlsx) `05_Quantitative_TradeOff!F87` (`F6` Concept 2) | *"[NASA SmallSat SOA, 2025] states that monolithic machined aluminum enclosures provide robust mechanical containment with minimal separate fasteners and zero honeycomb core delamination paths (pp. 170, 175). Combined with captive fasteners and non-pyrotechnic release actuators (AD-01/AD-06 control variables), Concept 2 directly supports zero operational debris release and accidental break-up probability < 10^-3 under SYS-009."* | *"[NASA SmallSat SOA, 2025] notes that monocoque CNC-machined enclosures reduce part count and avoid honeycomb core delamination paths (pp. 170, 175). Qualitative Review-of-Design assessment (no probabilistic DRAMA/FTA calculation performed in Structures Phase B; quantitative < 10^-3 verification under SYS-009 sits with Mission Analysis / Propulsion): combined with retained fasteners and zero-debris release actuators (AD-01/AD-06), Concept 2 structurally supports zero operational debris release and mechanical containment."* |
| [morphologicalMatrixStructures.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/morphologicalMatrixStructures.xlsx) `05_Quantitative_TradeOff!I87` (`F6` Comments) | *"All 3 concepts can comply with STR-008; Concept 2 offers the simplest monolithic ductile containment."* | *"Qualitative Review-of-Design comparison only (no break-up probability calculated in Structures Phase B); all 3 concepts can support STR-008, with Concept 2 offering the simplest monolithic containment."* |

---

### 2. Newly Uploaded `ECSS-E-ST-10-02C.pdf` — Formal Verification Method Definitions & Phase B Scope

**[Source]** [ECSS-E-ST-10-02C.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/05AA_ECSS_Handbooks/ECSS-E-ST-10-02C.pdf) (*Space engineering — Verification*, `ECSS-E-ST-10-02C Rev.1`, `1 February 2018`) is now in `05AA_ECSS_Handbooks/` and closes our verification-method citation gap completely:

- **The Four Official Methods — Clause 5.2.2.1a (p. 15):**
  *"Verification shall be accomplished by one or more of the following verification methods: 1. test (including demonstration); 2. analysis (including similarity); 3. review-of-design; 4. inspection."*
  - **Order of precedence — Clause 4.2.2 (p. 12):** *"This list shows the order of precedence that, in general, provides more confidence in the results."*
- **Test (`T`) — Clause 5.2.2.2a (p. 15):**
  *"Verification by test shall consist of measuring product performance and functions under representative simulated environments."*
- **Analysis (`A`) — Clause 5.2.2.3a & NOTE (pp. 15–16):**
  *"Verification by analysis shall consist of performing theoretical or empirical evaluation using techniques agreed with the Customer. NOTE Techniques comprise systematic, statistical and qualitative design analysis, modelling and computational simulation."*
- **Review-of-Design (`ROD` / `R`) — Clause 3.2.2 (p. 8) & Clause 5.2.2.4a + NOTE (p. 16):**
  *"Verification by Review-of design (ROD) shall consist of using approved records or evidence that unambiguously show that the requirement is met. NOTE Examples of such approved records are design documents and reports, technical descriptions, and engineering drawings."*
- **Inspection (`I`) — Clause 5.2.2.5a (p. 16):**
  *"Verification by inspection shall consist of visual determination of physical characteristics."*
- **Rule When Verifying Without Test (Analysis / ROD Only) — Clause 5.2.2.1d–e (p. 15):**
  *"For each requirement verified only by analysis or review-of-design, a risk assessment (part of the VP) shall be conducted to determine the level (major/minor) of the impact of this requirement on the mission."* (If major, risk mitigation planning is added to the Verification Plan.)
- **Crucial Phase B Lifecycle Boundary — Clause 5.2.7e NOTE & 5.2.7f (p. 21):**
  - `5.2.7e NOTE`: *"The majority of verification execution is undertaken during phase D, however verification by analysis and review of design (and potentially for long lead items) starts in phase C."*
  - `5.2.7f`: *"Verification control shall start with the initial issue of the verification control document (VCD) during phase B."*
  - **Annex B.2.1<6>b (pp. 40–41):** In Phase B, the initial VCD is simply a **Verification Matrix** listing requirement ID, text, traceability, levels/stages, and selected verification methods (`T`/`A`/`R`/`I`).

---

### 3. Complexity & Time-Limitation Reality Check (What to Do vs. What to Stop Doing)

**[Engineering Synthesis]** Combining [Space Mission Design - Report Guide WS26_27.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_ReportGuidelines/Space%20Mission%20Design%20-%20Report%20Guide%20WS26_27.pdf) (**pp. 4–5, 8**) with `ECSS-E-ST-10-02C` **Clause 5.2.7e–f (p. 21)** gives you a clear, defensible time-management boundary for a 4-person, 50-page Phase A→B course project:

| Priority | Structures Work Items | Why (Course Guide & ECSS Basis) |
| :--- | :--- | :--- |
| **MUST DO (Graded Core — 90% of remaining effort)** | 1) Clean, audited Morphological Matrix & Material/Concept Trade-Off (Tabs 1–5).<br>2) Full spacecraft 3D CAD with labeled subsystems & launcher/payload/radiator interfaces.<br>3) Static & Modal FEM simulation + hand-calculation plausibility check (`Report Guide` p. 5 & p. 8).<br>4) Consistent final Mass Budget synced with the rest of the team (`Report Guide` p. 6 & p. 8). | Explicitly graded under **Structure** (`Report Guide` p. 8: *"Material choice, CAD of the entire spacecraft (including subsystems and their names), static and modal simulation, interfaces, mass budget"*) and **Simulation** (`Report Guide` p. 5). |
| **DO NOT OVER-ENGINEER (Phase C/D — Document in *Limitations & Future Work*)** | 1) Quantitative DRAMA/MIDAS perforation or Poisson meteoroid break-up calculations.<br>2) Full spacecraft FMECA / Fault-Tree Analysis (`ECSS-Q-ST-30` / `-30-02`).<br>3) Nonlinear post-buckling FEM, random/shock PSD vibration testing, fracture-control crack growth (`ECSS-E-ST-32-01`), or hardware qualification testing (`ECSS-E-ST-10-03`). | Explicitly Phase C/D verification execution per `ECSS-E-ST-10-02C` **Cl. 5.2.7e NOTE (p. 21)** and outside Structures' `Report Guide` p. 8 scope. State cleanly in *Limitations & Future Work* (`Report Guide` p. 9) so reviewers see discipline rather than omissions. |

---

### 4, 5, 6 & 7. Tab 1 Fixes (`F0`, Solution-Neutral Functions, `F2.2`, `F6`) & Full `05_Structure` Impact Update

#### Where Did the Old `~159–180 kg` / `~59–67 kg` Range Come From?
- **[Source]** Traced directly in `02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/cache/runs/`:
  - Older pre-interpolation cached run [233ec7cd74426e4e.json](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/cache/runs/233ec7cd74426e4e.json) used the fixed Trailblazer `3.93×` ratio and gave `158.92 kg` wet (`99.98 kg` dry, `58.94 kg` propellant).
  - The current Mid-Term Pitch baseline ([LETO_MidTermPitch.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_MidTermPitch/LETO_MidTermPitch.pdf) Slides 9, 14, 15 & [7fd05afa425211c1.json](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/cache/runs/7fd05afa425211c1.json)) uses the interpolated `6.06×` model and locks Architecture A at **`180.2 kg [TBR]` wet (`113.1 kg [TBR]` dry, `67.0 kg [TBR]` propellant, `21.6 kg` nominal structure)**.
- Dropping the stale `159 kg` / `59 kg` numbers across all `05_Structure` workbooks removes the inconsistency completely.

#### How `F2.2` and `F6` Were Fixed Without Breaking Slide 28's 8-Row Matrix (`[Engineering Synthesis]`)
- **`F2.2` (dynamic stiffness / natural frequencies, `STR-009`)** is not a separate bolt-on part — it is an emergent property physically governed by `AD-03` (primary load-bearing architecture) and `AD-04` (wall/deck construction & material modulus $E$).
- **`F6` (zero operational debris & structural containment, `STR-008`)** is a cross-cutting safety/containment function governed by the separation interface (`AD-01`), solar array accommodation (`AD-06`), and primary shell/wall containment (`AD-03`, `AD-04`).
- Therefore, instead of adding artificial extra rows that would break Backup Slide 28's `AD-01`–`AD-08` table, I explicitly wired **`F2.2`** and **`F6`** into **Tab 1 Comments (`G8`, `G18`)**, **Tab 3 Function & Comments columns (`B2`, `B4`, `B5`, `B7`, `J4`, `J5`, `J7`)**, and **Tab 4 Decision labels (`B13`, `B15`, `B16`, `B18`)**!

#### Complete `05_Structure` Impact Analysis & Before → After Change Log (38 Cells Patched & Validated Across 3 Workbooks)

*(Note: [initialMassBudgetEstimation.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/initialMassBudgetEstimation.xlsx) was audited and had **zero** affected cells; [AGENTS_Structures.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/AGENTS_Structures.md) needed zero edits.)*

| Workbook & Sheet | Cell(s) | Item Fixed | BEFORE | AFTER |
| :--- | :--- | :--- | :--- | :--- |
| [morphologicalMatrixStructures.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/morphologicalMatrixStructures.xlsx) `01_Deliverable_Functions` | `D2`, `D3`, `D4`, `D5` | **Item 6 (`F0` & `F1` mass)** | `~159-180 kg [TBR]` | `180.2 kg [TBR]` (`D2` also states `113.1 kg [TBR]` dry, `67.0 kg [TBR]` propellant per Mid-Term Pitch Slides 9/14/15 & `7fd05afa...json`) |
| `01_Deliverable_Functions` | `C10`, `D9`, `D10` | **Item 4 (`F3.1` solution-neutral) & Item 6** | *"Support and constrain concentrated propellant mass (~59-67 kg [TBR]) ... while accommodating differential thermal expansion."* | *"Mechanically support and restrain stored propellant mass (67.0 kg [TBR]) during launch and orbital maneuvers across operational thermal environments."* (`D9`/`D10` synced to `67.0 kg [TBR]`) |
| `01_Deliverable_Functions` | `C11` | **Item 4 (`F3.2` solution-neutral)** | *"House and support internal bus equipment (...) with conductive thermal paths."* | *"Accommodate and mechanically support internal bus equipment (OBC, EPS, ADCS, Telecom, Harness) while enabling heat transfer to the thermal control subsystem."* |
| `01_Deliverable_Functions` | `C15` | **Item 4 (`F4.1` solution-neutral)** | *"Provide a shared, dimensionally stable mechanical reference between optical payloads and star trackers."* | *"Maintain a dimensionally stable geometric relationship between optical payload boresights and attitude-sensor reference frames."* |
| `01_Deliverable_Functions` | `D18` | **Item 4 (`F6` operand solution-neutral)** | *"Separation & deployment mechanisms, captive fasteners, bus structural integrity..."* | *"Spacecraft structural boundaries, separation/deployment interfaces, and stored-energy containment elements (zero operational debris release and structural support for accidental break-up probability < 10⁻³ per ESA ESSB-ST-U-007 Sec. 5.7)"* |
| `01_Deliverable_Functions` | `G8`, `G18` | **Item 5 (`F2.2` & `F6` traceability)** | *(empty)* | Explicit traceability notes linking `F2.2` → `AD-03`/`AD-04` (Tab 5 Rows 75–76) and `F6` → `AD-01`/`AD-03`/`AD-04`/`AD-06` (Tab 4 Rows 5 & 8, Tab 5 Row 87) |
| `02_Heritage_ProjDevMissions` | `D5`, `G5`, `L5` | **Item 6 & 7 (mass sync only)** | `~159-180 kg`, `~59-67 kg` (plus `D5` clamp-band ref) | `180.2 kg [TBR]`, `67.0 kg [TBR]` (and `D5` clamp-band ref corrected to `Table 6-4`) |
| `03_Morphological_Matrix` | `B2`, `B4`, `B5`, `B6`, `B7`, `J4`, `J5`, `J7` | **Item 5 & 7 (`F2.2`, `F6`, `67.0 kg`)** | `B2` omitted `F6`; `B4`/`B5` omitted `F2.2` & `F6`; `B6` had `~59-67 kg`; `B7` omitted `F6`; `J4/J5/J7` empty | Explicit `F1 / F6`, `F2 (F2.1, F2.2) / F6`, `F2 (F2.1, F2.2) / F3.2 / F6`, `67.0 kg [TBR]`, `F3.4 / F6`, plus traceability notes in `J4`, `J5`, `J7` |
| `04_Integrated_Concepts` | `B13`, `B15`, `B16`, `F17`, `B18` | **Item 5 & 7** | Omitted `F2.2` / `F6` tags in Col B; `F17` had `~59 to 67 kg` | Added `F2.2` and `F6` tags to `B13`/`B15`/`B16`/`B18`; updated `F17` to `67.0 kg [TBR]` |
| `05_Quantitative_TradeOff` | `H11`, `C87`, `F87`, `I87` | **Item 1 & 7** | `H11` had `~59-67 kg`; `C87`/`F87`/`I87` wording risk (see Section 1 above) | `H11` updated to `67.0 kg [TBR]`; `C87`/`F87`/`I87` fixed per Section 1 |
| [subSystemRequirementsStructures.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/subSystemRequirementsStructures.xlsx) `02_STR_Subsystem_Requirements` | `F9`, `H2`, `H3`, `H4`, `H6` | **Item 1, 6 & 7** | `F9` break-up check wording; `H2` `158.9-180.2 kg` / `17.6-21.6 kg`; `H3`/`H4` `~159-180 kg`; `H6` `6-8` heads & `~59-67 kg` | `F9` fixed per Section 1; `H2`/`H3`/`H4` locked to `180.2 kg [TBR]` wet / `113.1 kg [TBR]` dry / `21.6 kg` nom structure (`23.8 kg` +10%); `H6` locked to `8 [TBR]` heads & `67.0 kg [TBR]` propellant |
| [DRAFT_pbsStructures.xlsx](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05B_StructuresAnalysis/DRAFT_pbsStructures.xlsx) `01_PBS_Mass_Volume_Budget` | `O9` | **Item 6 & 7** | `17.6-21.6 kg nominal structure for 159-180 kg wet S/C` | `21.6 kg nominal structure (23.8 kg w/ 10 % margin) for 180.2 kg [TBR] wet S/C` |

---

### 8. Deep Audit of Tab 2 (`02_Heritage_ProjDevMissions`): Intentions & Category 1 (Group A: Flight Missions)

#### A. Analysis of Tab 2's Contents & Intentions (What SHOULD Be There vs. What Is Currently There)

- **Purpose (`[Source]` + `[Engineering Synthesis]`):**
  Under [Mission Design Process Part 1.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/01_ExternalResources/AA_Lectures/Mission%20Design%20Process%20Part%201.pdf), **Slide 83** (*"Reverse engineering"* under *Concept Generation — Structured Approaches*) and **Slide 99** (*"Avoid the GIGO effect: Garbage In... Garbage Out!"*), Tab 2 is the **evidence bridge** connecting `Tab 1 (Solution-Neutral Functions)` to `Tab 3 (Morphological Matrix Alternatives)`. Its job is to prove that our architectural alternatives, screening rules, and qualitative lessons come from **real flight hardware and published manuals** — not AI guesses.
- **How Tab 2 is organized into two categories:**
  1. **Category 1 — Group A (Flight Missions, Rows 2–4):** `ESA SMART-1`, `NASA LADEE`, `NASA Lunar Trailblazer` — comparable lunar minisatellites (~150–400 kg) showing *integrated* flight solutions and real failures/redesigns.
  2. **Category 2 — Group B (General SOA Catalogs, Literature & Launcher Manuals, Rows 5–7):** `NASA SmallSat State-of-the-Art (2025)`, `Esha & Hausmann (2023)` composites review, and `Ariane 6 MLS & SpaceX Rideshare Guides` — filling gaps that individual mission papers omit (such as radiation vaults `F5`, composite outgassing mechanics, and LETO's exact rideshare envelopes/loads `F1`).
- **Three structural weaknesses we should fix in Tab 2:**
  1. **Missing `F6` column:** Columns `D`–`J` cover `F1` through `F5`, but there is **no dedicated column for `F6` (debris mitigation / separation / outgassing / containment)** even though `F6` is a Level-1 function in Tab 1!
  2. **Missing second LADEE paper (`Elphic et al., 2014`):** Row 3 cites only `Hine et al. (2010)` and says *"Exact spacecraft mass not printed"*, even though [The Lunar Atmosphere and Dust Environment Explorer Mission.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/The%20Lunar%20Atmosphere%20and%20Dust%20Environment%20Explorer%20Mission.pdf) (`Elphic et al., 2014`) is right in `05A_` and prints LADEE's exact flown mass and full 30-panel solar array count!
  3. **PDF verification catches (in BOTH Category 1 and Category 2):** Checking every claim directly against the source PDFs revealed real factual mismatches — let's walk through **Category 1 (Group A: Flight Missions)** first right below, and then tackle **Category 2 (Group B)** next turn once you review Category 1!

---

#### B. Category 1 Walkthrough — Group A: Flight Missions (Verified Directly From Primary PDFs)

##### 1. ESA SMART-1 (Tab 2, Row 2)
- **Primary PDFs Checked:**
  - [SMART 1 mission description and development status.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/SMART%201%20mission%20description%20and%20development%20status.pdf) (Racca et al., *Planetary and Space Science* 50, 2002, pp. 1323–1337; PDF pp. 1–15)
  - [Accommodating electric propulsion on SMART 1.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/Accommodating%20electric%20propulsion%20on%20SMART%201.pdf) (Kugelberg et al., *Acta Astronautica* 55, 2004, pp. 121–130; PDF pp. 1–10)

| Column / Function | Tab 2 Claim Status | Verbatim Evidence From PDF (With Exact Pages) | Action Needed |
| :--- | :--- | :--- | :--- |
| **Profile (`C2`)** | **CONFIRMED** | Racca (2002) Table 2 (PDF p. 4 / p. 1326): `Structure 49.1`, `Mechanisms 19.9`, `Solar array 50.7`, `Propellant (Xe) 82.0`, `Payload 18.9`, `Total-mass 366.9` kg. Kugelberg (2004) §1 (PDF p. 1 / p. 121): *"The spacecraft dry weight is 280 kg."* Racca (2002) Abstract (PDF p. 1): polar lunar orbit, pericentre `300–2000 km`, apocentre `~10,000 km`. | Keep as is. |
| **`F1` Launcher Interface (`D2`)** | **CONFIRMED** *(but Tab 3 `AD-01 Alt 3` is **WRONG**!)* | Racca (2002) §4 & Fig. 7 (PDF p. 9 / p. 1331): *"SMART-1 will interface with the adapter ACU937V5."* **Catch:** The shock damping ring in Kugelberg (2004) §2.6 & Fig. 7 (PDF pp. 6–7 / pp. 126–127) was at the **EP thruster interface**, NOT the launcher separation ring! | Keep `D2`; **remove `[Mission: SMART-1]` from Tab 3 `AD-01 Alt 3`** (shock isolator at launcher ring). |
| **`F2` & `F3.2` Layout & Walls (`E2`, `F2`)** | **CONFIRMED** *(one detail unverified)* | Kugelberg (2004) §2.5 & §2.7 (PDF p. 6 / p. 126): *"The box structure shown in Fig. 5 consists of four sidewall panels and deck plates which will be manufactured as Aluminium H/C panels. Four Struts are utilised to transfer the loads from the Equipment Plate directly into the Launcher I/F ring... The Deck Plates are fixed at the internal diameter to the cone structure and externally, to the side panels using edge inserts."* Also *"aluminium central cone"* (§2.7) and removable hinged X-panels (§4, PDF p. 8 / p. 128). | Verify or soften `"White-painted +/-Y radiator panels with surface-mounted Al heat pipes"` in `F2` (Kugelberg §2.5 says `Y panels` carry stowed arrays). |
| **`F3.1` Tank Support (`G2`)** | **CONFIRMED** | Kugelberg (2004) §2.5 (PDF p. 6 / p. 126): *"The Xenon Tank with a mass of up to 90 kg, is located within the central cone structure... The fixation to the Xenon Tank to the Top Plate is not rigid, as flexibility must be given to account for the differential thermal expansion of the system. The upper tank support point is fixed in the lateral direction, however, in the longitudinal direction the tank support is guided by a Vespel sleeve."* | Keep — rock-solid verbatim citation! |
| **`F3.4` Solar Arrays (`H2`)** | **PARTLY WRONG** | Racca (2002) §2.1 (PDF p. 3 / p. 1325): *"deliver 1850 W of power. The two wings have an active surface of about 10 m2, span 14 m between the tips and can be individually rotated"*. **Catch:** `Mechanisms 19.9 kg` in Table 2 (PDF p. 4) is **total platform mechanisms** (not solar-array mechanisms alone!). | Clarify `19.9 kg` in `H2` & `L2` as *"total platform mechanisms"* rather than *"solar-array mechanisms"*. |
| **`F4` Optical & Star Tracker (`I2`)** | **CONFIRMED** | Racca (2002) Fig. 6 caption (PDF p. 8 / p. 1330): *"The -X panel with the scientific instruments SIR, AMIE, D-CIXS and the SPEDE boom is in the foreground. The +Y panel is facing up... On the same face is also visible the star tracker cut-out besides the solar array attachment point."* No isolated optical bench stated. | Keep as is. |
| **`F5` Radiation Shielding (`J2`)** | **CONFIRMED** *(Tab 3 `AD-08 Alt 5` is **WRONG**!)* | **NOT STATED** structurally in either SMART-1 PDF (only rad-hard `ERC32`/`EDAC`/`FPGA` on Racca PDF pp. 6–7 and `200 µm` solar cover glass on Kugelberg PDF p. 4). | Keep `J2`; **remove `[Mission: SMART-1]` from Tab 3 `AD-08 Alt 5`** (thickened avionics housings). |
| **Lessons (`L2`)** | **CONFIRMED** | Kugelberg (2004) §2.6 (PDF p. 6 / p. 126): *"As a consequence of the high shock levels induced by Ariane 5 it has been necessary to implement a shock damping device in the interface to the thruster."* Also helical xenon pipes *"weak and thereby sensitive to the vibrations during the launch phase"*. | Keep (fix `70.6 kg` wording to *"50.7 kg solar arrays + 19.9 kg total platform mechanisms"*). |

---

##### 2. NASA LADEE (Tab 2, Row 3)
- **Primary PDFs Checked:**
  - [The Lunar Atmosphere and Dust Environment Explorer.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/The%20Lunar%20Atmosphere%20and%20Dust%20Environment%20Explorer.pdf) (Hine et al., *IEEE Aerospace Conference*, 2010, pp. 1–9; PDF pp. 1–9)
  - [The Lunar Atmosphere and Dust Environment Explorer Mission.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/The%20Lunar%20Atmosphere%20and%20Dust%20Environment%20Explorer%20Mission.pdf) (Elphic et al., *Space Science Reviews* 185, 2014, pp. 3–25; PDF pp. 1–23)

| Column / Function | Tab 2 Claim Status | Verbatim Evidence From PDF (With Exact Pages) | Action Needed |
| :--- | :--- | :--- | :--- |
| **Profile (`C3`)** | **INCOMPLETE** | Hine (2010) omits mass, **but Elphic (2014) §3.1.3 (PDF p. 10 / p. 12)** prints exact flown masses: *"The LADEE wet mass at launch was 375.5 kg, of which 134.8 kg was propellant. The remaining dry mass of 240.7 kg was comprised of 49.6 kg for the instruments/payload, and 191.1 kg of spacecraft bus."* Also 100-day science phase (`20–150 km`), `223`-day total mission, `Δv = 1134.6 m/s`. | Add `Elphic et al. (2014)` to `C3` & `M3` with exact flown masses! |
| **`F1` Launcher Interface (`D3`)** | **CONFIRMED** | Hine (2010) §6 & Fig. 9 (PDF p. 9) & Fig. 4 (PDF p. 7): *"attached to the Star 37 fifth stage using 38-inch to 31-inch PAF"*, Fig. 9 labels `LADEE 31.1" Interface`, `Sep System`, `PAF`, `Shock/Vibe Isolation System (baseline)`, `Minotaur IV+ 38.81" Standard Interface`; block diagram labels `Lightband`. | Keep as is. |
| **`F2` & `F3.2` Layout & Walls (`E3`, `F3`)** | **CONFIRMED in Tab 2** *(but Tab 3 `AD-04 Alt 2` is **WRONG**!)* | Hine (2010) §4 & Fig. 3 (PDF p. 6) & Elphic (2014) §3.1.2 & Fig. 2 (PDF p. 8 / p. 10): *"The spacecraft bus is a lightweight carbon composite structure designed to accommodate launch loads and provide attenuation of impact loads."* Lists 5 modules (`Radiator`, `Bus`, `Payload`, `Extension`, `Propulsion`) + `Thrust Cruciform` + `Spacecraft Bottom Deck`. **CRITICAL CATCH:** Neither Hine (2010) nor Elphic (2014) **ever mentions `"honeycomb"`, `"Al-honeycomb"`, `"aluminum"`, or `"core"`**! | Keep `E3`/`F3`; **remove `[Mission: LADEE]` from Tab 3 `AD-04 Alt 2` (`CFRP / Al-honeycomb`)** (or note LADEE's core material is unreported). |
| **`F3.1` Tank Support (`G3`)** | **CONFIRMED** | Hine (2010) PDF pp. 6–7 & Elphic (2014) PDF pp. 8, 10: *"two fuel tanks, two oxidizer tanks, two pressurant tanks"* arranged around `Thrust Cruciform` in `Propulsion Module` above `Spacecraft Bottom Deck`. | Keep as is. |
| **`F3.4` Solar Arrays (`H3`)** | **PARTLY WRONG** | Hine (2010) §4 (PDF p. 6): *"solar arrays are body-mounted and fixed... eliminates deployment and articulation mechanisms, which eliminates several failure modes."* **Catch:** Elphic (2014) §3.1.3 (PDF p. 9 / p. 11) shows **30 panels total** (*"22 panels... on the Payload Module, Extension Module and Single Stage Extension, as well as 8 panels on the bus module"*), not 22 total! | Fix `H3` from `"22 panel segments"` to **`30 body-mounted panel segments (22 + 8)`**. |
| **`F4` Optical & Star Tracker (`I3`)** | **CONFIRMED** | Hine (2010) §4 Figs. 5 & 7 (PDF pp. 7–8) & Elphic (2014) Figs. 4–5 (PDF pp. 10, 12): `Star Tracker Optics` and `UVS Telescope` co-mounted on `Radiator Assembly`; *"The two larger instruments (NMS and LLCD) were mounted on the Payload Module on opposite sides to balance the center of mass."* | Keep as is. |
| **`F5` Radiation Shielding (`J3`)** | **CONFIRMED** *(Tab 3 `AD-08 Alt 5` is **WRONG**!)* | **NOT STATED** in either Hine (2010) or Elphic (2014). | Keep `J3`; **remove `[Mission: LADEE]` from Tab 3 `AD-08 Alt 5`**. |
| **`F6` / Lessons (`L3`)** | **CONFIRMED** | Hine (2010) §3 (PDF p. 3): *"The instrument apertures will remain covered due to concerns over contamination from the lunar orbit insertion (LOI) burn and the composite structure outgassing."* Elphic (2014) §2 (PDF p. 5 / p. 7) confirms outgassing mitigation. | Keep — and add directly into a new `F6` column in Tab 2! |

---

##### 3. NASA Lunar Trailblazer (Tab 2, Row 4)
- **Primary PDF Checked:**
  - [NASAs_Lunar_Trailblazer_Mission_A_Pioneering_Small_Satellite_for_Lunar_Water_and_Lunar_Geology.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/NASAs_Lunar_Trailblazer_Mission_A_Pioneering_Small_Satellite_for_Lunar_Water_and_Lunar_Geology.pdf) (Ehlmann et al., *2022 IEEE Aerospace Conference*, pp. 1–14; PDF pp. 1–14)

| Column / Function | Tab 2 Claim Status | Verbatim Evidence From PDF (With Exact Pages) | Action Needed |
| :--- | :--- | :--- | :--- |
| **Profile (`C4`)** | **CONFIRMED** | Ehlmann (2022) Abstract (PDF p. 1) & §4 (PDF p. 7): *"from a 100±30 km lunar polar orbit. The ~210-kg flight system deploys from an ESPA Grande and utilizes a ~1000 m/s ΔV hydrazine chemical propulsion system... ~20-kg science payload"* (`HVM3` + `LTM`). | Note honestly in `C4` that `"Near-Twin"` refers to **mass, polar lunar orbit, and optical payload class**, because internal structural framing is unreported. |
| **`F1` Launcher Interface (`D4`)** | **CONFIRMED** | PDF p. 1 & p. 7 (Fig. 9): *"deploys from an ESPA Grande"* / *"fits comfortably within an ESPA Grande volume"*. (Specific ring diameter/model not stated.) | Keep as is. |
| **`F2` & `F3.2` Layout & Walls (`E4`, `F4`)** | **CONFIRMED in Tab 2** *(but Tab 3 `AD-03 Alt 3` is **WRONG**!)* | Ehlmann (2022) **NEVER** calls the bus *"monocoque"* or *"box"* (the word `"box"` on p. 8 is only a programmatic metaphor for mission cost/mass constraints!). It only mentions a single integrated Lockheed Martin chemical bus sharing elements with Janus (p. 7). | Keep `E4`/`F4`; **remove `[Mission: Lunar Trailblazer]` from Tab 3 `AD-03 Alt 3` (`Single integrated monocoque / skin-frame box`)**! |
| **`F3.1` Tank Support (`G4`)** | **CONFIRMED** | PDF p. 7 (§4 & Table 5): `"Monoprop Hydrazine System"` derived from GRAIL; exact tank mounting hardware **NOT STATED**. | Keep as is. |
| **`F3.4` Solar Arrays (`H4`)** | **BIG CATCH!** *(Tab 3 `AD-06 Alt 3` is **WRONG**!)* | PDF p. 7 (§4, Fig. 9 & Table 5): *"When deployed, the solar panels have a span of 3.5-m (Figure 9)."* **CRITICAL CATCH — Table 5 (PDF p. 7) prints:** **`Mechanisms: Honeybee SADA + SADE`** (**Solar Array Drive Assembly + Electronics** — i.e., **motorized/articulated** deployable wings, NOT passive fixed-angle hinged wings!!). | Update `H4` to state **`3.5 m deployable wings with motorized Honeybee SADA + SADE`**; **move `[Mission: Lunar Trailblazer]` from Tab 3 `AD-06 Alt 3` (passive) to `AD-06 Alt 5` (motorized)**! |
| **`F4` Optical & Star Tracker (`I4`)** | **CONFIRMED** *(star tracker unreported)* | PDF p. 5, **Fig. 6 (`HVM3 Block Diagram`)** explicitly shows `Optical Bench Assembly (OBA)` mounted to `SPACECRAFT` via two **`Bipod`** struts! (`LTM` is co-aligned with `HVM3`, p. 5; star tracker mounting is **NOT STATED**.) | Keep `I4` — this bipod heritage is 100% verified! |
| **`F5` Radiation Shielding (`J4`)** | **CONFIRMED** | **NOT STATED** in Ehlmann et al. (2022). | Keep as is. |
| **Lessons (`L4`)** | **CONFIRMED** | PDF pp. 9–10 (§7, *"Propulsion"*): *"an effort to utilize a commercial-off-the-shelf bus with a second modular bus hosting the instruments with cut-out for propulsion tanks resulted in mass inefficiencies and a spacecraft too heavy to meet the mission design constraints... Consequently, Lunar Trailblazer pivoted 4 months before its preliminary design review to Lockheed Martin Space and a chemical propulsion system."* | Keep — strongest architectural lesson in Tab 2! |

---

### Next Step (Waiting for Your Go-Ahead!)

1. Tell me if you approve applying the **Category 1 (Group A: Flight Missions)** fixes above to Tab 2 (including adding an **`F6` column** and `Elphic et al. 2014`) and fixing the **5 broken heritage tags in Tab 3** (`AD-01 Alt 3`, `AD-03 Alt 3`, `AD-04 Alt 2`, `AD-06 Alt 3→5`, `AD-08 Alt 5`)!
2. Next, we will walk through **Category 2 — Group B (`NASA SmallSat SOA 2025`, `Esha & Hausmann 2023`, and `Ariane 6 MLS / SpaceX Rideshare Guides`)** one by one — I already audited all 4 Group B PDFs and caught real section/page errors there too (such as SpaceX `Sec. 7.3` actually being `Sec. 5.5.5`, and Ariane 6 HUB not offering 4-point mounts).

---

### 9. `LETO_Structures_QA_Log.md` Updated

Appended **Turn 6** (your exact verbatim prompt and this exact verbatim answer, with all clickable `file:///` links verified) to [LETO_Structures_QA_Log.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/LETO_Structures_QA_Log.md).
