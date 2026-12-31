---
name: leto-sharelatex-sync
description: >-
  Sync, edit, validate, and push LETO's live TUM ShareLaTeX report cloned at
  00_OrganizationalMatters/LETO_LaTeXReport/, and mirror updated LaTeX tables
  into plain Excel workbooks under 00_OrganizationalMatters/LETO_*/. Use before
  reading or modifying any LaTeX chapter, bibliography.bib, or report-derived
  requirement spreadsheet in LETO.
---

# LETO ShareLaTeX Git Sync & Table Mirror Workflow

LETO's live LaTeX report is an independent nested Git repository cloned from TUM ShareLaTeX into `00_OrganizationalMatters/LETO_LaTeXReport/` (ignored by the outer `LETO` GitHub repo via `.gitignore`).

## 1. Always Pull Before Reading or Editing
Run from the `LETO/` repository root:

```powershell
git -C 00_OrganizationalMatters/LETO_LaTeXReport pull --ff-only
```

*(Note: If the sandbox blocks DNS resolution for `sharelatex.tum.de`, retry only this single command outside the sandbox.)*

## 2. Hard Guardrails
- **Never commit `00_OrganizationalMatters/LETO_LaTeXReport/` to the outer `LETO` GitHub repo** (keep it ignored in `.gitignore`).
- **Never commit ShareLaTeX project URLs/IDs or credentials** into the outer `LETO` repo.
- **Stay on `master` inside `LETO_LaTeXReport/`:** ShareLaTeX's Git bridge only accepts pushes on its single default branch (your outer `LETO` branch such as `jc` or `main` is completely independent).

## 3. Editing LaTeX Tables, Requirements & Bibliography
- Use ASCII/LaTeX-safe commands (`Sec.~5.7` instead of raw Unicode `§`, `` ``...'' `` for quotes, `\&` and `\%` escaped in prose, non-breaking space `~` before `\cite{...}`, no stray double periods like `. \cite{...}.`).
- Format BibTeX entries with double braces around corporate authors and acronyms (e.g., `{{European Space Agency}}`, `{{ESA} ...}`) and place page ranges in `note` on `@misc`/`@techreport` entries so IEEE styles print them.
- When retiring or consolidating a requirement ID (e.g., `SYS-010` into `SYS-009`), keep downstream IDs (`SYS-011`, `SYS-012`) unchanged, add a table footnote, record the rationale in `chapters/05_system_requirements.tex` (`Table 5.2` Phase B Requirement Updates), and ensure every `STK-*` trace has a matching verification method.

## 4. Commit & Push Back to ShareLaTeX
1. Re-run `pull --ff-only` if teammates may have edited online.
2. Check `git -C 00_OrganizationalMatters/LETO_LaTeXReport status -s` and `diff --stat`.
3. Stage only intended `.tex`/`.bib` files, commit locally, then push:

```powershell
git -C 00_OrganizationalMatters/LETO_LaTeXReport add <files>
git -C 00_OrganizationalMatters/LETO_LaTeXReport commit -m "<concise message>"
git -C 00_OrganizationalMatters/LETO_LaTeXReport push
```

## 5. Mirroring LaTeX Tables to `00_OrganizationalMatters/LETO_*/` Excel Files
When exporting LaTeX tables to plain `.xlsx` workbooks (`LETO_StakeholderRequirements`, `LETO_MissionObjectivesAndSuccessCriteria`, `LETO_MissionRequirements`, `LETO_SystemRequirements`):
- Match the LaTeX table headers verbatim.
- Convert LaTeX math into clean Unicode (`η`, `≥`, `≤`, `±`, `×`, `°`, `1σ`, `10⁻³`).
- Remove report-only `\cite{...}` citations while keeping all `[TBR]`/`[TBD]` tags intact.
