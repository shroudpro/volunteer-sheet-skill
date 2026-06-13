from __future__ import annotations

from pathlib import Path

from .json_io import read_json
from .models import AdmissionRecord, PolicyNote, ResearchDataset, StudentProfile
from .recommender import rank_records


def load_research_inputs(work_dir: Path) -> ResearchDataset:
    profile_data = read_json(work_dir / "student_profile.json", {})
    policy_data = read_json(work_dir / "policy_notes.json", [])
    admission_data = read_json(work_dir / "admission_records.json", [])
    profile = StudentProfile(**profile_data)
    policy_notes = [PolicyNote(**item) for item in policy_data]
    admission_records = [AdmissionRecord(**item) for item in admission_data]
    recommendations = rank_records(profile, admission_records)
    return ResearchDataset(
        profile=profile,
        policy_notes=policy_notes,
        admission_records=admission_records,
        recommendations=recommendations,
    )
