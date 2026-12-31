# LETO Structures Subsystem Guidance (`05_Structure`)

This file defines the working rules, source-of-truth lookup order, write-scope boundaries, explanation/citation method, and Q&A study-log convention specifically for **05_Structure** (and its launcher-interface partner **10_LaunchAndDeployment**). The root [AGENTS.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/AGENTS.md) belongs to the whole team and must **not** be modified for Structures-specific rules.

---

## 1. Source-of-Truth Hierarchy and Lookup Order

When looking up LETO project values, requirements, baselines, or technical parameters, **always** follow this strict 4-step order:

1. **First — Mid-Term Pitch Presentation**: Check [LETO_MidTermPitch.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_MidTermPitch/LETO_MidTermPitch.pdf) first for the most current agreed mission and subsystem baseline.
2. **Second — Cross-Check with the Repository**: Verify whether the values printed in `LETO_MidTermPitch.pdf` match the active working files in the repository (`00_OrganizationalMatters/` and `02_SubSystems/*`). Explicitly report any clashes, stale values, or discrepancies found.
3. **Third — Search the Repository for Missing Details**: For any parameters, equations, heritage data, or technical details not printed in `LETO_MidTermPitch.pdf`, search the repository (`02_SubSystems/*`, `00_OrganizationalMatters/`, and `01_ExternalResources/`).
4. **Fourth — Fall Back to the Latest LaTeX Report**: If information is still missing, read the latest files in [LETO_LaTeXReport](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_LaTeXReport/).

### Explicit Source Exclusions

- **Do NOT use [LETO__SRR.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/LETO_SystemRequirementsReport/LETO__SRR.pdf)** as current numerical or requirements authority — most values printed in the submitted SRR (e.g., 229.8 kg wet mass, 141.7 kg dry mass, old 30/80 pair counts) are outdated.
- **Do NOT use `lumio_comparison_research.md`** as a source — it is untrusted. For LUMIO and NELIOTA facts, use **only** primary sources in [00_OrganizationalMatters](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/00_OrganizationalMatters/) and supervisor-selected papers in [01_ExternalResources/AB_SupervisorSelectedResources](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/01_ExternalResources/AB_SupervisorSelectedResources/).

---

## 2. Strict Subsystem Write-Scope Boundary

- **ONLY create, edit, or modify files inside:**
  - [02_SubSystems/05_Structure/](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/)
  - [02_SubSystems/10_LaunchAndDeployment/](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/10_LaunchAndDeployment/)
- **NEVER edit, delete, or overwrite files in:**
  - `02_SubSystems/02_Thermal/` or any other subsystem folder outside `05_Structure` and `10_LaunchAndDeployment` (strictly read-only for cross-checks and interface verification).
  - Root `AGENTS.md` (keep untouched at the team's shared version).

---

## 3. Documented Explanation, Citation & Verification Method

Every technical explanation, design-defense preparation, or trade-off walkthrough for `05_Structure` must follow this exact method so every claim is auditable and defense-ready:

1. **Explicit Provenance Tagging on Every Claim**:
   - **`[Source]`** — Used for any fact, requirement, equation, or numerical parameter taken directly from a primary project file, standard (ECSS/ESA), lecture slide, or literature paper.
   - **`[Calculation]`** — Used for any mathematical derivation. Must explicitly list every input variable, the `[Source]` of each variable, the exact formula, intermediate arithmetic, and the final result with SI units.
   - **`[Engineering Synthesis]`** — Used for own engineering reasoning, critical assessment, design interpretation, or cross-document comparison. Always keep synthesis visually separated from quoted source statements so it is immediately clear what comes from a document versus our own thinking.

2. **Clickable File Links with Exact Locators**:
   - Every `[Source]` reference must include a clickable GitHub-style Markdown link using the `file:///` scheme, forward slashes (`/`), and `%20` for spaces (e.g., `[ECSS-E-ST-10-12C.pdf](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/05A_StructuresResourcesDataLiterature/05AA_ECSS_Handbooks/ECSS-E-ST-10-12C.pdf)`).
   - Always include the exact **section, table, figure, slide, tab/row, or line number**, AND the **page number** wherever available in the source.

3. **Verbatim Quotations in Italics**:
   - Quote primary passages word-for-word in **italics inside double quotation marks**: *"exact verbatim passage from the source"*.
   - Never alter words inside quotation marks or invent page numbers. If a needed number or detail is absent from the sources, explicitly declare the gap (e.g., *Not printed in available primary sources*).

4. **Clear Structure, Plain Language & Visual Tables**:
   - Follow a strict numbered structure matching the user's questions, separated by clear headings and horizontal rules (`---`).
   - Use compact Markdown tables to summarize budgets, requirement traceability (`Parent Input` → `Verbatim Quote` → `Derived Requirement`), cross-document comparisons, and clashes.
   - Keep explanations simple and clear — define aerospace terms before using them, expand abbreviations on first use (e.g., Trans-Lunar Injection (TLI), Total Ionizing Dose (TID)), and avoid unnecessary jargon.
   - Preserve all `[TBR]` (To Be Reviewed) and `[TBD]` (To Be Determined) markers and official verification codes (`A` = Analysis, `T` = Test, `R` = Review of Design, `I` = Inspection, `S` = Simulation).

5. **Mandatory Clash & Honesty Check**:
   - Whenever two documents disagree (e.g., `LETO_MidTermPitch.pdf` vs. repository code vs. Excel workbooks), explicitly call out the clash in a dedicated table or callout rather than silently smoothing it over.
   - Critically assess design assumptions and flag any circular reasoning, stale inputs, or missing evidence honestly.

---

## 4. Verbatim Q&A Study Log Convention

- Maintain a persistent, clickable Markdown study log at [LETO_Structures_QA_Log.md](file:///c:/Users/jcnaz/OneDrive/Documents/02_MSc%20Aerospace/2nd%20Semester/SMD/LETO/02_SubSystems/05_Structure/LETO_Structures_QA_Log.md).
- Scope: Starts from the first Mid-Term Pitch preparation Q&A (*"1. Why did we use Heritage Missions as inputs to Structures?"*) and continues chronologically.
- Rule: For every new Structures Q&A turn, store **both the user's exact verbatim prompt and the assistant's exact verbatim answer** in `LETO_Structures_QA_Log.md`, keeping all `file:///` links clickable so every source can be opened in one click during review or presentation prep.
