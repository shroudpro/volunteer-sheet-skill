---
name: volunteer-sheet
description: Use this skill when a Chinese gaokao volunteer-filling task needs a Zhang Xuefeng-style research workflow, structured admission data, and an Excel workbook of multiple rush/match/safe school-major recommendations.
---

# Volunteer Sheet

Use this skill to turn a user's gaokao profile and verified online research into `output/志愿填报冲稳保推荐表.xlsx`. The agent researches facts and writes structured JSON; the scripts validate, rank, merge, and generate Excel.

## Required Reading

Before acting, read:

1. `references/zhangxuefeng-volunteer-protocol.md`
2. `references/agent-workflow.md`
3. `references/data-contract.md`

The original local ZhangXueFeng skill source is preserved under `references/ZhangXueFeng-skill/` for audit and deeper style reference.

## Operating Rules

- Collect required user inputs first: province, year, score, province rank, exam mode or selected subjects, family budget, rural/special eligibility, city preference, province preference, postgraduate acceptance, acceptable and rejected majors, and whether employment is the top priority.
- Do not invent admission scores, ranks, school codes, major codes, plan counts, fees, policy names, or selection requirements.
- Use ranked sources: T1 official examination authority, Sunshine Gaokao, and school admissions sites first; T2 education portals second; T3 volunteer-filling sites only as supplementary evidence; do not use T4 marketing or self-media as the only source.
- Admission score and rank fields must carry a URL. Single-source numeric records must be marked `单一来源，待二次核验`.
- Rush, match, and safe are grouping categories in the `层次` column. They are not three single recommendations. Keep multiple rows under each category whenever data supports it.
- In Shandong 3+3 or similar `专业(类)+院校` provinces, each recommendation row must be a school-major unit, not only a school-level recommendation.

## Script Workflow

Run commands from this skill directory.

```powershell
conda run -n base python scripts/run.py init-profile
conda run -n base python scripts/run.py extract-profile --input input\profile.xlsx
```

After the agent researches and writes `work/policy_notes.json` and `work/admission_records.json`:

```powershell
conda run -n base python scripts/run.py merge-research
conda run -n base python scripts/run.py rank
conda run -n base python scripts/run.py build-xlsx
conda run -n base python scripts/run.py validate
```

One-shot script phase:

```powershell
conda run -n base python scripts/run.py run --input input\profile.xlsx
```

## Output

The final workbook is `output/志愿填报冲稳保推荐表.xlsx` with sheets:

- `用户画像`
- `政策与批次`
- `冲稳保推荐`
- `原始录取数据`
- `院校与专业说明`
- `来源清单`

The `冲稳保推荐` sheet is a long table: each row is one candidate volunteer choice and `层次` groups rows as `冲`, `稳`, `保`, or `待定`.

## Verification

Before returning the file, run:

```powershell
conda run -n base python scripts/run.py validate
```

If the command fails because researched data is incomplete, fix JSON sources rather than editing the Excel by hand. Missing real-world data should remain blank or marked `待补充/待核验`; never fill it from intuition.
