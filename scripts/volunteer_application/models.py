from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator


class StudentProfile(BaseModel):
    province: str = ""
    exam_year: int | None = None
    score: int | None = None
    rank: int | None = None
    subject_type: str = ""
    selected_subjects: str = ""
    family_condition: str = ""
    tuition_budget: str = ""
    rural_or_special_eligibility: str = ""
    city_preference: str = ""
    province_preference: str = ""
    accept_postgraduate: str = ""
    accept_normal: str = ""
    accept_medical: str = ""
    accept_police: str = ""
    accept_early_batch: str = ""
    accept_sino_foreign: str = ""
    major_preferences: str = ""
    rejected_majors: str = ""
    employment_priority: str = ""
    notes: str = ""

    @field_validator("province", "subject_type")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        return value.strip()


class PolicyNote(BaseModel):
    province: str = ""
    year: int | None = None
    batch: str = ""
    title: str = ""
    detail: str = ""
    source_url: str = ""
    source_tier: str = ""
    verification_status: str = ""


class AdmissionRecord(BaseModel):
    school_name: str
    school_code: str = ""
    major_name: str
    major_code: str = ""
    province: str = ""
    year: int
    batch: str = ""
    subject_requirement: str = ""
    min_score: int | None = None
    min_rank: int | None = None
    plan_count: int | None = None
    tuition: str = ""
    duration: str = ""
    special_policy: str = ""
    school_level: str = ""
    school_feature: str = ""
    employment_direction: str = ""
    source_url: str = ""
    source_name: str = ""
    source_tier: str = ""
    verification_status: str = ""
    risk_note: str = ""


class Recommendation(BaseModel):
    level: Literal["冲", "稳", "保", "待定"]
    order: int
    school_name: str
    school_code: str = ""
    major_name: str
    major_code: str = ""
    year: int
    min_score: int | None = None
    min_rank: int | None = None
    plan_count: int | None = None
    probability: str = ""
    probability_basis: str = ""
    special_policy: str = ""
    duration: str = ""
    tuition: str = ""
    subject_requirement: str = ""
    school_level: str = ""
    school_feature: str = ""
    employment_direction: str = ""
    source_url: str = ""
    verification_status: str = ""
    risk_note: str = ""


class ResearchDataset(BaseModel):
    profile: StudentProfile = Field(default_factory=StudentProfile)
    policy_notes: list[PolicyNote] = Field(default_factory=list)
    admission_records: list[AdmissionRecord] = Field(default_factory=list)
    recommendations: list[Recommendation] = Field(default_factory=list)
